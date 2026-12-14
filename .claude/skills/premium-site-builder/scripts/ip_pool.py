# -*- coding: utf-8 -*-
"""多 C 段 IP 池分配器：探测服务器已用 IP，按 C 段(/24)轮询打散给新站分配独立 IP。

用法:
  # 探测（一次 SSH 连接，只读）：网卡已绑定 IP、nginx/caddy 显式监听的 IP、80/443 上的监听地址
  python ip_pool.py probe [--save 建站批量/ip_probe.json]

  # 分配（幂等：已分配的站保持原 IP）
  python ip_pool.py allocate --pool 1.2.3.0/24 --pool 5.6.7.10-60 [--pool-file pools.txt] \
      (--hosts hosts.txt | --plan plan.json) [--probe-file 建站批量/ip_probe.json | --probe] \
      [--used-file used_ips.txt] [--exclude 1.2.3.1] [--existing-domains old_domains.txt] \
      [--state 建站批量/ip_alloc.json] [--dns-out 建站批量/dns_records.txt]

池写法: CIDR(1.2.3.0/24)、区间(1.2.3.10-60 或 1.2.3.10-1.2.3.60)、单个 IP；可多次 --pool，或写在文件里一行一个。
hosts 文件: 每行一个站点主机名（www.xx.cn），或 data/domains.txt 的 `prefix|根域|...` 格式。

跳过规则: 不在网卡上的池 IP（探测到时）、nginx/caddy 已显式占用的 IP、服务器主 IP、
--used-file / --exclude 里的 IP、--existing-domains 解析到的 IP、本状态文件里已分给别的站的 IP。
分配规则: 每次选「已分配站数最少」的 C 段，段内取最小的可用 IP；并列时按 C 段轮转，
相邻两个新站尽量不在同一 C 段。IP 不够就报错，不复用。

注意: 现有 deploy_remote.sh 的 vhost 是 `listen 443`（所有 IP），站点落在哪个 IP 由 DNS A 记录决定。
分配结果写成 dns_records.txt（主机|IP），按它改解析后再跑 plan_batch.py（它会核对解析是否落在服务器 IP 段）。
"""
import argparse
import ipaddress
import re
import socket
import sys

from _common import dump_json, load_config, load_json, norm_path, read_text, run_remote, write_text

PROBE = r'''
echo "##BOUND"; ip -4 -o addr show 2>/dev/null | awk '{print $4}'
echo "##NGINX"; (nginx -T 2>/dev/null || true) | grep -E '^\s*listen\s' || true
echo "##CADDY"; for f in /etc/caddy/Caddyfile /etc/caddy/*.caddy /etc/caddy/conf.d/*; do [ -f "$f" ] && cat "$f"; done 2>/dev/null | grep -E 'bind|[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' || true
echo "##SOCK"; (ss -ltnH 2>/dev/null || true) | awk '{print $4}' | grep -E ':(80|443)$' || true
echo "##END"
'''
IP_RE = re.compile(r'\b(\d{1,3}(?:\.\d{1,3}){3})\b')


def parse_probe(text):
    sec, out = None, {'bound': [], 'nginx': [], 'caddy': [], 'sock': []}
    for line in text.splitlines():
        if line.startswith('##'):
            sec = line[2:].strip().lower()
            continue
        if sec == 'bound':
            if '/' in line:
                out['bound'].append(line.strip().split('/')[0])
        elif sec in ('nginx', 'caddy', 'sock'):
            out[sec] += [ip for ip in IP_RE.findall(line) if ip not in ('0.0.0.0', '127.0.0.1')]
    for k in out:
        out[k] = sorted(set(out[k]), key=lambda x: ipaddress.ip_address(x))
    return out


def do_probe():
    cfg = load_config()
    rc, out, err = run_remote(cfg, PROBE, timeout=120)
    if rc != 0 or '##END' not in out:
        sys.exit('探测失败 rc=%s %s' % (rc, err.strip()[:300]))
    p = parse_probe(out)
    p['server_ip'] = (cfg.get('server') or {}).get('ip')
    return p


def expand_pool(spec):
    spec = spec.strip()
    if not spec or spec.startswith('#'):
        return []
    if '/' in spec:
        net = ipaddress.ip_network(spec, strict=False)
        return [str(h) for h in net.hosts()]
    if '-' in spec:
        a, b = [x.strip() for x in spec.split('-', 1)]
        start = ipaddress.ip_address(a)
        end = ipaddress.ip_address(b if '.' in b else a.rsplit('.', 1)[0] + '.' + b)
        if end < start:
            raise ValueError('区间写反了: %s' % spec)
        return [str(ipaddress.ip_address(i)) for i in range(int(start), int(end) + 1)]
    return [str(ipaddress.ip_address(spec))]


def cseg(ip):
    return ip.rsplit('.', 1)[0]


def read_hosts(opt):
    if opt.plan:
        return [x.get('domain') or x['key'] for x in load_json(norm_path(opt.plan))]
    hosts = []
    for line in read_text(norm_path(opt.hosts)).splitlines():
        f = [x.strip() for x in line.split('|')]
        if not f[0] or f[0].startswith('#'):
            continue
        if len(f) >= 2 and '.' not in f[0]:
            h = ('www.' + f[1]) if f[0] in ('@', 'www') else '%s.%s' % (f[0], f[1])
        else:
            h = f[0]
        if h not in hosts:
            hosts.append(h)
    return hosts


def resolve_all(path):
    ips = set()
    for line in read_text(norm_path(path)).splitlines():
        d = line.strip().split('|')[0].strip()
        if not d or d.startswith('#'):
            continue
        for name in {d, d if d.startswith('www.') else 'www.' + d}:
            try:
                ips |= {x[4][0] for x in socket.getaddrinfo(name, 443, socket.AF_INET)}
            except OSError:
                pass
    return ips


def cmd_probe(opt):
    p = do_probe()
    print('网卡已绑定 %d 个 IPv4 | nginx 显式监听 %d | caddy %d | 80/443 套接字 %d'
          % (len(p['bound']), len(p['nginx']), len(p['caddy']), len(p['sock'])))
    if opt.save:
        dump_json(norm_path(opt.save), p)
        print('已保存', norm_path(opt.save))
    return 0


def cmd_allocate(opt):
    specs = list(opt.pool or [])
    if opt.pool_file:
        specs += read_text(norm_path(opt.pool_file)).splitlines()
    pool = []
    for s in specs:
        for ip in expand_pool(s):
            if ip not in pool:
                pool.append(ip)
    if not pool:
        sys.exit('IP 池为空：用 --pool 或 --pool-file')

    probe = load_json(norm_path(opt.probe_file)) if opt.probe_file else (do_probe() if opt.probe else None)
    skip = {}
    if probe:
        bound = set(probe['bound'])
        for ip in pool:
            if ip not in bound:
                skip[ip] = '未绑定在网卡上'
        for k in ('nginx', 'caddy', 'sock'):
            for ip in probe.get(k, []):
                skip[ip] = '%s 已占用' % k
        if probe.get('server_ip'):
            skip[probe['server_ip']] = '服务器主 IP'
    else:
        print('提示: 没有 --probe/--probe-file，无法确认池 IP 是否已绑定在网卡上')
    if opt.used_file:
        for line in read_text(norm_path(opt.used_file)).splitlines():
            for ip in IP_RE.findall(line):
                skip[ip] = 'used-file'
    for ip in opt.exclude or []:
        skip[ip] = 'exclude'
    if opt.existing_domains:
        for ip in resolve_all(opt.existing_domains):
            skip[ip] = '已建站点在用'

    sp = norm_path(opt.state)
    state = load_json(sp) if sp.exists() else {'version': 1, 'sites': {}}
    taken = {v['ip']: h for h, v in state['sites'].items()}
    hosts = read_hosts(opt)
    free = [ip for ip in pool if ip not in skip and ip not in taken]
    by_seg = {}
    for ip in sorted(free, key=lambda x: ipaddress.ip_address(x)):
        by_seg.setdefault(cseg(ip), []).append(ip)
    load = {}
    for v in state['sites'].values():
        load[cseg(v['ip'])] = load.get(cseg(v['ip']), 0) + 1
    segs = list(by_seg)
    last_seg = None
    new = [h for h in hosts if h not in state['sites']]
    if len(new) > len(free):
        sys.exit('IP 不够：%d 个新站，池里可用 %d 个（跳过 %d 个）' % (len(new), len(free), len([i for i in pool if i in skip or i in taken])))
    for n, h in enumerate(new):
        cands = [s for s in segs if by_seg[s]]
        cands.sort(key=lambda s: (load.get(s, 0), s == last_seg, (segs.index(s) - n) % len(segs)))
        s = cands[0]
        ip = by_seg[s].pop(0)
        state['sites'][h] = {'ip': ip, 'c_segment': s + '.0/24'}
        load[s] = load.get(s, 0) + 1
        last_seg = s
    dump_json(sp, state)
    lines = ['%s|%s' % (h, state['sites'][h]['ip']) for h in hosts]
    if opt.dns_out:
        write_text(norm_path(opt.dns_out), '\n'.join(lines) + '\n')
    print('新分配 %d 个站（保留已有 %d 个）| 池 %d 个 IP，跳过 %d 个 | 状态 %s'
          % (len(new), len(hosts) - len(new), len(pool), len([i for i in pool if i in skip]), sp))
    seg_count = {}
    for h in hosts:
        seg_count[state['sites'][h]['c_segment']] = seg_count.get(state['sites'][h]['c_segment'], 0) + 1
    print('C 段分布:', ', '.join('%s×%d' % kv for kv in sorted(seg_count.items())))
    for l in lines:
        print(' ', l)
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('probe')
    p.add_argument('--save')
    p = sub.add_parser('allocate')
    p.add_argument('--pool', action='append')
    p.add_argument('--pool-file')
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--hosts')
    g.add_argument('--plan')
    p.add_argument('--probe', action='store_true', help='现场 SSH 探测一次')
    p.add_argument('--probe-file', help='probe --save 保存的结果')
    p.add_argument('--used-file')
    p.add_argument('--exclude', action='append')
    p.add_argument('--existing-domains', help='已建站域名清单，解析到的 IP 视为已用')
    p.add_argument('--state', default='建站批量/ip_alloc.json')
    p.add_argument('--dns-out')
    opt = ap.parse_args()
    sys.exit({'probe': cmd_probe, 'allocate': cmd_allocate}[opt.cmd](opt))


if __name__ == '__main__':
    main()
