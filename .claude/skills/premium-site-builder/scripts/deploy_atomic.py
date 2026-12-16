# -*- coding: utf-8 -*-
"""原子发布 + Fail-Closed 部署（替代 deploy_batch_par.py 的增强版；旧脚本保留不动）。

用法:
  python deploy_atomic.py --batch NN [--only k1,k2]            # 默认只预演：本地自检 + 渲染/检查 vhost，不连服务器
  python deploy_atomic.py --batch NN [--only k1,k2] --apply    # 操作员授权部署后才加 --apply
      [--no-reload] [--wait 300] [--keep 3] [--skip-verify]

流程:
  1. 本地预检（任一项不过，该站不上传）:
     check_site.py 门禁 0 错误 → stage_check.py（死链、媒体存在且 >0 字节、无盗链、HTML/CSS 结构）
     → 文本文件统一 UTF-8 无 BOM + LF → 渲染 vhost 并做结构检查
  2. 打包（站点 + 文件清单 + vhost + 限流配置 + 服务器端自检脚本），一次 SSH 流式上传并解包到 /tmp
  3. 第二次 SSH 运行 remote/atomic_deploy.sh：基线 nginx -t → 逐站暂存复检 → 逐站换 vhost 并 nginx -t（失败只回滚该站）
     → renameat2 原子交换站点目录 → 统一 HUP 一次 → 每站首页非 200 自动回滚目录与配置
  4. 自动调用 verify_live（服务器端）：200、标题精确匹配、图片/MP4 200 且 >0、站内死链抽查
"""
import argparse
import datetime as _dt
import io
import json
import re
import subprocess
import sys
import tarfile
import time
from pathlib import Path

from _common import HERE, dump_json, load_config, load_json, norm_path, read_text, repo_root, ssh_cmd
import nginx_conf
import stage_check

TEXT_EXT = {'.html', '.css', '.js', '.xml', '.txt', '.json', '.svg'}


def plan_sites(opt):
    cfg = load_config()
    bdir = norm_path((cfg.get('paths') or {}).get('batch_root') or '建站批量') / ('batch_' + opt.batch)
    plan = load_json(bdir / 'plan.json')
    if opt.only:
        want = set(opt.only.split(','))
        plan = [x for x in plan if x['key'] in want]
    for x in plan:
        x['build'] = bdir / 'sites' / x['key'] / 'build'
    return bdir, plan


def normalize(build):
    n = 0
    for f in build.rglob('*'):
        if f.is_file() and f.suffix.lower() in TEXT_EXT:
            b = f.read_bytes()
            try:
                s = b.decode('utf-8-sig')
            except UnicodeDecodeError:
                raise SystemExit('%s 不是 UTF-8' % f)
            nb = s.replace('\r\n', '\n').replace('\r', '\n').encode('utf-8')
            if nb != b:
                f.write_bytes(nb)
                n += 1
    return n


def preflight(x):
    b = x['build']
    if not (b / 'index.html').exists():
        return '没有 build'
    gate = repo_root() / 'skill' / 'premium-site-builder' / 'scripts' / 'check_site.py'
    r = subprocess.run([sys.executable, str(gate), '--site', str(b), '--line', x['line'], '--type', x['type']],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        return '门禁未过: ' + ' | '.join(l for l in r.stdout.splitlines() if l.startswith(' -'))[:300]
    # plan entries marked legacy_media (transitional: per-work media not generated yet) only warn on same-site duplicates
    r = subprocess.run([sys.executable, str(HERE / 'seo_gate.py'), '--site', str(b), '--host', x['domain']]
                       + (['--home-title', x['home_title']] if x.get('home_title') else [])
                       + (['--allow-dup-media'] if x.get('legacy_media') else []),
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        return 'SEO/文案门禁未过: ' + ' | '.join(l.strip() for l in r.stdout.splitlines() if l.startswith(' -'))[:300]
    normalize(b)
    errs, _ = stage_check.check(str(b))
    if errs:
        return '自检未过: ' + '; '.join(errs[:3])
    return None


def site_dir(x):
    return x['root'] if x['prefix'] in ('www', '@') else x['domain']


def build_package(ok, acme_env=None):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as t:
        def add_bytes(name, data, mode=0o644):
            ti = tarfile.TarInfo(name)
            ti.size = len(data)
            ti.mtime = int(time.time())
            ti.mode = mode
            t.addfile(ti, io.BytesIO(data))
        if acme_env:  # DNS API credentials for DNS-01: 0600 in the package, deleted by atomic_deploy.sh on exit
            add_bytes('acme_dns.env', norm_path(acme_env).read_bytes(), 0o600)
        lines = []
        for x in ok:
            host, d = x['domain'], site_dir(x)
            conf, _ = nginx_conf.render(host, x['root'], x['prefix'])
            add_bytes('confs/%s.conf' % d, conf.encode('utf-8'))
            add_bytes('manifests/%s.json' % host,
                      json.dumps(stage_check.file_manifest(str(x['build'])), ensure_ascii=False).encode('utf-8'))
            t.add(str(x['build']), arcname='sites/' + host)
            lines.append('%s %s %s %s' % (x['prefix'], host, x['root'], d))
        add_bytes('sites.txt', ('\n'.join(lines) + '\n').encode('utf-8'))
        add_bytes('limits.conf', nginx_conf.limits().encode('utf-8'))
        add_bytes('stage_check.py', (HERE / 'stage_check.py').read_bytes())
        add_bytes('atomic_deploy.sh', read_text(HERE / 'remote' / 'atomic_deploy.sh').encode('utf-8'))
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--batch', required=True)
    ap.add_argument('--only')
    ap.add_argument('--apply', action='store_true', help='真正部署（需操作员授权）')
    ap.add_argument('--no-reload', action='store_true')
    ap.add_argument('--wait', type=int, default=300)
    ap.add_argument('--keep', type=int, default=3)
    ap.add_argument('--skip-verify', action='store_true')
    ap.add_argument('--acme-dns', help='DNS-01 验证用的 acme.sh DNS 插件，如 dns_ali / dns_cf / dns_dp（默认 HTTP-01 webroot）')
    ap.add_argument('--acme-env', help='DNS API 凭据文件（KEY=VALUE 每行一个，如 Ali_Key=…），只随包上传、用完即删，不打印')
    ap.add_argument('--acme-email', help='Let\'s Encrypt 账户邮箱（可选）')
    ap.add_argument('--certbot', action='store_true', help='服务器没有 acme.sh 时用发行版 certbot 签发（可不填邮箱）')
    ap.add_argument('--cert-min-days', type=int, default=7, help='证书剩余有效期少于这个天数就重新签发')
    ap.add_argument('--no-noad', action='store_true', help='不把本批站点加入服务器 s2s 免广告名单（默认会加，否则手机端会被注入广告并跳转）')
    opt = ap.parse_args()

    bdir, plan = plan_sites(opt)
    ok, report = [], {}
    for x in plan:
        why = preflight(x)
        if not why:
            conf, _ = nginx_conf.render(x['domain'], x['root'], x['prefix'])
            for variant in (conf, conf.replace('#BR# ', '').replace('#LIM# ', '').replace('#NOAD# ', '')):
                errs = nginx_conf.lint(variant)
                if errs:
                    why = 'vhost 结构检查未过: ' + '; '.join(errs[:3])
                    break
        report[x['domain']] = why or 'ready'
        print('%-32s %s' % (x['domain'], why or '预检通过'))
        if not why:
            ok.append(x)
    print('预检通过 %d / %d' % (len(ok), len(plan)))
    if not opt.apply or not ok:
        print('（预演模式，没有连接服务器。操作员授权后加 --apply 部署）' if not opt.apply else '没有可部署的站')
        return 0 if ok or not plan else 1

    cfg = load_config()
    ts = time.strftime('%Y%m%d_%H%M%S')
    pkg = '/tmp/seo_atomic_%s' % ts
    acme = cfg.get('acme') or {}
    acme_dns = opt.acme_dns or acme.get('dns')
    acme_env = opt.acme_env or acme.get('env_file')
    if acme_dns and not re.fullmatch(r'dns_[a-z0-9_]+', acme_dns):
        sys.exit('--acme-dns 应是 acme.sh 的 DNS 插件名，例如 dns_ali')
    data = build_package(ok, acme_env if acme_dns else None)
    print('上传包 %.1f MB …' % (len(data) / 1e6))
    r = subprocess.run(ssh_cmd(cfg) + ['mkdir -p %s && tar -xzf - -C %s' % (pkg, pkg)], input=data, capture_output=True)
    if r.returncode != 0:
        sys.exit('上传失败，服务器未改动: %s' % r.stderr.decode('utf-8', 'replace')[:300])
    env = 'KEEP=%d WAIT=%d RELOAD=%d CERT_MIN_DAYS=%d' % (opt.keep, opt.wait, 0 if opt.no_reload else 1, opt.cert_min_days)
    if acme_dns:
        env += ' ACME_DNS=%s' % acme_dns
    email = opt.acme_email or acme.get('email')
    if email and re.fullmatch(r'[\w.+-]+@[\w-]+(\.[\w-]+)+', email):
        env += ' ACME_EMAIL=%s CERTBOT_EMAIL=%s' % (email, email)
    if opt.certbot or acme.get('certbot'):
        env += ' CERTBOT=1'
    site_root = (cfg.get('server') or {}).get('site_root')
    if site_root:
        env += ' WWW=%s' % site_root
    noad = (cfg.get('server') or {}).get('noad_hosts')  # s2s 免广告名单路径（默认 /www/server/nginx/conf/s2s_no_ad_hosts.txt）
    if noad and re.fullmatch(r'/[\w./-]+', noad):
        env += ' NOAD_HOSTS=%s' % noad
    if opt.no_noad:
        env += ' NOAD_AUTO=0'
    cmd = 'cd %s && %s bash atomic_deploy.sh %s; rc=$?; rm -rf %s/sites %s/acme_dns.env; exit $rc' % (pkg, env, pkg, pkg, pkg)
    r = subprocess.run(ssh_cmd(cfg) + [cmd], capture_output=True, timeout=3600)
    out = r.stdout.decode('utf-8', 'replace')
    results, noad = {}, {}
    for line in out.splitlines():
        if line.startswith('##SITE '):
            _, host, status, *rest = line.split(' ', 3) + ['']
            results[host] = {'status': status, 'detail': rest[0] if rest else ''}
        if line.startswith('##NOAD '):
            _, host, st, *rest = line.split(' ', 3) + ['']
            noad[host] = (st, rest[0] if rest else '')
        if line.startswith(('##FATAL', '##NOTE', '##FEATURES', '##SUMMARY')):
            print(line)
    for x in ok:
        res = results.get(x['domain'], {'status': 'UNKNOWN', 'detail': '服务器没有返回该站结果'})
        na = noad.get(x['domain'])
        if na:
            res['noad'] = na[0]
        print('%-32s %-8s %s%s' % (x['domain'], res['status'], res['detail'], '' if not na else '  免广告=%s %s' % na))
    dump_json(bdir / ('atomic_deploy_%s.json' % ts), {'preflight': report, 'deploy': results, 'stderr': r.stderr.decode('utf-8', 'replace')[-2000:]})
    good = [x for x in ok if results.get(x['domain'], {}).get('status') == 'OK']
    if good:  # publish record + 24h/72h/7d review dates (append-only, first-seen time kept)
        import publish_log
        publish_log.run(bdir, good, _dt.datetime.now().strftime('%Y-%m-%d %H:%M'))
    if good and not opt.skip_verify and not opt.no_reload:
        print('---- 闭环验收 ----')
        v = subprocess.run([sys.executable, str(HERE / 'verify_live.py'), '--batch', opt.batch,
                            '--only', ','.join(x['key'] for x in good), '--from', 'server', '--links', '40'])
        if v.returncode != 0:
            return 1
    bad_noad = [h for h, (st, _) in noad.items() if st != 'ok']
    if bad_noad:
        print('免广告名单未生效（手机端仍被注入）: %s' % ' '.join(bad_noad))
    return 0 if len(good) == len(ok) and r.returncode == 0 and not bad_noad else 1


if __name__ == '__main__':
    sys.exit(main())
