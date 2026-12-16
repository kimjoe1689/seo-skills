# -*- coding: utf-8 -*-
"""Server-wide s2s ad injection: check / add sites to the 免广告名单 (no-ad host list).

The server's nginx.conf includes s2s_sub_filter.conf: an OpenResty Lua body filter that appends an ad script
(full-screen ad + redirect) to every text/html response for mobile user agents, unless the request Host is in
/www/server/nginx/conf/s2s_no_ad_hosts.txt. The list is read by init_by_lua, so changes need a reload.
A freshly deployed site that is not listed looks fine on desktop but jumps away on phones.

deploy_atomic.py adds every deployed site automatically (before its single reload) and checks the mobile page.
Use this script for sites deployed earlier, by hand or by the old pipeline.

  python noad_hosts.py --batch shen45                 # check only: listed? mobile page == desktop page?
  python noad_hosts.py --domains a.cn,www.b.cn --apply
  python noad_hosts.py --file 建站批量/new_hosts.txt --apply

--apply: back up the list, append missing host names (root + www for www sites), nginx -t, reload,
then re-check every site. The list is only appended to; nothing is removed.
"""
import argparse
import json
import re
import sys

from _common import load_config, norm_path, read_text, run_remote

LIST = '/www/server/nginx/conf/s2s_no_ad_hosts.txt'
HOST_RE = re.compile(r'^(?=.{4,253}$)([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}$')

REMOTE = r'''set -u
L=%(list)s
NGINX_BIN=$(command -v nginx || echo /www/server/nginx/sbin/nginx); [ -x "$NGINX_BIN" ] || NGINX_BIN=/www/server/nginx/sbin/nginx
UA_M='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
UA_D='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
SITES="%(sites)s"; NAMES="%(names)s"; APPLY=%(apply)d
if ! grep -rqs s2s_no_ad_hosts "$(dirname "$L")"; then echo "##NOINJECT"; fi
check() {
  for h in $SITES; do
    inl=no; grep -qxF "$h" "$L" 2>/dev/null && inl=yes
    m=$(curl -s -m 15 -A "$UA_M" --resolve "$h:443:127.0.0.1" "https://$h/" | md5sum)
    d=$(curl -s -m 15 -A "$UA_D" --resolve "$h:443:127.0.0.1" "https://$h/" | md5sum)
    same=no; [ "$m" = "$d" ] && same=yes
    echo "##H $h $inl $same"
  done
}
if [ "$APPLY" = 1 ]; then
  [ -f "$L" ] || touch "$L"
  B=$L.bak_$(date +%%Y%%m%%d_%%H%%M%%S); cp -p "$L" "$B"
  [ -s "$L" ] && [ -n "$(tail -c1 "$L")" ] && echo >> "$L"
  n=0; for h in $NAMES; do grep -qxF "$h" "$L" || { echo "$h" >> "$L"; n=$((n + 1)); }; done
  echo "##ADDED $n $B"
  if ! $NGINX_BIN -t >/tmp/noad_t.log 2>&1; then cp -p "$B" "$L"; echo "##FATAL nginx -t 未通过，名单已还原: $(tail -1 /tmp/noad_t.log)"; exit 3; fi
  $NGINX_BIN -s reload && sleep 4 && echo "##RELOADED"
fi
check
'''


def hosts_from(opt):
    out = []
    if opt.batch:
        cfg = load_config()
        bdir = norm_path((cfg.get('paths') or {}).get('batch_root') or '建站批量') / ('batch_' + opt.batch)
        out += [x['domain'] for x in json.loads(read_text(bdir / 'plan.json'))]
    if opt.domains:
        out += opt.domains.split(',')
    if opt.file:
        out += [ln.split('\t')[0].split('|')[0] for ln in read_text(norm_path(opt.file)).splitlines()]
    seen, hosts = set(), []
    for h in out:
        h = h.strip().lower().rstrip('.')
        if not h or h.startswith('#') or h in seen:
            continue
        if not HOST_RE.match(h):
            sys.exit('主机名不合法: %r' % h)
        seen.add(h)
        hosts.append(h)
    return hosts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--batch', help='批次号，读 建站批量/batch_<N>/plan.json 的 domain')
    ap.add_argument('--domains', help='逗号分隔；裸根域会按 www.<根域> 检查')
    ap.add_argument('--file', help='每行一个域名（可带 Tab/| 后缀）')
    ap.add_argument('--apply', action='store_true', help='补进名单 + nginx -t + reload，再复查')
    opt = ap.parse_args()
    raw = hosts_from(opt)
    if not raw:
        sys.exit('没有要处理的域名')
    sites, names = [], []
    for h in raw:  # serve-able host (www for bare roots, as deployed) + every name a visitor may type
        site = h if h.count('.') >= 2 else 'www.' + h
        sites.append(site)
        names += [site] + ([site[4:]] if site.startswith('www.') else [])
    sites, names = list(dict.fromkeys(sites)), list(dict.fromkeys(names))
    cfg = load_config()
    script = REMOTE % {'list': (cfg.get('server') or {}).get('noad_hosts') or LIST, 'sites': ' '.join(sites),
                       'names': ' '.join(names), 'apply': 1 if opt.apply else 0}
    rc, out, err = run_remote(cfg, script, timeout=900)
    bad = 0
    for line in out.splitlines():
        if line.startswith('##NOINJECT'):
            print('服务器没有引用 s2s_no_ad_hosts（没有全局广告注入），名单不起作用也不需要')
        elif line.startswith('##ADDED'):
            _, n, bak = line.split(' ', 2)
            print('名单新增 %s 个主机名，原文件备份 %s' % (n, bak))
        elif line.startswith(('##FATAL', '##RELOADED')):
            print(line)
        elif line.startswith('##H '):
            _, h, inl, same = line.split()
            ok = inl == 'yes' and same == 'yes'
            bad += not ok
            print('%-6s %-30s 名单内=%-3s 手机页=电脑页 %s' % ('PASS' if ok else 'FAIL', h, inl, same))
    if rc != 0 and not out:
        sys.exit('SSH 失败: %s' % err[-300:])
    print('共 %d 站，未通过 %d' % (len(sites), bad))
    return 1 if bad or rc else 0


if __name__ == '__main__':
    sys.exit(main())
