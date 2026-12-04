# -*- coding: utf-8 -*-
"""线上自检(HTTP阶段): 对已部署的站检查 ①主抓关键词/品牌属性 ②是否融入原生模板(新页面骨架=同频道样板页骨架) ③首页最近更新板块/卡片 ④sitemap ⑤素材200。
用法: python selfcheck_upd.py <results_json> [workers]   输出 upd_selfcheck.json"""

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
from seo_config import WORKDIR, SERVER_IP, SSH_PORT, SSH_KEY, SSH, WEST_USER, WEST_API_KEY

import sys, os, re, json, urllib.request, concurrent.futures as cf, urllib.parse
from html.parser import HTMLParser
DAY = '2026-11-30'
res = json.load(open(sys.argv[1], encoding='utf-8')); workers = int(sys.argv[2]) if len(sys.argv) > 2 else 8
res = [r for r in res if r.get('status') in ('OK', 'RULEWARN')]
UA = {'User-Agent': 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'}
def get(u, binary=False):
    for _ in range(2):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
            return b if binary else b.decode('utf8', 'ignore')
        except Exception: pass
    return None
def head(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA, method='HEAD'), timeout=30); return r.getcode()
    except Exception as e: return getattr(e, 'code', 0)
class Sk(HTMLParser):
    def __init__(s): super().__init__(); s.seq = []; s.skip = 0
    def handle_starttag(s, t, a):
        if t in ('script', 'style'): s.skip += 1; return
        if s.skip: return
        cl = dict(a).get('class') or ''
        s.seq.append(('<' + t, ' '.join(sorted(cl.split()))))
    def handle_endtag(s, t):
        if t in ('script', 'style'): s.skip = max(0, s.skip - 1); return
        if s.skip: return
        s.seq.append(('>' + t, ''))
def skel(h):
    p = Sk(); p.feed(h); return p.seq
def body_main(h):
    m = re.search(r'<body[^>]*>(.*)</body>', h, re.S); return m.group(1) if m else h
def check(r):
    root, nid = r['root'], r.get('new'); out = dict(no=r['no'], root=root, new=nid, fails=[], notes=[])
    sd = r.get('dir'); 
    try:
        meta = json.load(open(r['dir_json'], encoding='utf-8')) if r.get('dir_json') else None
    except Exception: meta = None
    base = 'https://www.%s' % root
    pf = nid[0]; urlp = {'v': 'video', 'd': 'drama', 'c': 'comic'}[pf]
    spec = r['spec']; donor = r.get('donor')
    det = get('%s/%s/%s/' % (base, urlp, nid)); home = get(base + '/'); sm = get(base + '/sitemap.xml'); smh = get(base + '/sitemap.html')
    chan = get('%s/channel/%s/' % (base, spec['channel']))
    if not det: out['fails'].append('详情页打不开'); return out
    _core = spec['title'][len(r['line']):] if spec['title'].startswith(r['line']) else spec['title']
    if not (spec['title'] in det or (r['line'] + '-' + _core) in det): out['fails'].append('详情页缺新标题')
    for p in [q.strip() for q in re.split(chr(10)+chr(10)+'|'+chr(10), spec['body']) if q.strip()]:
        if p.replace('&', '&amp;') not in det and p not in det: out['fails'].append('详情页缺正文段落'); break
    if not spec['title'].startswith(r['line']): out['fails'].append('标题未以品牌词开头')
    # 主抓关键词/品牌属性
    out['brand_cnt'] = spec['body'].count(r['line']); out['kw_hit'] = r.get('kw_hit', [])
    if not (2 <= out['brand_cnt'] <= 4): out['fails'].append('品牌词次数%d' % out['brand_cnt'])
    if len(out['kw_hit']) < 2: out['fails'].append('站点关键词命中不足')
    # 原生模板: 新详情页骨架 == 同频道样板页骨架
    if donor:
        dd = get('%s/%s/%s/' % (base, urlp, donor))
        if not dd: out['fails'].append('样板页打不开')
        else:
            _f = lambda q: [x for x in q if x[0][1:] not in ('li', 'a')]
            a, b = _f(skel(body_main(det))), _f(skel(body_main(dd)))
            if a != b: out['fails'].append('详情页骨架与样板不一致(%d vs %d)' % (len(a), len(b)))
    # 首页最近更新
    if not home or not re.search(r'最近更新</h2>', home): out['fails'].append('首页无最近更新板块')
    elif spec['title'] not in home: out['fails'].append('首页无新卡片')
    elif not re.search(r'\d{4}-\d{2}-\d{2}(</[a-z]+>)? · 最近更新', home): out['fails'].append('首页卡片无最近更新标记')
    if not chan or spec['title'] not in chan: out['fails'].append('频道页无新条目')
    # sitemap
    loc = '%s/%s/%s/' % (base, urlp, nid)
    if not sm or not re.search(re.escape(loc) + r'</loc><lastmod>' + DAY, sm): out['fails'].append('sitemap.xml缺新页或lastmod')
    if not smh or spec['title'] not in smh: out['notes'].append('sitemap.html无新标题')
    # 素材
    for u in ('%s/img/%s.jpg' % (base, nid),) + (('%s/media/%s.mp4' % (base, nid),) if pf == 'v' else ()):
        if head(u) != 200: out['fails'].append('素材404 ' + u.split('/')[-1])
    return out
# 补充 spec/donor
for r in res:
    sd = r['dir'] if 'dir' in r else None
import glob
W = WORKDIR + os.sep
assign = {}
for f in glob.glob(W + '静态站更新/r1130/assign_*.txt'):
    for l in open(f, encoding='utf-8'):
        p = [x.strip() for x in l.split('|')]
        if len(p) >= 5: assign[int(p[0])] = p[2]
for r in res:
    sd = assign[r['no']]; r['spec'] = json.load(open(sd + '/new_item.json', encoding='utf-8'))
    dn = None
    c = json.load(open(sd + '/content.json', encoding='utf-8'))
    for ch in c['channels']:
        if ch['slug'] == r['spec']['channel']:
            its = [i for i in ch['items'] if i['id'] != r.get('new')]
            dn = its[-1]['id'] if its else None
    r['donor'] = dn
with cf.ThreadPoolExecutor(workers) as ex: out = list(ex.map(check, res))
json.dump(out, open(os.path.dirname(os.path.abspath(sys.argv[1])) + '/upd_selfcheck.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
bad = [o for o in out if o['fails']]
print('检查', len(out), '有问题', len(bad))
for o in bad[:30]: print(o['no'], o['root'], o['fails'])
