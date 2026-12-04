# -*- coding: utf-8 -*-
"""视频类静态站通用更新：以线上(=本地build)页面为底，克隆同频道详情页/卡片新增一条内容，不重新渲染，保持原版式。
用法: python patch_site.py <site_dir> <new_item.json> <YYYY-MM-DD> [--apply]
  site_dir: 含 content.json / assets / build 的本地站点目录
  new_item.json: {"channel":slug,"title":..,"summary":..,"body":"段1\n\n段2..","tags":[..],"cover":"cand图文件名(在 assets/_cand/)"}
  不带 --apply 只在 build_patch 生成并检查，带 --apply 才写 content.json / 生成封面+视频
输出: <site_dir>/build_patch ; 返回码非0表示需要人工处理"""
import sys, os, re, json, shutil, urllib.parse

sys.path.insert(0, os.path.expanduser('~/.claude/skills/premium-site-builder/scripts/pipeline'))
site, njson, DAY = sys.argv[1:4]
APPLY = '--apply' in sys.argv
MARK = ' · 最近更新'
WARN = []
cj = os.path.join(site, 'content.json')
c = json.load(open(cj, encoding='utf-8'))
line, domain = c['line'], c['domain']
spec = json.load(open(njson, encoding='utf-8'))
bd = os.path.join(site, 'build')
out = os.path.join(site, 'build_patch')

# ---- 站点类型/路径前缀 ----
first_item = c['channels'][0]['items'][0]
PFX = re.match(r'[a-z]+', first_item['id']).group(0)
URLP = {'v': 'video', 'd': 'drama', 'c': 'comic'}[PFX]
SUBKEY = {'v': None, 'd': 'episodes', 'c': 'chapters'}[PFX]
items = {}
for ch in c['channels']:
    for it in ch['items']:
        items[it['id']] = dict(it, ch=ch['name'], slug=ch['slug'])
maxn = max(int(k[1:]) for k in items)
NEW = '%s%02d' % (PFX, maxn + 1)
chan = [x for x in c['channels'] if x['slug'] == spec['channel']][0]
same = [i for i in chan['items']]
DON = same[-1]['id']
don = items[DON]
vids = sorted(items, key=lambda k: int(k[1:]))
PREV = vids[-1]
new = {'id': NEW, 'subs': spec.get(SUBKEY) if SUBKEY else None, 'title': spec['title'], 'summary': spec['summary'], 'body': spec['body'], 'tags': spec['tags'], 'date': DAY,
       'cover': 'covers/%s.jpg' % NEW, 'media': 'videos/%s.mp4' % NEW, 'ch': chan['name'], 'slug': chan['slug']}
items[NEW] = new

shutil.rmtree(out, ignore_errors=True)
shutil.copytree(bd, out)


def rd(p):
    return open(os.path.join(out, p), encoding='utf-8').read()


def wr(p, s):
    os.makedirs(os.path.dirname(os.path.join(out, p)), exist_ok=True)
    open(os.path.join(out, p), 'w', encoding='utf-8').write(s)


def E(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def tagurl(t):
    return '/tag/' + urllib.parse.quote(t) + '/'


class M:
    def __init__(self, t, a, b):
        self.t, self.a, self.b = t, a, b

    def start(self):
        return self.a

    def end(self):
        return self.b

    def group(self, i=0):
        return self.t[self.a:self.b]


def fc(t):
    """带 data-t 的卡片(任意标签:li/article/section/div)，按标签配对取整块"""
    res = []
    pos = 0
    for m in re.finditer(r'<([a-z0-9]+)\b[^>]*\bdata-t="[^"]*"[^>]*>', t):
        if m.start() < pos:
            continue
        tag = m.group(1)
        depth = 0
        end = None
        for mm in re.finditer(r'<%s\b|</%s>' % (tag, tag), t[m.start():]):
            depth += 1 if mm.group(0)[1] != '/' else -1
            if depth == 0:
                end = m.start() + mm.end()
                break
        if end is None:
            continue
        res.append(M(t, m.start(), end))
        pos = end
    return res


def hold_cards(t, store):
    parts, last = [], 0
    for m in fc(t):
        parts.append(t[last:m.start()])
        store.append(m.group(0))
        parts.append('\x00%d\x00' % (len(store) - 1))
        last = m.end()
    parts.append(t[last:])
    return ''.join(parts)


ASIDE = re.compile(r'<aside\b.*?</aside>', re.S)
SUB = lambda m: m.group(1) + str(int(m.group(2)) + 1) + m.group(3)


def main_cards(t):
    """页面主体里的卡片(排除左侧榜单aside)，按出现顺序"""
    asp = [(m.start(), m.end()) for m in ASIDE.finditer(t)]
    res = []
    for m in fc(t):
        if any(a <= m.start() < b for a, b in asp):
            continue
        if ('/%s/' % URLP) in m.group(0):
            res.append(m)
    return res


def set_date(t, datepat):
    """把日期换成 DAY，并在日期所在元素之后加「最近更新」(日期可能被 em/time/span 包裹)"""
    closing = r'(</(?:em|time|span|b|i|strong|small)>)?'
    # 先处理位于块末尾的日期(加标记)
    t = re.sub(r'(' + datepat + r')' + closing + r'(?=</(?:p|div|span|li|small|h\d)>)', lambda m: DAY + (m.group(2) or '') + MARK, t)
    # 其余残留的日期仅替换(不加标记)
    t = re.sub(datepat, DAY, t)
    return t



def _balanced(t_):
    return all(len(re.findall(r'<%s\b' % k, t_)) == len(re.findall(r'</%s>' % k, t_)) for k in ('div', 'section', 'article', 'aside', 'span', 'a', 'li', 'ul', 'figure', 'p', 'bdi', 'nav'))


def card_for_new(card):
    oid = re.search(r'/%s/(%s\d+)/' % (URLP, PFX), card).group(1)
    o = items[oid]
    s = card.replace('/%s/%s/' % (URLP, oid), '/%s/%s/' % (URLP, NEW)).replace('/img/%s.jpg' % oid, '/img/%s.jpg' % NEW)
    s = s.replace(E(o['title']), E(new['title'])).replace(o['title'], new['title'])
    s = set_date(s, r'\d{4}-\d{2}-\d{2}')
    if o['ch'] != new['ch']:
        s = s.replace(o['ch'], new['ch'])
    return s


def paras_of(b):
    return [p for p in b.split('\n\n') if p.strip()]


# ---------- 1. 新详情页（克隆同频道最后一条） ----------
h = rd('%s/%s/index.html' % (URLP, DON))
prot = []


def hold(m):
    prot.append(m.group(0))
    return '\x00%d\x00' % (len(prot) - 1)


h = hold_cards(h, prot)
# 1a 段落块替换
dp = paras_of(don['body'])
np_ = paras_of(new['body'])
ps = [E(x) for x in dp]
_mb = max(h.find('<main'), 0)
pos = [h.find(x, _mb) for x in ps]
if any(p < 0 for p in pos):
    # 尝试未转义
    ps = dp
    _mb = max(h.find('<main'), 0)
pos = [h.find(x, _mb) for x in ps]
assert all(p >= 0 for p in pos), 'donor paragraphs not found in html: %s' % pos[:5]
a = h.rfind('<p', 0, pos[0])
b = h.index('</p>', pos[-1]) + 4
span = h[a:b]
openp = re.match(r'<p[^>]*>', span).group(0)
expect = ps[0].join([openp, ''])  # noqa
joined_ok = all(('</p>' + openp) in span for _ in [0]) if len(ps) > 1 else True
newspan = ''.join('%s%s</p>' % (openp, E(x)) for x in np_)
h = h[:a] + newspan + h[b:]
# 1b 概要/标题/日期等整串替换
def _rt_pref(x):
    # 样板标题以品牌词开头时, 页面里常被收敛成「品牌词-核心」; 先按该形式替换
    if don['title'].startswith(line) and len(don['title']) > len(line):
        dc = don['title'][len(line):]; nc = new['title'][len(line):] if new['title'].startswith(line) else new['title']
        x = x.replace(E(line + '-' + dc), E(line + '-' + nc)).replace(line + '-' + dc, line + '-' + nc)
    return x
if don['title'] == don['summary']:
    # 样板标题与摘要是同一句话: 先按「品牌词-标题」上下文换标题, 剩下的(description/摘要段)再换摘要
    _pre = line + '-'
    h = h.replace(E(_pre + don['title']), E(_pre + new['title'])).replace(_pre + don['title'], _pre + new['title'])
    h = h.replace(E(don['summary']), E(new['summary'])).replace(don['summary'], new['summary'])
else:
    h = h.replace(E(don['summary']), E(new['summary'])).replace(don['summary'], new['summary'])
    h = _rt_pref(h)
    h = h.replace(E(don['title']), E(new['title'])).replace(don['title'], new['title'])
h = h.replace('/%s/%s/' % (URLP, DON), '/%s/%s/' % (URLP, NEW)).replace('/img/%s.jpg' % DON, '/img/%s.jpg' % NEW).replace('/media/%s.mp4' % DON, '/media/%s.mp4' % NEW)
if SUBKEY and new['subs']:
    for ds, ns in zip(don.get(SUBKEY) or [], new['subs']):
        h = h.replace(E(ds['text']), E(ns['text'])).replace(ds['text'], ns['text'])
        if ds.get('label') and ns.get('label'):
            h = h.replace(E(ds['label']), E(ns['label']))
h = set_date(h, re.escape(don['date']))
# 1c 标签
tags_li = ''.join('<li><a href="%s">%s</a></li>' % ((('/channel/%s/' % new['slug']) if t == new['ch'] else tagurl(t)), E(t)) for t in new['tags'])
h, n = re.subn(r'(<nav[^>]*aria-label="标签"[^>]*><ul>).*?(</ul></nav>)', lambda m: m.group(1) + tags_li + m.group(2), h, 1, flags=re.S)
if not n:
    WARN.append('tags nav not found')
# 1d 上下篇
nvm = re.search(r'<nav class="([^"]+)" aria-label="上下篇">', h)
if nvm:
    h = re.sub(r'<nav class="[^"]+" aria-label="上下篇">.*?</nav>',
               lambda m: '<nav class="%s" aria-label="上下篇"><a href="/%s/%s/">‹ %s</a><a href="/sitemap.html">内容索引 ›</a></nav>' % (nvm.group(1), URLP, PREV, E(items[PREV]['title'])), h, 1, flags=re.S)
else:
    WARN.append('prev/next nav not found in detail')
h = re.sub(r'\x00(\d+)\x00', lambda m: prot[int(m.group(1))], h)
for k in (don['id'], ):
    pass
wr('%s/%s/index.html' % (URLP, NEW), h)


# ---------- 1.5 子页面(分集/章节)克隆 ----------
NSUB = 0
if SUBKEY:
    dsubs = don.get(SUBKEY) or []
    nsubs = new['subs'] or []
    assert len(dsubs) == len(nsubs) and nsubs, 'sub count mismatch %d vs %d' % (len(dsubs), len(nsubs))
    NSUB = len(nsubs)
    for n in range(1, NSUB + 1):
        if PFX == 'd':
            dpath = 'drama/%s/episode/chapter-%02d/index.html' % (DON, n)
            npath = 'drama/%s/episode/chapter-%02d/index.html' % (NEW, n)
        else:
            dpath = 'comic/%s/chapter/chapter-%d/index.html' % (DON, n)
            npath = 'comic/%s/chapter/chapter-%d/index.html' % (NEW, n)
        t = rd(dpath)
        pr = []
        t = hold_cards(t, pr)
        t = t.replace(E(dsubs[n - 1]['text']), E(nsubs[n - 1]['text'])).replace(dsubs[n - 1]['text'], nsubs[n - 1]['text'])
        for _j in range(len(dsubs)):
            if dsubs[_j].get('label') and nsubs[_j].get('label'):
                t = t.replace(E(dsubs[_j]['label']), E(nsubs[_j]['label']))
        t = _rt_pref(t)
        t = t.replace(E(don['title']), E(new['title'])).replace(don['title'], new['title'])
        t = t.replace('/%s/%s/' % (URLP, DON), '/%s/%s/' % (URLP, NEW)).replace('/img/%s.jpg' % DON, '/img/%s.jpg' % NEW)
        if PFX == 'd':
            t = t.replace('/media/%s_%d.mp4' % (DON, n), '/media/%s_%d.mp4' % (NEW, n))
        else:
            t = re.sub(r'/img/%s-(\d)-(\d)\.jpg' % DON, lambda m: '/img/%s-%s-%s.jpg' % (NEW, m.group(1), m.group(2)), t)
        t = re.sub(r'\x00(\d+)\x00', lambda m: pr[int(m.group(1))], t)
        wr(npath, t)

# ---------- 2. 上一条补「下一条」 ----------
p = rd('%s/%s/index.html' % (URLP, PREV))
nm = re.search(r'<nav class="[^"]+" aria-label="上下篇">(.*?)</nav>', p, re.S)
WRAP = None
if nm:
    links = re.findall(r'<a [^>]*>.*?</a>', nm.group(1), re.S)
    nxt = [x for x in links if x.rstrip().endswith('›</a>')]
    if nxt:
        WRAP = nxt[-1]
        p = p.replace(WRAP, '<a href="/%s/%s/">%s ›</a>' % (URLP, NEW, E(new['title'])), 1)
    else:
        WARN.append('prev page has no next link')
else:
    WARN.append('prev page nav not found')
wr('%s/%s/index.html' % (URLP, PREV), p)
# 新详情页的 next = 上一条原来的 next(索引页或循环链接)
if WRAP:
    nd = rd('%s/%s/index.html' % (URLP, NEW))
    nd = re.sub(r'(<nav class="[^"]+" aria-label="上下篇"><a [^>]*>[^<]*</a>)(<a [^>]*>[^<]*</a>)(</nav>)', lambda m: m.group(1) + WRAP + m.group(3), nd, 1)
    wr('%s/%s/index.html' % (URLP, NEW), nd)


# ---------- 3. 频道页 / 标签页 ----------
def append_card(path):
    t = rd(path)
    cs = main_cards(t)
    if not cs:
        return False
    last = cs[-1]
    t = t[:last.end()] + card_for_new(last.group(0)) + t[last.end():]
    wr(path, t)
    return True


if not append_card('channel/%s/index.html' % new['slug']):
    WARN.append('channel page has no card')
for tg in new['tags']:
    if tg == new['ch']:
        continue
    tp = 'tag/%s/index.html' % tg
    if os.path.exists(os.path.join(out, tp)):
        if append_card(tp):
            t = rd(tp)
            t = re.sub(r'(共\s*)(\d+)(\s*部)', SUB, t, 1)
            wr(tp, t)

# ---------- 4. 首页 ----------
ix = rd('index.html')
sm = re.search(r'<h2[^>]*id="%s"[^>]*>' % re.escape(new['slug']), ix)
sec_new = None


def chan_span(ix_, slug):
    """频道板块: 包含该频道 h2 且含卡片的最近一层 <section>"""
    m_ = re.search(r'<h2[^>]*id="%s"[^>]*>' % re.escape(slug), ix_)
    if not m_:
        m2 = re.search(r'<section\b[^>]*\bid="%s"[^>]*>' % re.escape(slug), ix_)
        if not m2:
            return None
        s_ = m2.start(); depth_ = 0
        for mt_ in re.finditer(r'<section\b|</section>', ix_[s_:]):
            depth_ += 1 if mt_.group(0).startswith('<section') else -1
            if depth_ == 0:
                e_ = s_ + mt_.end()
                return (s_, e_) if fc(ix_[s_:e_]) else None
        return None
    for s_ in [x.start() for x in re.finditer(r'<section\b', ix_[:m_.start()])][::-1]:
        depth_ = 0
        end_ = None
        for mt_ in re.finditer(r'<section\b|</section>', ix_[s_:]):
            depth_ += 1 if mt_.group(0).startswith('<section') else -1
            if depth_ == 0:
                end_ = s_ + mt_.end()
                break
        if end_ and end_ > m_.start() and fc(ix_[s_:end_]):
            return s_, end_
    return None


if True:
    sp_ = chan_span(ix, new['slug'])
    s0, end = sp_ if sp_ else (0, 0)
    sec = ix[s0:end]
    cs = fc(sec) if sp_ else []
    if cs:
        _tpl = [x for x in cs if _balanced(x.group(0))]
        _src = _tpl[-1] if _tpl else cs[-1]
        sec_new = sec[:cs[-1].end()] + card_for_new(_src.group(0)) + sec[cs[-1].end():]
        sec_new = re.sub(r'(浏览全部\s*)(\d+)(\s*部)', SUB, sec_new, 1)
        ix = ix.replace(sec, sec_new, 1)
if not sec_new:
    WARN.append('index channel section not found')
ix = re.sub(r'(<a href="/channel/%s/">[^<]*<small>)(\d+)( ?部)' % re.escape(new['slug']), SUB, ix, 1)
# 最近更新板块
if sec_new:
    recent_ids = [NEW] + sorted([k for k in items if k != NEW], key=lambda k: int(k[1:]), reverse=True)
    allc = {}
    for mm in fc(ix):
        mid = re.search(r'/%s/(%s\d+)/' % (URLP, PFX), mm.group(0))
        if mid:
            allc.setdefault(mid.group(1), mm.group(0))
    pick = [allc[k] for k in recent_ids if k in allc and _balanced(allc[k])][:4]
    rec = sec_new
    cs = fc(rec)
    _parts, _last = [], 0
    for _i, _m in enumerate(cs):
        _parts.append(rec[_last:_m.start()])
        if _i < len(pick): _parts.append(pick[_i])
        _last = _m.end()
    _parts.append(rec[_last:])
    rec = ''.join(_parts)
    rec = re.sub(r'(<h2[^>]*)id="%s"([^>]*>)[^<]*(<a[^>]*>[^<]*</a>)?' % re.escape(new['slug']), lambda mm: mm.group(1) + 'id="recent"' + mm.group(2) + '最近更新', rec, 1)
    if 'id="recent"' not in rec:
        rec = rec.replace('id="%s"' % new['slug'], 'id="recent"', 1)
        _f = fc(rec)[0].start() if fc(rec) else len(rec)
        _head = rec[:_f]
        _chn = [x for x in c['channels'] if x['slug'] == new['slug']][0]
        _head = _head.replace('>' + E(_chn['name']) + '<', '>最近更新<', 1).replace(E(_chn.get('desc', '')), '站点最新补充的内容，按更新时间排列', 1) if _chn.get('desc') else _head.replace('>' + E(_chn['name']) + '<', '>最近更新<', 1)
        rec = _head + rec[_f:]
    rec = re.sub(r'(</h2>(?:<[^p/][^>]*>|</[^>]+>)*<p[^>]*>)[^<]*(</p>)', lambda mm: mm.group(1) + '站点最新补充的内容，按更新时间排列' + mm.group(2), rec, 1)
    rec = re.sub(r'<a href="/channel/[^"]*/">浏览全部\s*\d+\s*部[^<]*</a>', '<a href="/sitemap.html">浏览全部 %d 部作品</a>' % len(items), rec, 1)
    fsp = chan_span(ix, c['channels'][0]['slug'])
    if fsp:
        ix = ix[:fsp[0]] + rec + ix[fsp[0]:]
    else:
        WARN.append('recent block: first channel section not found')
wr('index.html', ix)

# ---------- 5. sitemap ----------
sh = rd('sitemap.html')
sh = re.sub(r'(共收录\s*)(\d+)(\s*部)', SUB, sh, 1)
sa = [m for m in main_cards(sh) if ('data-cat="%s"' % new['ch']) in m.group(0)]
if sa:
    sh = sh[:sa[-1].end()] + card_for_new(sa[-1].group(0)) + sh[sa[-1].end():]
else:
    WARN.append('sitemap.html channel group not found')
wr('sitemap.html', sh)
sx = rd('sitemap.xml')
base = re.search(r'<loc>(https://[^/]+)/', sx).group(1)
add = '<url><loc>%s/%s/%s/</loc><lastmod>%s</lastmod></url>' % (base, URLP, NEW, DAY)
for n in range(1, NSUB + 1):
    sp = ('episode/chapter-%02d' % n) if PFX == 'd' else ('chapter/chapter-%d' % n)
    add += '<url><loc>%s/%s/%s/%s/</loc><lastmod>%s</lastmod></url>' % (base, URLP, NEW, sp, DAY)
sx = sx.replace('</urlset>', add + '</urlset>')
if '<loc>%s/</loc></url>' % base in sx:
    sx = sx.replace('<loc>%s/</loc></url>' % base, '<loc>%s/</loc><lastmod>%s</lastmod></url>' % (base, DAY), 1)
wr('sitemap.xml', sx)

# ---------- 6. 资源 ----------
import imgtools as T
import random as _r
cdir = os.path.join(site, 'assets', '_cand')
os.makedirs(os.path.join(out, 'img'), exist_ok=True)
os.makedirs(os.path.join(out, 'media'), exist_ok=True)
assert os.path.exists(os.path.join(cdir, spec['cover'])), spec['cover']
T.save_jpg(os.path.join(cdir, spec['cover']), os.path.join(out, 'img', NEW + '.jpg'))
if PFX == 'v':
    T.clip(os.path.join(out, 'img', NEW + '.jpg'), os.path.join(out, 'media', NEW + '.mp4'), 1280, 720, 10, pan=60)
elif PFX == 'd':
    for n, e in enumerate(new['subs'], 1):
        tmp = os.path.join(site, 'assets', '_cand', '_ep%d.jpg' % n)
        T.save_jpg(os.path.join(cdir, e['image']), tmp)
        T.clip(tmp, os.path.join(out, 'media', '%s_%d.mp4' % (NEW, n)), 720, 960, 10, pan=_r.Random(NEW + str(n)).choice([-40, 40, 0]))
else:
    for n, e in enumerate(new['subs'], 1):
        for pn, im in enumerate(e['images'], 1):
            T.save_jpg(os.path.join(cdir, im), os.path.join(out, 'img', '%s-%d-%d.jpg' % (NEW, n, pn)), maxside=1000, q=82)

# ---------- 7. 配平检查 ----------
def bal(t):
    return {k: (len(re.findall(r'<%s\b' % k, t)), len(re.findall(r'</%s>' % k, t))) for k in ('section', 'article', 'li', 'ul', 'div', 'a', 'p', 'h2', 'nav', 'main', 'figure')}


bad = []
for f in ['index.html', 'sitemap.html', '%s/%s/index.html' % (URLP, NEW), '%s/%s/index.html' % (URLP, PREV), 'channel/%s/index.html' % new['slug']] + ([('drama/%s/episode/chapter-01/index.html' % NEW)] if PFX == 'd' else []) + ([('comic/%s/chapter/chapter-1/index.html' % NEW)] if PFX == 'c' else []):
    bb = bal(rd(f))
    if any(x != y for x, y in bb.values()):
        bad.append(f)
if bad:
    WARN.append('UNBALANCED: %s' % bad)
changed = [f for f in ['index.html', 'sitemap.html', 'sitemap.xml', 'channel/%s/index.html' % new['slug'], '%s/%s/index.html' % (URLP, PREV)]]
print(json.dumps({'new': NEW, 'donor': DON, 'prev': PREV, 'warn': WARN}, ensure_ascii=False))

if APPLY:
    # 写回 content.json 作记录
    shutil.copy(cj, cj + '.bak_before_1119')
    rec_item = {'id': NEW, 'title': new['title'], 'cover': new['cover'], 'summary': new['summary'], 'body': new['body'], 'tags': new['tags'], 'date': DAY}
    if PFX == 'v': rec_item['media'] = new['media']
    if SUBKEY: rec_item[SUBKEY] = new['subs']
    chan['items'].append(rec_item)
    json.dump(c, open(cj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    os.makedirs(os.path.join(site, 'assets', 'covers'), exist_ok=True)
    os.makedirs(os.path.join(site, 'assets', 'videos'), exist_ok=True)
    shutil.copy(os.path.join(out, 'img', NEW + '.jpg'), os.path.join(site, 'assets', 'covers', NEW + '.jpg'))
    if PFX == 'v': shutil.copy(os.path.join(out, 'media', NEW + '.mp4'), os.path.join(site, 'assets', 'videos', NEW + '.mp4'))
sys.exit(1 if WARN else 0)
