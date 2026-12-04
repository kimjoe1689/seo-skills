# -*- coding: utf-8 -*-
"""上线前只读自检。

用法:
  python scripts/preflight_check.py
  python scripts/preflight_check.py --check-dns
  python scripts/preflight_check.py --check-remote
  python scripts/preflight_check.py --check-dns --check-remote
"""
from __future__ import annotations

import argparse
import os
import re
import socket
import subprocess
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seo_config import (
    CFG_PATH, WORKDIR, SERVER_IP, SSH_PORT, SSH_KEY, SSH, SITE_ROOT,
    BAIDU_TONGJI_ID, DOMAIN_FILE, LIBS, POOL, TPL_ROOT, BATCH_ROOT,
    BING_API_KEYS, CF_API_TOKEN, WEST_ENABLED, WEST_USER, WEST_API_KEY,
    TEMPLATE_MAX, parse_domain_row, IP_PREFIX_66,
)


def ok(msg): print('[OK]', msg)
def warn(msg): print('[WARN]', msg)
def err(msg): print('[ERR]', msg)


def check_config():
    issues = []
    print('\n== config.json ==')
    print('路径:', CFG_PATH)
    if not SERVER_IP or SERVER_IP in ('127.0.0.1', 'YOUR_SERVER_IP'):
        warn('server.ip 仍是本地/占位值: %s（正式部署前请改成真 IP）' % SERVER_IP)
    else:
        ok('server.ip = %s' % SERVER_IP)
    ok('server.ssh_port = %s' % SSH_PORT)
    if not SSH_KEY:
        warn('server.ssh_key 为空（本地渲染可用；--check-remote 需要密钥）')
    elif not os.path.isfile(SSH_KEY):
        err('SSH 密钥文件不存在: %s' % SSH_KEY)
        issues.append('ssh_key_missing')
    else:
        ok('SSH 密钥存在: %s' % SSH_KEY)
    if not re.fullmatch(r'[0-9a-f]{32}', BAIDU_TONGJI_ID or ''):
        warn('baidu_tongji_id 不是 32 位十六进制（抽检可用假值，上线需真实 ID）')
    else:
        if BAIDU_TONGJI_ID.startswith('0123456789'):
            warn('baidu_tongji_id 像是本地测试假值')
        else:
            ok('baidu_tongji_id 格式正确')
    if not BING_API_KEYS:
        warn('bing.api_keys 为空（推送前再填）')
    else:
        ok('bing.api_keys = %d 个' % len(BING_API_KEYS))
    if not CF_API_TOKEN:
        warn('cloudflare.api_token 为空（接 CF 前再填；也可用环境变量 CF_API_TOKEN）')
    else:
        ok('cloudflare.api_token 已配置')
    if WEST_ENABLED and (not WEST_USER or not WEST_API_KEY):
        err('west_dns.enabled=true 但 username/api_key 不完整')
        issues.append('west_dns')
    for tp, path in LIBS.items():
        if os.path.isfile(path) and open(path, encoding='utf-8').read().strip():
            ok('词库 %s: %s' % (tp, path))
        else:
            warn('词库缺失或空: %s' % path)
    if os.path.isdir(TPL_ROOT):
        ok('模板根目录: %s' % TPL_ROOT)
    else:
        err('模板根目录不存在: %s' % TPL_ROOT)
        issues.append('templates')
    if os.path.isdir(POOL):
        ok('素材池: %s' % POOL)
    else:
        warn('素材池目录不存在: %s' % POOL)
    print('模板上限:', TEMPLATE_MAX)
    return issues


def check_domains():
    issues = []
    print('\n== 域名表 ==')
    print('路径:', DOMAIN_FILE)
    if not os.path.isfile(DOMAIN_FILE):
        err('域名表不存在')
        return ['domains_missing']
    rows = []
    for i, line in enumerate(open(DOMAIN_FILE, encoding='utf-8-sig'), 1):
        if not line.strip() or line.strip().startswith('#'):
            continue
        try:
            row = parse_domain_row(line)
        except ValueError as e:
            err('L%d: %s' % (i, e))
            issues.append('format')
            continue
        if row:
            rows.append(row)
    if not rows:
        warn('域名表无有效行')
        return issues
    hosts = [r['host'] for r in rows]
    roots = [r['root'] for r in rows]
    dup_h = [h for h, n in Counter(hosts).items() if n > 1]
    dup_r = [h for h, n in Counter(roots).items() if n > 1]
    if dup_h:
        err('重复主机: %s' % ', '.join(dup_h))
        issues.append('dup_host')
    if dup_r:
        warn('重复根域（多前缀同根可能是刻意）: %s' % ', '.join(dup_r))
    by = Counter(r['type'] for r in rows)
    ok('有效行 %d | 类型分布 %s' % (len(rows), dict(by)))
    for r in rows[:8]:
        print('  -', r['prefix'], r['root'], '->', r['host'], '[%s]' % r['type'], r.get('line') or '')
    if len(rows) > 8:
        print('  ... 另有 %d 行' % (len(rows) - 8))
    return issues


def resolve_a(host):
    try:
        infos = socket.getaddrinfo(host, 80, socket.AF_INET, socket.SOCK_STREAM)
        return sorted({x[4][0] for x in infos})
    except Exception:
        return []


def check_dns(rows=None):
    issues = []
    print('\n== DNS 检查 ==')
    if rows is None:
        rows = []
        for line in open(DOMAIN_FILE, encoding='utf-8-sig'):
            if line.strip() and not line.strip().startswith('#'):
                try:
                    r = parse_domain_row(line)
                    if r:
                        rows.append(r)
                except ValueError:
                    pass
    if not rows:
        warn('无域名可查')
        return ['no_domains']
    target = SERVER_IP
    prefixes = IP_PREFIX_66
    ok_n = bad_n = 0
    for r in rows:
        for h in sorted({r['host'], r['root'], 'www.' + r['root']}):
            ips = resolve_a(h)
            if not ips:
                warn('%s 无 A 记录' % h)
                bad_n += 1
                continue
            hit = target in ips or (prefixes and all(any(ip.startswith(p) for p in prefixes) for ip in ips))
            if hit:
                ok('%s -> %s' % (h, ','.join(ips)))
                ok_n += 1
            else:
                err('%s -> %s （期望 %s / 前缀 %s）' % (h, ','.join(ips), target, prefixes or '-'))
                bad_n += 1
                issues.append('dns:' + h)
    print('DNS 汇总: 通过探测 %d, 异常 %d' % (ok_n, bad_n))
    return issues


def check_remote():
    issues = []
    print('\n== 远程 SSH 检查 ==')
    if SERVER_IP in ('127.0.0.1', 'YOUR_SERVER_IP'):
        warn('跳过远程：server.ip 仍是本地占位')
        return []
    if SSH_KEY and not os.path.isfile(SSH_KEY):
        err('无法远程：密钥不存在')
        return ['ssh_key_missing']
    cmd = (
        'set -e; '
        'echo HOST=$(hostname); '
        'nginx -t >/tmp/nginx_t.out 2>&1 && echo NGINX_T=OK || (echo NGINX_T=FAIL; tail -2 /tmp/nginx_t.out); '
        'test -d %s && echo SITE_ROOT=OK || echo SITE_ROOT=MISSING; '
        'touch %s/.preflight_write_test && rm -f %s/.preflight_write_test && echo WRITABLE=OK || echo WRITABLE=FAIL; '
        'command -v bt >/dev/null && echo BT=OK || echo BT=NO'
    ) % (SITE_ROOT, SITE_ROOT, SITE_ROOT)
    try:
        r = subprocess.run(list(SSH) + [cmd], capture_output=True, timeout=45)
    except Exception as e:
        err('SSH 调用失败: %s' % e)
        return ['ssh_fail']
    out = (r.stdout or b'').decode('utf-8', 'replace')
    err_t = (r.stderr or b'').decode('utf-8', 'replace')
    print(out.strip() or err_t[-400:])
    if r.returncode != 0:
        err('SSH 退出码 %d' % r.returncode)
        issues.append('ssh_rc')
    if 'NGINX_T=FAIL' in out:
        issues.append('nginx')
    if 'SITE_ROOT=MISSING' in out or 'WRITABLE=FAIL' in out:
        issues.append('site_root')
    if 'HOST=' in out and not issues:
        ok('远程连通与目录可写检查通过')
    return issues


def main():
    ap = argparse.ArgumentParser(description='上线前自检（默认只读本地）')
    ap.add_argument('--check-dns', action='store_true')
    ap.add_argument('--check-remote', action='store_true')
    a = ap.parse_args()
    print('WORKDIR', WORKDIR)
    all_issues = []
    all_issues += check_config()
    all_issues += check_domains()
    if a.check_dns:
        all_issues += check_dns()
    if a.check_remote:
        all_issues += check_remote()
    print('\n== 汇总 ==')
    if all_issues:
        err('发现问题 %d 项: %s' % (len(all_issues), ', '.join(all_issues[:20])))
        sys.exit(1)
    ok('自检通过（未发现阻断项）')
    if not a.check_dns:
        print('提示: 加 --check-dns 可批量验 A 记录')
    if not a.check_remote:
        print('提示: 加 --check-remote 可测 SSH/Nginx/目录可写')
    sys.exit(0)


if __name__ == '__main__':
    main()
