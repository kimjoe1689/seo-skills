# 全站体检(在网站服务器上跑): python3 audit900.py jm_all.json > /root/audit900.json
import json, sys, re, ssl, socket, http.client, os, glob, time, datetime
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse
J = json.load(open(sys.argv[1], encoding='utf-8'))
SPIDER = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
MOB = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE

def req(host, path='/', ua=SPIDER, origin=True, https=True, method='GET', timeout=20):
    """origin=True: 直连本机nginx(绕过CF); False: 走公网DNS(经CF)"""
    for _ in range(2):
        try:
            if https:
                c = http.client.HTTPSConnection('127.0.0.1' if origin else host, 443, timeout=timeout, context=CTX)
                if origin:
                    c.sock = CTX.wrap_socket(socket.create_connection(('127.0.0.1', 443), timeout), server_hostname=host)
            else:
                c = http.client.HTTPConnection('127.0.0.1' if origin else host, 80, timeout=timeout)
            c.request(method, path, headers={'Host': host, 'User-Agent': ua, 'Accept-Encoding': 'identity'})
            r = c.getresponse(); b = r.read() if method == 'GET' else b''
            h = {k.lower(): v for k, v in r.getheaders()}; c.close()
            return r.status, h, b.decode('utf8', 'ignore')
        except Exception as e:
            err = repr(e)[:80]; time.sleep(1)
    return 0, {}, err

def cert_days(host):
    try:
        s = CTX.wrap_socket(socket.create_connection(('127.0.0.1', 443), 10), server_hostname=host)
        der = s.getpeercert(True); s.close()
        import subprocess
        out = subprocess.run(['openssl', 'x509', '-inform', 'DER', '-noout', '-enddate', '-subject', '-ext', 'subjectAltName'], input=der, capture_output=True).stdout.decode()
        end = re.search(r'notAfter=(.*)', out).group(1).strip()
        d = datetime.datetime.strptime(end, '%b %d %H:%M:%S %Y %Z')
        return (d - datetime.datetime.utcnow()).days, ('www.' + host.replace('www.', '')) in out or '*.' in out
    except Exception as e:
        return None, False

def check(x):
    dom = x['domain'].replace('www.', ''); www = 'www.' + dom
    o = dict(n=x['n'], domain=dom, brand=x.get('brand', ''), type=x.get('type', ''), fails=[], warns=[])
    # 1 首页(源站, 蜘蛛UA)
    st, h, home = req(www)
    o['home'] = st
    if st != 200:
        o['fails'].append('首页源站%s' % st); return o
    t = re.search(r'<title>(.*?)</title>', home, re.S); title = t.group(1).strip() if t else ''
    o['title'] = title[:60]
    if not title: o['fails'].append('无title')
    elif o['brand'] and o['brand'][:2] not in title: o['warns'].append('title不含品牌词')
    if not re.search(r'<meta name="description" content="[^"]{10,}', home): o['warns'].append('description缺失/过短')
    if not re.search(r'<meta name="keywords" content="[^"]{2,}', home): o['warns'].append('keywords缺失')
    hm = re.findall(r'hm\.js\?([0-9a-f]{32})', home); o['hm'] = sorted(set(hm))
    if not hm: o['fails'].append('无百度统计')
    elif len(set(hm)) > 1: o['warns'].append('多个百度统计ID')
    if '2026-11-30' not in home: o['warns'].append('首页无11-30更新日期')
    if len(home) < 5000: o['warns'].append('首页过小%d' % len(home))
    # 2 内链/图片抽查(源站)
    links = [l for l in re.findall(r'href="(/[^"#?]*)"', home) if not l.startswith('//')]
    det = [l for l in dict.fromkeys(links) if re.match(r'^/(video|drama|comic)/[^/]+/$', l)]
    chan = [l for l in dict.fromkeys(links) if l.startswith('/channel/')]
    sample = det[:3] + det[-2:] + chan[:2]
    bad = []
    for l in dict.fromkeys(sample):
        s2, _, b2 = req(www, l)
        if s2 != 200: bad.append('%s=%s' % (l, s2))
        elif '<title>' not in b2: bad.append(l + '=无title')
    imgs = list(dict.fromkeys(re.findall(r'<img[^>]+src="(/[^"]+)"', home)))[:6]
    for im in imgs:
        s2, h2, _ = req(www, im, method='HEAD')
        if s2 != 200: bad.append('%s=%s' % (im, s2))
    if bad: o['fails'].append('死链/坏图:' + ','.join(bad[:4]))
    o['n_detail'] = len(det); o['n_chan'] = len(chan)
    if not det: o['fails'].append('首页无详情页链接')
    # 3 sitemap/robots/IndexNow key
    s, _, sm = req(www, '/sitemap.xml')
    locs = re.findall(r'<loc>([^<]+)</loc>', sm) if s == 200 else []
    o['sitemap_urls'] = len(locs)
    if s != 200 or not locs: o['fails'].append('sitemap.xml异常%s' % s)
    else:
        if any(urlparse(u).netloc not in (www, dom) for u in locs): o['fails'].append('sitemap含他站域名')
        if '2026-11-30' not in sm: o['warns'].append('sitemap无11-30')
    s, _, rb = req(www, '/robots.txt')
    if s != 200: o['warns'].append('robots %s' % s)
    elif any(re.search(r'(?im)^user-agent:\s*(\*|baiduspider|googlebot|bingbot)\s*$', g) and re.search(r'(?im)^disallow:\s*/\s*$', g) for g in re.split(r'\n\s*\n', rb)): o['fails'].append('robots禁止全站')
    elif 'sitemap' not in rb.lower(): o['warns'].append('robots未写sitemap')
    keys = [os.path.basename(p)[:-4] for p in glob.glob('/www/wwwroot/%s/*.txt' % dom) if re.match(r'^[0-9a-f]{32}$', os.path.basename(p)[:-4])]
    if not keys: o['warns'].append('无IndexNow key文件')
    else:
        s, _, kb = req(www, '/%s.txt' % keys[0])
        if s != 200 or keys[0] not in kb: o['warns'].append('key文件不可访问')
    # 4 跳转: 根域->www, http->https
    s, h, _ = req(dom, '/', https=False)
    if s not in (301, 302) or 'https://www.' + dom not in h.get('location', ''): o['warns'].append('http根域跳转%s->%s' % (s, h.get('location', '')[:40]))
    s, h, _ = req(dom, '/')
    if s not in (301, 302) or 'www.' + dom not in h.get('location', ''): o['warns'].append('https根域跳转%s' % s)
    s, h, _ = req(www, '/', https=False)
    if s not in (301, 302) or not h.get('location', '').startswith('https://'): o['warns'].append('http->https %s' % s)
    # 5 证书(源站)
    d, ok = cert_days(www); o['cert_days'] = d
    if d is None: o['fails'].append('源站证书读取失败')
    elif d < 0: o['fails'].append('源站证书已过期')
    elif d < 15: o['warns'].append('源站证书%d天后过期' % d)
    # 6 公网(经CF): 手机UA 200; 404 页
    s, h, mb = req(www, '/', ua=MOB, origin=False)
    o['edge'] = s; o['cf'] = 'cloudflare' in h.get('server', '').lower()
    if s != 200: o['fails'].append('公网手机访问%s' % s)
    else:
        if not o['cf']: o['warns'].append('未经CF')
    s, _, _ = req(www, '/no-such-page-%d/' % x['n'])
    if s == 200: o['warns'].append('不存在页面返回200')
    return o

with ThreadPoolExecutor(24) as ex:
    out = list(ex.map(check, J))
json.dump(out, open('/root/audit900.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
from collections import Counter
print('sites', len(out), 'fail', sum(1 for o in out if o['fails']), 'warn', sum(1 for o in out if o['warns']))
print(Counter(re.sub(r'[:=].*|\d+', '', f) for o in out for f in o['fails']).most_common())
print(Counter(re.sub(r'\d+|->.*', '', f) for o in out for f in o['warns']).most_common())
