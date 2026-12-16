# -*- coding: utf-8 -*-
"""部署后闭环验收（Windows 本机可跑；默认在服务器上执行，一次 SSH）。

用法:
  python verify_live.py --batch NN [--only k1,k2] [--from server|local] [--reload] [--wait 300]
  python verify_live.py --sites sites.txt  ...     # 每行: 主机|期望标题|IP(可选)|本地build目录(可选)

每站检查:
  1. GET https://<主机>/ 返回 200（server 模式经 127.0.0.1 + SNI 直连源站，local 模式连分配的 IP 或公网 DNS）
  2. <title> 与本地 build/index.html 的标题精确一致（HTML 实体解码后逐字比较）
  3. 页面引用的全部 .mp4 和图片（src / poster / <source>）逐个请求：状态 200 且大小 > 0
  4. 每个 .mp4 发 Range: bytes=0-1023，必须 206 + Content-Range（拖动进度条不卡）
  5. 首页引用的 JS/CSS 200；内联脚本做括号配对检查（服务器端没有浏览器，真实报错用 qa_shots 截图检查）
  6. 死链抽查：首页站内链接 + 每个被抽到页面的站内链接，最多 --links 个，全部 200
  7. --load N：对首页、一个内页、一个图片做 N 个并发请求（经 127.0.0.1，限流对本机豁免），统计 5xx/超时，必须为 0
  8. 证书：默认开启完整 TLS 校验（证书链 + 主机名，等同 curl 不加 -k）；拒绝自签名；剩余有效期 < --cert-days 天报错
  9. 301 链：www 组的 http://根域、http://www、https://根域 必须各自一跳 301 到 https://www.<根域>/（保留路径）；
     其他前缀站 http:// 一跳 301 到 https://
 10. 规范域：首页 canonical、og:url、sitemap.xml 全部 <loc>、robots.txt 的 Sitemap 都必须是 https://<主机>/
 11. 内容：首页、/faq/、一个作品页做穿帮词/不实宣称黑名单扫描；邮箱只能是 contact@<根域>；
     /faq/ 必须有 FAQPage（5–7 条，且每条问答在页面可见）；作品页有视频时 VideoObject.duration 为 ISO 8601；
     sitemap 里专题页 /tag/ ≥ 3 个
--insecure 仅供本地测试（跳过证书校验，同时把“证书”项记为不通过）；--cafile 指定测试 CA；
--skip redirect,content 跳过 301 链 / 内容检查（老引擎建的站体检时用，新站发布验收不要跳）。
服务器端先做 `nginx -t`；只有带 --reload 且语法通过时才平滑重载（向 master 进程发 HUP，
不重复发；大内存 nginx 新 worker 起来可能要 2~5 分钟，--wait 秒内轮询首个站直到 200）。
结果写 verify_live.json，任何一站不通过则退出码 1。
"""
import argparse
import json
import sys
from html import unescape
import re

from _common import dump_json, load_config, norm_path, read_text, repo_root, run_remote
from sitekit.copy import FALSE_CLAIMS_RE, LEAK_RE
from sitekit.model import root_domain

CHECK = r'''
import http.client, json, re, socket, ssl, sys, time
from html import unescape
from concurrent.futures import ThreadPoolExecutor
UA = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
UA_MOBILE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
CTX = ssl.create_default_context()
def set_tls(cafile=None, insecure=False):
    global CTX
    CTX = ssl.create_default_context(cafile=cafile) if cafile else ssl.create_default_context()
    if insecure:
        CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
ISO = re.compile(r'^PT(?:\d+H)?(?:\d+M)?(?:\d+(?:\.\d+)?S)?$')
LEAK = re.compile(LEAK_P, re.I); FALSE = re.compile(FALSE_P)

def req(host, path, ip, method='GET', limit=None, headers=None):
    addr, port = (ip.rsplit(':', 1)[0], int(ip.rsplit(':', 1)[1])) if ip and ':' in ip else (ip, 443)
    err = ''
    for i in range(2):
        try:
            c = http.client.HTTPSConnection(host, port, timeout=25, context=CTX)
            if addr:
                c.sock = CTX.wrap_socket(socket.create_connection((addr, port), 25), server_hostname=host)
            h = {'User-Agent': UA, 'Accept-Encoding': 'identity', 'Host': host}
            h.update(headers or {})
            c.request(method, path, headers=h)
            r = c.getresponse()
            body = r.read(limit) if limit else (r.read() if method == 'GET' else b'')
            cl = r.getheader('Content-Length')
            if headers is not None:
                return r.status, body, dict((k.lower(), v) for k, v in r.getheaders())
            return r.status, body, int(cl) if cl and cl.isdigit() else None
        except ssl.SSLCertVerificationError as e:
            return 0, ('证书校验失败: %s' % (e.verify_message or e)).encode(), None
        except Exception as e:
            err = str(e)
            time.sleep(1)
    return 0, err.encode(), None

def cert_info(host, ip):
    addr, port = (ip.rsplit(':', 1)[0], int(ip.rsplit(':', 1)[1])) if ip and ':' in ip else (ip or host, 443)
    try:
        with socket.create_connection((addr, port), 15) as raw, CTX.wrap_socket(raw, server_hostname=host) as t:
            c = t.getpeercert()
    except ssl.SSLCertVerificationError as e:
        return None, '证书校验失败（curl 不加 -k 会报错）: %s' % (e.verify_message or e)
    except Exception as e:
        return None, '无法建立 TLS 连接: %s' % e
    if not c:
        return None, '未校验证书（--insecure）'
    subj, iss = dict(x[0] for x in c['subject']), dict(x[0] for x in c['issuer'])
    days = int((ssl.cert_time_to_seconds(c['notAfter']) - time.time()) // 86400)
    info = {'issuer': iss.get('organizationName') or iss.get('commonName'), 'days_left': days,
            'san': [v for k, v in c.get('subjectAltName', ()) if k == 'DNS']}
    if subj == iss:
        return info, '自签名证书'
    return info, None

def hop(url, ip):
    """one request without following redirects -> (status, Location)"""
    sch, rest = url.split('://', 1)
    host, path = (rest.split('/', 1) + [''])[:2]
    addr = ip.rsplit(':', 1)[0] if ip else host
    try:
        if sch == 'https':
            c = http.client.HTTPSConnection(host, 443, timeout=20, context=CTX)
            c.sock = CTX.wrap_socket(socket.create_connection((addr, 443), 20), server_hostname=host)
        else:
            c = http.client.HTTPConnection(host, 80, timeout=20)
            c.sock = socket.create_connection((addr, 80), 20)
        c.request('GET', '/' + path, headers={'User-Agent': UA, 'Host': host})
        r = c.getresponse()
        return r.status, r.getheader('Location') or ''
    except ssl.SSLCertVerificationError as e:
        return 0, '证书校验失败: %s' % (e.verify_message or e)
    except Exception as e:
        return 0, str(e)

def visible(html):
    t = re.sub(r'<(script|style)\b.*?</\1>', ' ', html, flags=re.S | re.I)
    return ' '.join(unescape(re.sub(r'<[^>]+>', ' ', t)).split())

def ld(html):
    out = []
    for js in re.findall(r'<script[^>]+ld\+json[^>]*>(.*?)</script>', html, re.S):
        try:
            o = json.loads(js)
        except ValueError:
            continue
        out.extend(o if isinstance(o, list) else [o])
    return out

def content_checks(host, root, ip, html, errs):
    base = 'https://%s' % host
    pages = {'/': html}
    st, b, _ = req(host, '/faq/', ip)
    if st != 200:
        errs.append('/faq/ HTTP %s' % st)
    else:
        pages['/faq/'] = b.decode('utf-8', 'replace')
    det = next((u for u in local_links(html, host) if re.fullmatch(r'/(video|drama|comic)/[^/]+/', u)), None)
    if det:
        st, b, _ = req(host, det, ip)
        if st == 200:
            pages[det] = b.decode('utf-8', 'replace')
    for u, h in pages.items():
        can = re.search(r'<link rel="canonical" href="([^"]+)"', h)
        if not can or can.group(1).split('#')[0] != base + u:
            errs.append('%s canonical 是 %s，应为 %s' % (u, can and can.group(1), base + u))
        og = re.search(r'property="og:url" content="([^"]+)"', h)
        if og and not og.group(1).startswith(base + '/'):
            errs.append('%s og:url 不在规范域: %s' % (u, og.group(1)))
        txt = visible(h) + ' ' + ' '.join(re.findall(r'(?:alt|content)="([^"]*)"', h))
        for rx, what in ((LEAK, '穿帮文案'), (FALSE, '不实宣称')):
            for m in rx.finditer(txt):
                errs.append('%s %s「%s」: …%s…' % (u, what, m.group(0), txt[max(0, m.start() - 15):m.end() + 15]))
        for m in set(re.findall(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+', h)):
            if m.lower() != 'contact@' + root:
                errs.append('%s 邮箱 %s 不规范（应为 contact@%s）' % (u, m, root))
        objs = ld(h)
        if u == '/faq/':
            fq = [o for o in objs if o.get('@type') == 'FAQPage']
            if not fq:
                errs.append('/faq/ 没有 FAQPage 结构化数据')
            else:
                qs = fq[0].get('mainEntity') or []
                vis = visible(h)
                if not 5 <= len(qs) <= 7:
                    errs.append('/faq/ FAQPage %d 条（应 5–7 条）' % len(qs))
                for q in qs:
                    if q.get('name') not in vis or (q.get('acceptedAnswer') or {}).get('text') not in vis:
                        errs.append('/faq/ 结构化问答与页面可见内容不一致: %s' % q.get('name'))
        if u == det and '<video' in h:
            vo = [o for o in objs if o.get('@type') == 'VideoObject']
            if not vo:
                errs.append('%s 有视频但没有 VideoObject' % u)
            for o in vo:
                if not ISO.match(o.get('duration') or '') or o.get('duration') == 'PT':
                    errs.append('%s VideoObject.duration 缺失或不是 ISO 8601: %s' % (u, o.get('duration')))
    st, b, _ = req(host, '/sitemap.xml', ip)
    if st != 200:
        errs.append('sitemap.xml HTTP %s' % st)
    else:
        locs = re.findall(r'<loc>(.*?)</loc>', b.decode('utf-8', 'replace'))
        off = [l for l in locs if not l.startswith(base + '/')]
        if off:
            errs.append('sitemap.xml 有 %d 个地址不在规范域，例如 %s' % (len(off), off[0]))
        tags = [l for l in locs if '/tag/' in l]
        if len(tags) < 3:
            errs.append('sitemap 里专题页只有 %d 个（至少 3 个）' % len(tags))
    st, b, _ = req(host, '/robots.txt', ip)
    if st != 200 or ('Sitemap: %s/sitemap.xml' % base) not in b.decode('utf-8', 'replace'):
        errs.append('robots.txt 缺少 Sitemap: %s/sitemap.xml' % base)

def redirect_checks(host, root, ip, errs):
    want = 'https://%s/' % host
    urls = ['http://%s/' % root, 'http://%s/' % host, 'https://%s/' % root] if host == 'www.' + root else ['http://%s/' % host]
    chain = {}
    for u in urls:
        st, loc = hop(u + 'p301?x=1', ip)
        chain[u] = '%s %s' % (st, loc)
        if st != 301 or loc != want + 'p301?x=1':
            errs.append('%s 得到 %s %s，应一跳 301 到 %s（并保留路径）' % (u, st, loc, want))
    return chain

def res_size(host, path, ip):
    st, _, cl = req(host, path, ip, 'HEAD')
    if st == 200 and cl:
        return st, cl
    st, body, cl = req(host, path, ip, 'GET')
    return st, (cl or len(body))

def local_links(html, host):
    out = []
    for u in re.findall(r'href="([^"]+)"', html):
        u = unescape(u).split('#')[0]
        if u.startswith('http'):
            if not re.match(r'https?://%s/' % re.escape(host), u):
                continue
            u = '/' + u.split('/', 3)[3]
        if u.startswith('/') and not u.startswith('//'):
            out.append(u)
    return out

def braces_ok(js):
    js = re.sub(r"'(?:\\.|[^'\\\n])*'|\"(?:\\.|[^\"\\\n])*\"|`(?:\\.|[^`\\])*`", '""', js)
    js = re.sub(r'//[^\n]*|/\*.*?\*/', '', js, flags=re.S)
    return all(js.count(a) == js.count(b) for a, b in ('()', '[]', '{}'))

def load_test(host, ip, paths, n):
    from collections import Counter
    jobs = [paths[i % len(paths)] for i in range(n)]
    t0 = time.time()
    with ThreadPoolExecutor(min(n, 50)) as ex:
        codes = list(ex.map(lambda p: req(host, p, ip)[0], jobs))
    c = Counter(codes)
    return {'requests': n, 'seconds': round(time.time() - t0, 2), 'codes': dict((str(k), v) for k, v in c.items()),
            'bad': sum(v for k, v in c.items() if k == 0 or k >= 500)}

def check(s):
    host, want, ip = s['host'], s['title'], s.get('ip')
    nlinks, nload = s.get('links', 0), s.get('load', 0)
    root = s.get('root') or host
    out = {'host': host, 'errors': [], 'resources': 0, 'links': 0}
    if s.get('insecure'):
        out['errors'].append('证书未校验（--insecure，仅限本地测试）')
    else:
        info, why = cert_info(host, ip)
        out['cert'] = info
        if why:
            out['errors'].append(why)
        elif info['days_left'] < s.get('cert_days', 14):
            out['errors'].append('证书 %d 天后过期' % info['days_left'])
        elif host not in info['san'] or (host == 'www.' + root and root not in info['san']):
            out['errors'].append('证书 SAN %s 未覆盖 %s' % (info['san'], host))
    if s.get('redirects', True):
        out['redirects'] = redirect_checks(host, root, ip, out['errors'])
    st, body, _ = req(host, '/', ip)
    if st != 200:
        out['errors'].append('首页 HTTP %s %s' % (st, body[:200].decode('utf-8', 'replace') if not st else '')); return out
    html = body.decode('utf-8', 'replace')
    # server-wide s2s ad injection hits mobile UAs only: the mobile home page must be byte-identical (免广告名单生效)
    stm, bm, _ = req(host, '/', ip, headers={'User-Agent': UA_MOBILE})
    if stm == 200 and bm != body:
        out['errors'].append('手机 UA 首页与电脑 UA 不一致（被注入广告/跳转，站点不在服务器 s2s 免广告名单，用 noad_hosts.py --apply 补上）')
    if s.get('content', True):
        content_checks(host, root, ip, html, out['errors'])
    m = re.search(r'<title>(.*?)</title>', html, re.S)
    got = unescape(m.group(1)).strip() if m else ''
    if got != want:
        out['errors'].append('标题不一致: 线上「%s」 期望「%s」' % (got, want))
    refs = set()
    for u in re.findall(r'(?:src|poster)="([^"]+)"', html):
        u = u.split('#')[0].split('?')[0]
        if re.search(r'\.(mp4|jpe?g|png|webp|gif|svg|avif)$', u, re.I):
            refs.add(u)
    for u in sorted(refs):
        if u.startswith('http'):
            if not re.match(r'https?://%s/' % re.escape(host), u):
                out['errors'].append('引用外站资源(盗链) %s' % u); continue
            u = '/' + u.split('/', 3)[3]
        st2, size = res_size(host, u, ip)
        if st2 != 200 or not size:
            out['errors'].append('资源 %s HTTP %s 大小 %s' % (u, st2, size))
    out['resources'] = len(refs)
    for u in sorted(r for r in refs if r.lower().endswith('.mp4')):
        if u.startswith('http'):
            u = '/' + u.split('/', 3)[3]
        st3, _, h = req(host, u, ip, 'GET', limit=2048, headers={'Range': 'bytes=0-1023'})
        if st3 != 206 or not re.match(r'bytes 0-\d+/\d+$', h.get('content-range', '')):
            out['errors'].append('视频 %s 不支持 Range（HTTP %s）' % (u, st3))
    for u in re.findall(r'<(?:script|link)[^>]+(?:src|href)="(/[^"]+\.(?:js|css))"', html):
        if req(host, u, ip)[0] != 200:
            out['errors'].append('静态资源 %s 不是 200' % u)
    for attrs, js in re.findall(r'<script(?![^>]*\bsrc=)([^>]*)>(.*?)</script>', html, re.S):
        if 'ld+json' in attrs:
            try:
                json.loads(js)
            except ValueError as e:
                out['errors'].append('JSON-LD 不是合法 JSON: %s' % e)
            continue
        if js.strip() and not braces_ok(js):
            out['errors'].append('内联脚本括号不配对（会报 JS 语法错）: %s…' % js.strip()[:60])
    if nlinks:
        seen, queue, pages = set(), local_links(html, host), 0
        while queue and len(seen) < nlinks:
            u = queue.pop(0)
            if u in seen:
                continue
            seen.add(u)
            st4, b4, _ = req(host, u, ip)
            if st4 != 200:
                out['errors'].append('死链 %s HTTP %s' % (u, st4)); continue
            if pages < 5 and u.endswith(('/', '.html')):
                pages += 1
                queue.extend(local_links(b4.decode('utf-8', 'replace'), host))
        out['links'] = len(seen)
    if nload:
        inner = next((u for u in local_links(html, host) if u != '/' and u.endswith(('/', '.html'))), '/')
        img = next((('/' + u.split('/', 3)[3]) if u.startswith('http') else u for u in sorted(refs) if not u.lower().endswith('.mp4')), '/')
        lt = load_test(host, ip, ['/', inner, img], nload)
        out['load'] = lt
        if lt['bad']:
            out['errors'].append('压测 %d 请求中 %d 个 5xx/超时: %s' % (lt['requests'], lt['bad'], lt['codes']))
    return out

def run(sites, wait):
    if sites:
        set_tls(sites[0].get('cafile'), sites[0].get('insecure'))
    if wait and sites:
        t0 = time.time()
        while time.time() - t0 < wait and req(sites[0]['host'], '/', sites[0].get('ip'))[0] != 200:
            time.sleep(10)
    with ThreadPoolExecutor(8) as ex:
        return list(ex.map(check, sites))
'''

CHECK = 'LEAK_P = %r\nFALSE_P = %r\n' % (LEAK_RE.pattern, FALSE_CLAIMS_RE.pattern) + CHECK

REMOTE = r'''
set -u
T=$(nginx -t 2>&1); echo "##NGINXT"; echo "$T" | tail -2
if echo "$T" | grep -q 'test is successful'; then
  if [ "%(reload)s" = "1" ]; then
    PID=$(ps -eo pid,args | awk '/nginx: master process/ && !/awk/ {print $1; exit}')
    if [ -n "$PID" ]; then kill -HUP "$PID" && echo "##RELOADED $PID"; else echo "##NOMASTER"; fi
  fi
else
  echo "##NGINXFAIL"; exit 3
fi
echo "##RESULT"
python3 - <<'PYEOF'
%(code)s
sites = json.loads(%(sites)r)
print(json.dumps(run(sites, %(wait)d), ensure_ascii=False))
PYEOF
'''


def load_sites(opt):
    sites = []
    if opt.batch:
        cfg_paths = load_config().get('paths') or {}
        bdir = norm_path(cfg_paths.get('batch_root') or '建站批量') / ('batch_' + opt.batch)
        for x in json.loads(read_text(bdir / 'plan.json')):
            b = bdir / 'sites' / x['key'] / 'build' / 'index.html'
            sites.append({'host': x['domain'], 'build': str(b), 'ip': None, 'key': x['key']})
    else:
        for line in read_text(norm_path(opt.sites)).splitlines():
            f = [x.strip() for x in line.split('|')]
            if not f[0] or f[0].startswith('#'):
                continue
            sites.append({'host': f[0], 'title': f[1] if len(f) > 1 and f[1] else None,
                          'ip': f[2] if len(f) > 2 and f[2] else None, 'build': f[3] if len(f) > 3 and f[3] else None})
    if opt.only:
        want = set(opt.only.split(','))
        sites = [s for s in sites if s.get('key') in want or s['host'] in want]
    for s in sites:
        if not s.get('title'):
            if not s.get('build') or not norm_path(s['build']).exists():
                sys.exit('%s 没有期望标题，也找不到本地 build/index.html' % s['host'])
            m = re.search(r'<title>(.*?)</title>', read_text(norm_path(s['build'])), re.S)
            s['title'] = unescape(m.group(1)).strip()
    return [{'host': s['host'], 'title': s['title'], 'ip': s.get('ip'), 'links': opt.links, 'load': opt.load,
             'root': root_domain(s['host']), 'cert_days': opt.cert_days, 'insecure': opt.insecure, 'cafile': opt.cafile,
             'content': 'content' not in opt.skip, 'redirects': 'redirect' not in opt.skip} for s in sites]


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--batch')
    g.add_argument('--sites')
    ap.add_argument('--only')
    ap.add_argument('--from', dest='where', choices=['server', 'local'], default='server')
    ap.add_argument('--reload', action='store_true', help='nginx -t 通过后平滑重载（只在操作员授权部署时用）')
    ap.add_argument('--wait', type=int, default=0, help='重载后最多等待秒数')
    ap.add_argument('--links', type=int, default=30, help='每站死链抽查数量（0 关闭）')
    ap.add_argument('--load', type=int, default=0, help='每站并发压测请求数，例如 200（0 关闭）')
    ap.add_argument('--cert-days', type=int, default=14, help='证书剩余有效期下限（天）')
    ap.add_argument('--cafile', help='额外信任的 CA（仅测试环境）')
    ap.add_argument('--insecure', action='store_true', help='跳过证书校验（仅本地测试；证书项记为不通过）')
    ap.add_argument('--skip', default='', help='逗号分隔，可选 redirect,content：跳过 301 链 / 内容 SEO 检查（老站体检、单元测试用）')
    ap.add_argument('--out', default=None)
    opt = ap.parse_args()
    sites = load_sites(opt)
    if opt.where == 'server':
        for s in sites:
            s['ip'] = '127.0.0.1'
        script = REMOTE % {'reload': '1' if opt.reload else '0', 'code': CHECK, 'sites': json.dumps(sites, ensure_ascii=False),
                           'wait': opt.wait or (300 if opt.reload else 0)}
        rc, out, err = run_remote(load_config(), script, timeout=900)
        head = out.split('##RESULT')[0]
        print(head.replace('##NGINXT', 'nginx -t:').strip())
        if '##NGINXFAIL' in out:
            sys.exit('nginx -t 未通过，没有重载，也没有做站点检查')
        if '##RESULT' not in out:
            sys.exit('服务器端检查没有返回结果: %s' % err.strip()[:300])
        results = json.loads(out.split('##RESULT', 1)[1].strip().splitlines()[-1])
    else:
        if opt.reload:
            sys.exit('--reload 只能在 --from server 时使用')
        ns = {}
        exec(CHECK, ns)
        results = ns['run'](sites, opt.wait)
    bad = [r for r in results if r['errors']]
    outp = norm_path(opt.out) if opt.out else repo_root() / 'verify_live.json'
    dump_json(outp, results)
    print('验收 %d 站 | 通过 %d | 不通过 %d | 资源 %d 个 | 链接 %d 个 | 结果 %s'
          % (len(results), len(results) - len(bad), len(bad), sum(r['resources'] for r in results),
             sum(r.get('links', 0) for r in results), outp))
    for r in results:
        if r.get('cert'):
            print('  证书 %s: %s，剩余 %s 天' % (r['host'], r['cert'].get('issuer'), r['cert'].get('days_left')))
        if r.get('load'):
            print('  压测 %s: %s' % (r['host'], r['load']))
    for r in bad:
        print(' ✗ %s' % r['host'])
        for e in r['errors'][:8]:
            print('    - %s' % e)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
