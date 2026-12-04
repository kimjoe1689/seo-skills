# -*- coding: utf-8 -*-
"""在66服务器上运行(python3): 对站点清单做 解析/证书/线上逐页抓取/IndexNow/目录卫生/蜘蛛池/nginx 检查。
用法: python3 scan_remote.py < manifest.json     输出一行 JSON 到 stdout
manifest: {"ip_prefix":[...], "sites":[{k,domain,root,prefix,type,line,root_dir,local_files,local_pages,indexnow_key}]}"""
import collections, concurrent.futures as cf, datetime, json, os, re, socket, ssl, subprocess, sys, time, urllib.error, urllib.request
from urllib.parse import unquote

M = json.load(sys.stdin)
IPP = tuple(M['ip_prefix']); sites = M['sites']
issues = collections.defaultdict(list)
def bad(cat, key, msg): issues[cat].append('%s: %s' % (key, msg))


class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kw): return None


def get(url, follow=True, rng=None, n=400000):
    h = {'User-Agent': 'Mozilla/5.0 (scan)'}
    if rng: h['Range'] = rng
    op = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedir)
    for attempt in range(2):
        try:
            r = op.open(urllib.request.Request(url, headers=h), timeout=30); return r.status, r.read(n), r.headers
        except urllib.error.HTTPError as e: return e.code, b'', e.headers
        except Exception as e:
            if attempt: return 0, str(e).encode()[:100], {}
            time.sleep(1)


def dns_cert(x):
    host = x['domain']; out = []
    try: ips = sorted({i[4][0] for i in socket.getaddrinfo(host, 443, socket.AF_INET)})
    except Exception: return [('解析', '%s 无解析' % host)]
    if not all(i.startswith(IPP) for i in ips): out.append(('解析', '%s -> %s 不在66段' % (host, ips)))
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=15) as s, ctx.wrap_socket(s, server_hostname=host) as ss:
            exp = datetime.datetime.strptime(ss.getpeercert()['notAfter'], '%b %d %H:%M:%S %Y %Z')
            days = (exp - datetime.datetime.utcnow()).days
            if days < 30: out.append(('证书', '%s 剩余 %d 天' % (host, days)))
    except Exception as e: out.append(('证书', '%s 握手失败: %s' % (host, str(e)[:80])))
    if x['prefix'] == 'www':
        root = x['root']
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((root, 443), timeout=15) as s, ctx.wrap_socket(s, server_hostname=root): pass
        except Exception as e: out.append(('证书', '根域名 %s 握手失败: %s' % (root, str(e)[:80])))
    return out


TJ = None  # 实际用 TJRE 匹配
TJRE = r'hm\.baidu\.com/hm\.js\?[0-9a-f]{32}'


def live(x):
    host = x['domain']; base = 'https://' + host; k = x['k']; out = []; npages = 0
    c, body, _ = get(base + '/'); t = body.decode('utf-8', 'replace')
    ttl = re.search(r'<title>([^<]*)</title>', t)
    if c != 200: return k, [('线上首页', '%s 状态 %s' % (host, c))], 0
    if not (ttl and ttl.group(1).startswith(x['line'])): out.append(('线上首页', '标题不以原行开头'))
    if not re.search(TJRE, t): out.append(('百度统计', '首页缺统计代码'))
    if re.search(r'lorem|占位|演示', t, re.I): out.append(('线上首页', '含占位文本'))
    sc, sb, _ = get(base + '/sitemap.xml')
    if sc != 200: return k, out + [('sitemap', 'sitemap.xml 状态 %s' % sc)], 0
    locs = re.findall(r'<loc>([^<]+)</loc>', sb.decode('utf-8', 'replace'))
    ln = x['local_pages']
    if abs(len(locs) - (ln - 1)) > 1 and abs(len(locs) - ln) > 1: out.append(('sitemap', 'sitemap 条数 %d 与本地页面数 %d 不符' % (len(locs), ln)))
    for u in locs:
        uu = u if u.startswith('https://' + host) else 'https://' + host + u[u.find('/', 8):]
        c2, b2, _ = get(uu); npages += 1
        if c2 != 200: out.append(('线上页面', '%s -> %s' % (unquote(uu)[:90], c2))); continue
        tt = b2.decode('utf-8', 'replace')
        if not re.search(TJRE, tt): out.append(('百度统计', '%s 缺统计代码' % unquote(uu)[:80]))
        if '<h1' not in tt: out.append(('线上页面', '%s 缺 H1' % unquote(uu)[:80]))
    refs = re.findall(r'(?:src|href)="(/(?:style|app)\.[0-9a-f]+\.(?:css|js))"', t)
    for ref in refs[:2]:
        if get(base + ref, n=2000)[0] != 200: out.append(('线上资源', ref + ' 不可访问'))
    mp4 = []
    if x['type'] == 'video':
        det = next((u for u in locs if re.search(r'/video/[^/]+/$', u)), None)
        if det: mp4 = re.findall(r'(/[^"\'\s]+\.mp4)', get('https://' + host + det[det.find('/', 8):])[1].decode('utf-8', 'replace'))
        if not mp4: out.append(('线上视频', '详情页未发现 mp4'))
    for m in mp4[:1]:
        if get(base + m, rng='bytes=0-99', n=200)[0] not in (200, 206): out.append(('线上视频', m + ' Range 失败'))
    rc, rb, _ = get(base + '/robots.txt')
    if rc != 200 or 'Sitemap:' not in rb.decode('utf-8', 'replace'): out.append(('robots', 'robots.txt 异常 %s' % rc))
    if get(base + '/not-exist-scan-xyz', n=500)[0] != 404: out.append(('线上页面', '随机路径不是404'))
    if x['prefix'] == 'www':
        c3, _, hd = get('https://' + x['root'] + '/', follow=False, n=100)
        if not (c3 == 301 and (hd.get('Location') or '').startswith('https://' + host)): out.append(('根域301', '根域 https 状态 %s -> %s' % (c3, hd.get('Location'))))
        c4, _, hd4 = get('http://' + x['root'] + '/', follow=False, n=100)
        if not (c4 in (301, 302) and 'https://' in (hd4.get('Location') or '')): out.append(('根域301', '根域 http 状态 %s' % c4))
    c5, _, hd5 = get('http://' + host + '/', follow=False, n=100)
    if c5 not in (301, 302, 200): out.append(('http', 'http 访问状态 %s' % c5))
    if M.get('deep'):
        pages = [base + '/'] + [u if u.startswith('https://' + host) else 'https://' + host + u[u.find('/', 8):] for u in (locs[1:2] + locs[len(locs) // 2:len(locs) // 2 + 1] + locs[-1:])]
        for pg in pages:
            htm = get(pg)[1].decode('utf-8', 'replace')
            imgs = set(re.findall(r'(?:src|data-src|poster)="(/[^"]+\.(?:jpg|jpeg|png|webp|gif))"', htm))
            for im in sorted(imgs)[:40]:
                ci, bi, hi = get(base + im, n=100000)
                if ci != 200 or len(bi) < 1000: out.append(('图片', '%s 的 %s -> %s (%d字节)' % (unquote(pg)[-40:], im[-40:], ci, len(bi))))
            if not imgs: out.append(('图片', '%s 页面里没有图片' % unquote(pg)[-40:]))
            for mv in (set(re.findall(r'(/[^"\'\s]+\.mp4)', htm)) if x['type'] != 'comic' else []):
                cm, bm, hm = get(base + mv, rng='bytes=0-1023', n=2000)
                if cm not in (200, 206) or len(bm) < 100: out.append(('视频', '%s -> %s' % (mv[-40:], cm)))
    key = x.get('indexnow_key')
    if not key: out.append(('IndexNow', '无密钥'))
    else:
        ck, kb, _ = get('https://%s/%s.txt' % (host, key), n=200)
        if ck != 200 or kb.decode('utf-8', 'ignore').strip() != key: out.append(('IndexNow', '密钥文件不可访问(%s)' % ck))
    return k, out, npages


for x, res in zip(sites, cf.ThreadPoolExecutor(16).map(dns_cert, sites)):
    for cat, msg in res: bad(cat, x['k'], msg)

total_pages = 0; done = 0; t0 = time.time()
with cf.ThreadPoolExecutor(24) as ex:
    for k, out, n in ex.map(live, sites):
        total_pages += n; done += 1
        for cat, msg in out: bad(cat, k, msg)
        if done % 50 == 0: sys.stderr.write('   %d/%d 站, %d 页, %.0fs\n' % (done, len(sites), total_pages, time.time() - t0)); sys.stderr.flush()

for x in sites:
    k = x['k']; P = '/www/wwwroot/' + x['root_dir']
    if not os.path.isdir(P): bad('服务器目录', k, '目录不存在'); continue
    files = [os.path.join(r, f) for r, d, fs in os.walk(P) if '.well-known' not in r for f in fs]
    ph = [f for f in files if f.endswith(('.php', '.sql', '.bak', '.zip'))]
    if not os.path.isfile(P + '/index.html'): bad('服务器目录', k, '缺 index.html')
    if ph: bad('服务器目录', k, '残留 %d 个 php/sql/bak/zip 文件' % len(ph))
    if abs(len(files) - x['local_files']) > 2: bad('服务器目录', k, '服务器文件数 %d 与本地 %d 不一致' % (len(files), x['local_files']))

urls = ''.join('https://%s/\n' % x['domain'] for x in sites)
rp = subprocess.run(['python3', '/tmp/spider_pool_add.py'], input=urls.encode(), capture_output=True)
txt = rp.stdout.decode('utf-8', 'replace')
m = re.search(r'待追加 (\d+) / 提供 (\d+)', txt)
pool_info = txt.strip().splitlines()[0] if txt.strip() else '无输出'
if not m: bad('蜘蛛池', '全局', '读取失败: ' + txt[:100])
elif int(m.group(1)) > 0: bad('蜘蛛池', '全局', '%s 个站不在蜘蛛池目标清单里' % m.group(1))

rn = subprocess.run('nginx -t 2>&1 | tail -2', shell=True, capture_output=True)
nginx_ok = b'successful' in rn.stdout
if not nginx_ok: bad('nginx', '全局', rn.stdout.decode()[-200:])
print(json.dumps(dict(issues=issues, pages=total_pages, pool=pool_info, nginx_ok=nginx_ok), ensure_ascii=False))
