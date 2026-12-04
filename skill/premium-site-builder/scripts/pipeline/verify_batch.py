# -*- coding: utf-8 -*-
"""公网验收: 首页/sitemap/频道/详情/分集或章节/随机404/根域301/证书。用法: python verify_batch.py --batch 01 [--only key1,key2]"""
import argparse, json, os, re, ssl, sys, urllib.request, urllib.error, urllib.parse
import concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

ap = argparse.ArgumentParser()
ap.add_argument('--batch', required=True)
ap.add_argument('--only')
a = ap.parse_args()
plan = json.load(open(os.path.join(BATCH_ROOT, 'batch_' + a.batch, 'plan.json'), encoding='utf-8'))
if a.only: plan = [x for x in plan if x['key'] in a.only.split(',')]


class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kw): return None


def get(url, follow=True, rng=None):
    h = {'User-Agent': 'Mozilla/5.0 (verify)'}
    if rng: h['Range'] = rng
    op = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedir)
    try:
        r = op.open(urllib.request.Request(url, headers=h), timeout=25)
        return r.status, r.read(400000), r.headers
    except urllib.error.HTTPError as e:
        return e.code, b'', e.headers
    except Exception as e:
        return 0, str(e).encode()[:200], {}


def check(x):
    host = x['domain']; base = 'https://' + host; res = []
    c, body, _ = get(base + '/')
    t = body.decode('utf-8', 'replace')
    ttl = re.search(r'<title>([^<]*)</title>', t)
    res.append(('首页', c == 200 and bool(ttl) and ttl.group(1).startswith(x['line'])))
    if c != 200: return x['key'], False, ['首页 %s %s' % (c, body[:80])]
    links = re.findall(r'href="(/[^"#]*)"', t)
    ch = next((l for l in links if l.startswith('/channel/')), None)
    det = next((l for l in links if re.fullmatch(r'/(video|comic|drama)/[^/]+/', l)), None)
    tag = next((l for l in links if l.startswith('/tag/')), None)
    for nm, p in (('频道', ch), ('详情', det), ('标签', tag), ('sitemap.xml', '/sitemap.xml'), ('sitemap.html', '/sitemap.html'), ('robots', '/robots.txt')):
        if not p: res.append((nm, False)); continue
        cc, _, _ = get(base + urllib.parse.quote(urllib.parse.unquote(p), safe='/%'))
        res.append((nm, cc == 200))
    if det and x['type'] in ('drama', 'comic'):
        cc, b2, _ = get(base + det)
        sub = re.findall(r'href="(/%s/[^"]*/(?:episode|chapter)/[^"]*)"' % x['type'], b2.decode('utf-8', 'replace'))
        res.append(('分集/章节页', bool(sub) and get(base + sub[0])[0] == 200))
        m = re.findall(r'(?:src|data-src|href)="(/media/[^"]+\.mp4|/[^"]*\.mp4)"', t + b2.decode('utf-8', 'replace'))
        if m: res.append(('mp4 Range', get(base + m[0], rng='bytes=0-99')[0] in (200, 206)))
    if x['type'] == 'video':
        m = re.findall(r'(/[^"\']*\.mp4)', t)
        if m: res.append(('mp4 Range', get(base + m[0], rng='bytes=0-99')[0] in (200, 206)))
    res.append(('随机404', get(base + '/not-exist-xyz')[0] == 404))
    if x['prefix'] == 'www':
        cc, _, hd = get('https://' + x['root'] + '/', follow=False)
        res.append(('根域301', cc == 301 and (hd.get('Location') or '').startswith('https://' + host)))
    bad = [n for n, ok in res if not ok]
    return x['key'], not bad, bad


with cf.ThreadPoolExecutor(6) as ex: out = list(ex.map(check, plan))
good = [k for k, ok, _ in out if ok]
print('通过 %d / %d' % (len(good), len(out)))
for k, ok, bad in out:
    if not ok: print('  失败', k, bad)
