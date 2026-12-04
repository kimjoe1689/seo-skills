# -*- coding: utf-8 -*-
"""视频类静态站：以线上(=本地build)页面为底，克隆同频道详情页/卡片新增一条内容，不重新渲染，保持原版式。
用法: python patch_video_site.py <build_dir> <out_dir> <content.json> <new_id> <YYYY-MM-DD>"""
import sys, os, re, json, shutil, urllib.parse

bd, out, cjson, NEW, DAY = sys.argv[1:6]
MARK = ' · 最近更新'
c = json.load(open(cjson, encoding='utf-8'))
line, domain = c['line'], c['domain']
chs = {x['slug']: x for x in c['channels']}
items = {}
for ch in c['channels']:
    for it in ch['items']:
        items[it['id']] = dict(it, ch=ch['name'], slug=ch['slug'])
new = items[NEW]
chan = chs[new['slug']]
same = [i for i in chan['items'] if i['id'] != NEW]
DON = same[-1]['id']  # 同频道最后一个旧内容作模板
vids = sorted(items, key=lambda k: int(k[1:]))
PREV = vids[vids.index(NEW) - 1]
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


CARD = re.compile(r'<(li|article)\b[^>]*data-t="[^"]*"[^>]*>.*?</\1>', re.S)
ART = re.compile(r'<article\b[^>]*data-t="[^"]*"[^>]*>.*?</article>', re.S)
SUB = lambda m: m.group(1) + str(int(m.group(2)) + 1) + m.group(3)


def card_for_new(card):
    oid = re.search(r'/video/(v\d+)/', card).group(1)
    o = items[oid]
    s = card.replace('/video/%s/' % oid, '/video/%s/' % NEW).replace('/img/%s.jpg' % oid, '/img/%s.jpg' % NEW)
    s = s.replace(E(o['title']), E(new['title'])).replace(o['title'], new['title'])
    s = re.sub(r'· \d{4}-\d{2}-\d{2}', '· ' + DAY + MARK, s)
    if o['ch'] != new['ch']:
        s = s.replace(o['ch'], new['ch'])
    return s


# ---------- 1. 新详情页（克隆同频道最后一条） ----------
h = rd('video/%s/index.html' % DON)
prot = []


def hold(m):
    prot.append(m.group(0))
    return '\x00%d\x00' % (len(prot) - 1)


h = CARD.sub(hold, h)
desc = line + '，' + new['summary']
title_full = line + '-' + new['title']
h = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % E(title_full), h, 1)
h = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + E(desc) + m.group(2), h, 1)
h = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + E(title_full) + m.group(2), h, 1)
h = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + E(desc) + m.group(2), h, 1)
h = h.replace('/video/%s/' % DON, '/video/%s/' % NEW).replace('/img/%s.jpg' % DON, '/img/%s.jpg' % NEW).replace('/media/%s.mp4' % DON, '/media/%s.mp4' % NEW)
am = re.search(r'(<article[^>]*>)(.*?)(</article>)', h, re.S)
inner = am.group(2)
cls = re.search(r'<p class="([^"]+)">', inner[inner.index('</nav>'):]).group(1)
tags_li = ''.join('<li><a href="%s">%s</a></li>' % ((tagurl(t) if t != new['ch'] else '/channel/%s/' % new['slug']), E(t)) for t in new['tags'])
head_part = inner[:inner.index('</nav>') + 6]
head_part = re.sub(r'<h1>.*?</h1>', lambda m: '<h1>%s</h1>' % E(title_full), head_part, 1)
head_part = re.sub(r'<p>[^<]*· \d{4}-\d{2}-\d{2}</p>', lambda m: '<p>%s · %s%s</p>' % (E(new['ch']), DAY, MARK), head_part, 1)
head_part = re.sub(r'(<nav[^>]*aria-label="标签"><ul>).*?(</ul></nav>)', lambda m: m.group(1) + tags_li + m.group(2), head_part, 1, flags=re.S)
paras = [p for p in new['body'].split('\n\n') if p.strip()]
body_html = '<p>%s</p>' % E(new['summary']) + ''.join('<p class="%s">%s</p>' % (cls, E(p)) for p in paras)
h = h[:am.start()] + am.group(1) + head_part + body_html + am.group(3) + h[am.end():]
nvc = re.search(r'<nav class="([^"]+)" aria-label="上下篇">', h).group(1)
h = re.sub(r'<nav class="[^"]+" aria-label="上下篇">.*?</nav>',
           lambda m: '<nav class="%s" aria-label="上下篇"><a href="/video/%s/">‹ %s</a><a href="/sitemap.html">内容索引 ›</a></nav>' % (nvc, PREV, E(items[PREV]['title'])), h, 1, flags=re.S)
h = re.sub(r'\x00(\d+)\x00', lambda m: prot[int(m.group(1))], h)
wr('video/%s/index.html' % NEW, h)

# ---------- 2. 上一条详情页补「下一条」 ----------
p = rd('video/%s/index.html' % PREV)
p2 = p.replace('<a href="/sitemap.html">内容索引 ›</a>', '<a href="/video/%s/">%s ›</a>' % (NEW, E(new['title'])), 1)
assert p2 != p, 'prev nav not patched'
wr('video/%s/index.html' % PREV, p2)


# ---------- 3. 频道页 / 标签页 追加卡片 ----------
def append_card(path):
    t = rd(path)
    arts = list(ART.finditer(t))
    if not arts:
        return False
    last = arts[-1]
    t = t[:last.end()] + card_for_new(last.group(0)) + t[last.end():]
    wr(path, t)
    return True


assert append_card('channel/%s/index.html' % new['slug']), 'channel page'
for tg in new['tags']:
    tp = 'tag/%s/index.html' % tg
    if os.path.exists(os.path.join(out, tp)):
        append_card(tp)
        t = rd(tp)
        t = re.sub(r'(共 )(\d+)( 部作品)', SUB, t, 1)
        wr(tp, t)

# ---------- 4. 首页 ----------
ix = rd('index.html')
sec_m = re.search(r'<section\b[^>]*>(?:(?!<section\b).)*?<h2[^>]*id="%s".*?</section>(?:<p[^>]*>.*?</p>)?</section>' % re.escape(new['slug']), ix, re.S)
sec = sec_m.group(0)
arts = list(ART.finditer(sec))
newcard = card_for_new(arts[-1].group(0))
sec_new = sec[:arts[-1].end()] + newcard + sec[arts[-1].end():]
sec_new = re.sub(r'(浏览全部 )(\d+)( 部作品)', SUB, sec_new, 1)
ix = ix.replace(sec, sec_new, 1)
ix = re.sub(r'(<a href="/channel/%s/">[^<]*<small>)(\d+)( 部作品</small>)' % re.escape(new['slug']), SUB, ix, 1)
# 最近更新板块：克隆该频道板块，卡片换成最新4条
recent_ids = [NEW] + sorted([k for k in items if k != NEW], key=lambda k: int(k[1:]), reverse=True)
allcards = {}
for mm in ART.finditer(ix):
    cid = re.search(r'/video/(v\d+)/', mm.group(0)).group(1)
    allcards.setdefault(cid, mm.group(0))
pick = [allcards[k] for k in recent_ids if k in allcards][:4]
rec = sec_new
first = re.search(r'<article\b', rec).start()
last_end = list(re.finditer(r'</article>', rec))[-1].end()
rec = rec[:first] + ''.join(pick) + rec[last_end:]
rec = re.sub(r'(<h2[^>]*)id="%s"([^>]*>)[^<]*(<a[^>]*>[^<]*</a>)?' % re.escape(new['slug']), lambda mm: mm.group(1) + 'id="recent"' + mm.group(2) + '最近更新', rec, 1)
rec = re.sub(r'(</h2>(?:</span>)?<p[^>]*>)[^<]*(</p>)', lambda mm: mm.group(1) + '站点最新补充的内容，按更新时间排列' + mm.group(2), rec, 1)
rec = re.sub(r'<a href="/channel/[^"]*/">浏览全部 \d+ 部作品</a>', '<a href="/sitemap.html">浏览全部 %d 部作品</a>' % len(items), rec, 1)
first_sec = re.search(r'<section\b[^>]*>(?:(?!<section\b).)*?<h2[^>]*id="%s"' % re.escape(c['channels'][0]['slug']), ix, re.S)
ix = ix[:first_sec.start()] + rec + ix[first_sec.start():]
wr('index.html', ix)

# ---------- 5. sitemap.html / sitemap.xml ----------
sh = rd('sitemap.html')
sh = re.sub(r'(共收录 )(\d+)( 部作品)', SUB, sh, 1)
sa = [m for m in ART.finditer(sh) if 'data-cat="%s"' % new['ch'] in m.group(0)]
if sa:
    sh = sh[:sa[-1].end()] + card_for_new(sa[-1].group(0)) + sh[sa[-1].end():]
else:
    print('WARN sitemap.html channel group not found')
wr('sitemap.html', sh)
sx = rd('sitemap.xml')
base = re.search(r'<loc>(https://[^/]+)/', sx).group(1)
sx = sx.replace('</urlset>', '<url><loc>%s/video/%s/</loc><lastmod>%s</lastmod></url></urlset>' % (base, NEW, DAY))
if '<loc>%s/</loc></url>' % base in sx:
    sx = sx.replace('<loc>%s/</loc></url>' % base, '<loc>%s/</loc><lastmod>%s</lastmod></url>' % (base, DAY), 1)
wr('sitemap.xml', sx)

# ---------- 6. 新资源 ----------
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(cjson)), 'assets', 'covers', NEW + '.jpg'), os.path.join(out, 'img', NEW + '.jpg'))
os.makedirs(os.path.join(out, 'media'), exist_ok=True)
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(cjson)), 'assets', 'videos', NEW + '.mp4'), os.path.join(out, 'media', NEW + '.mp4'))
print('donor=%s prev=%s new=%s OK' % (DON, PREV, NEW))
