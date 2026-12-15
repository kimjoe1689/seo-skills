# -*- coding: utf-8 -*-
"""内容丰富型首页(rich v2): 积木组合式。M['rich'] = {
  hero: banner|cinema|split|carousel|mag|center|tabs|wall,
  side: right|left|none, widgets: [hot,recent,tags,chans,topics],
  main: [rec,c0..c4,daily,rank3,timeline,wall,feed,cats,stats] 的顺序,
  forms: 5 个频道各自的区块形态 [duo,rail,bento,grid5,rank,mag,strip],
  low: [pills,topics,about] 的顺序, cnav: tiles|tabs|cards|none,
  hs: badge|bar|num|line|pill, btn: pill|text, rc: over|poster|tall, panel: plain|card|band, cw: 列最小宽度 }
仅作用于首页。"""
import re, random
from .macro import E, u_ch, mcard, _badge
from .rich_css2 import CSS_COMMON, CSS_HEROES, CSS_BLOCKS
from .rich_css3 import CSS_V3


# ============================================================================ 基础件

def _guide_title(tp, line):
    if tp == 'comic':
        return '漫画阅读说明'
    if tp == 'drama' or '短剧' in line:
        return '短剧观看说明'
    if '动漫' in line or '番' in line:
        return '追番与观看说明'
    return '观看说明'

def _L(b, k=0):
    """按模板打乱作品顺序(不同模板/不同区块看到的图序不同)"""
    items = list(b.by_date)
    random.Random('%s|%s|%s' % (b.idx, b.M['rich'].get('sd', 0), k)).shuffle(items)
    return items


def _CI(b, ch):
    items = list(ch['items'])
    random.Random('%s|%s|%s' % (b.idx, b.M['rich'].get('sd', 0), ch['slug'])).shuffle(items)
    return items



def _pool(b, ch, n):
    items = _CI(b, ch)
    for x in _L(b, 77):
        if len(items) >= n:
            break
        if x not in items:
            items.append(x)
    return items[:n]


def _cards(b, items, v, start=1):
    return ''.join(mcard(b, it, v, num=i + start) for i, it in enumerate(items))


def _box(b, role, inner, tag=None):
    t = tag or ('ul' if b.D['co'] == 'li' else b.D['gc'])
    return '<%s class="%s">%s</%s>' % (t, b.c(role), inner, t)


def _icon(b, i, name):
    return '<i class="%s" style="--h:%d">%s</i>' % (b.c('rbd'), (i * 53 + b.idx * 17) % 360, E(name[:1]))


def _sec(b, title, body, more=None, sid=None, n=None, hs=None):
    c = b.c
    i = b._ri; b._ri += 1
    R = b.M['rich']
    hs = hs or R['hs']
    idh = ' id="%s"' % sid if sid else ''
    sm = '<small>%s</small>' % E(n) if n else ''
    mh = '<a class="%s" href="%s">%s</a>' % (c('rbtn'), more, '查看更多 ›' if R['btn'] == 'pill' else '更多 →') if more else ''
    if hs == 'badge':
        pre = _icon(b, i, title)
    elif hs == 'num':
        pre = '<i class="%s">%02d</i>' % (c('rnm'), i + 1)
    else:
        pre = ''
    h = '<div class="%s %s"><span class="%s">%s<%s class="%s"%s>%s</%s>%s</span>%s</div>' % (
        c('rsh'), c('rh_' + hs), c('rshl'), pre, b.H['sec'], c('rst'), idh, E(title), b.H['sec'], sm, mh)
    return '<section class="%s">%s%s</section>' % (c('rs'), b.iw('sh', h), b.iw('sb', body))


def _tabs(b, uid, names, panels):
    c = b.c
    ins = ''.join('<input class="%s" type="radio" name="%s" id="%s%d" aria-label="%s"%s>' % (c('rti'), uid, uid, i, E(n), ' checked' if i == 0 else '') for i, n in enumerate(names))
    lbs = ''.join('<label for="%s%d">%s</label>' % (uid, i, E(n)) for i, n in enumerate(names))
    pns = ''.join('<div class="%s %s">%s</div>' % (c('rtp'), c('rtp%d' % i), p) for i, p in enumerate(panels))
    css = ''
    for i in range(len(names)):
        css += '#%s%d:checked ~ .%s label[for="%s%d"]{background:var(--%s);color:var(--%s);border-color:var(--%s)}' % (uid, i, c('rtl'), uid, i, b.S.vars['ac'], b.S.vars['act'], b.S.vars['ac'])
        css += '#%s%d:checked ~ .%s .%s{display:block}' % (uid, i, c('rtps'), c('rtp%d' % i))
    b.rich_css.append(css)
    return '<div class="%s">%s<div class="%s">%s</div><div class="%s">%s</div></div>' % (c('rtab'), ins, c('rtl'), lbs, c('rtps'), pns)


def _rail(b, items, v='poster'):
    return '<div class="%s"><ul class="%s">%s</ul></div>' % (b.c('rrail'), b.c('rrl'), ''.join('<li class="%s">%s</li>' % (b.c('rri'), mcard(b, it, v, ctx='article')) for it in items))


def _pills(b, n=24):
    v = b.idx % 3
    kl = b.kwlist()[:n]
    if v == 0:
        return '<ul class="%s">%s</ul>' % (b.c('rpill'), ''.join('<li><a href="%s">%s</a></li>' % (u, E(t)) for t, u in kl))
    if v == 1:
        return '<p class="%s">%s</p>' % (b.c('rpill'), ''.join('<a href="%s">%s</a>' % (u, E(t)) for t, u in kl))
    return '<div class="%s">%s</div>' % (b.c('rpill'), ''.join('<span><a href="%s">%s</a></span>' % (u, E(t)) for t, u in kl))


def _faq(b):
    qa = b.faq_qa(); v = b.idx % 4
    if v == 0:
        return ''.join('<details class="%s"%s><summary>%s</summary><p>%s</p></details>' % (b.c('rfq'), ' open' if i == 0 else '', E(q), E(a)) for i, (q, a) in enumerate(qa))
    if v == 1:
        return '<dl class="%s">%s</dl>' % (b.c('rfd'), ''.join('<dt>%s</dt><dd>%s</dd>' % (E(q), E(a)) for q, a in qa))
    if v == 2:
        return ''.join('<div class="%s"><h3>%s</h3><p>%s</p></div>' % (b.c('rfq2'), E(q), E(a)) for q, a in qa)
    return '<ol class="%s">%s</ol>' % (b.c('rfo'), ''.join('<li><strong>%s</strong><span>%s</span></li>' % (E(q), E(a)) for q, a in qa))


def _about(b):
    paras = ''.join('<p>%s</p>' % E(p) for p in b.ct['intro'].split('\n\n') if p.strip())
    return '<article class="%s"><h2>关于%s</h2>%s</article>' % (b.c('rabt'), E(b.ct['name']), paras)


def _topn(b, items, v='num'):
    return '<ol class="%s">%s</ol>' % (b.c('rtop'), ''.join('<li>%s</li>' % mcard(b, it, v, ctx='article', num=i + 1) for i, it in enumerate(items)))


def _chan_head(b, ch):
    return '<div class="%s"><b>%s</b><p>%s</p><a href="%s">浏览全部 %d 部 ›</a></div>' % (b.c('rch'), E(ch['name']), E(ch['desc'] or ch['items'][0]['summary']), u_ch(ch['slug']), len(ch['items']))


def _media(b, top):
    hv = b.hvid(top)
    return hv or '<figure class="%s"><img src="%s" alt="%s" width="%d" height="%d"></figure>' % (b.c('rfig'), b.img(top), E(top['title']), b.S.W, b.S.H)


def _hm(b, top):
    """首屏主媒体: vid=hero 时是视频, 否则是大图"""
    if b.M['rich'].get('vid') == 'hero':
        return _media(b, top)
    return '<a class="%s" href="%s"><img src="%s" alt="%s" width="%d" height="%d"></a>' % (b.c('rfi'), top['href'], b.img(top), E(top['title']), b.S.W, b.S.H)


def _vtile(b, top):
    return _media(b, top)


def _search(b):
    return '<form class="%s" action="/sitemap.html" role="search"><input type="search" name="q" placeholder="搜索片名、频道、关键词" aria-label="搜索"><button type="submit">搜索</button></form>' % b.c('rsrch')


def _h1(b):
    return '<h1>%s</h1><p class="%s">%s</p>' % (E(b.title_of(b.ct['theme'])), b.c('rsd'), E(b.sdesc))


def _img(b, it, role='rpic', lazy=True):
    return '<a class="%s" href="%s"><img src="%s" alt="%s" width="%d" height="%d"%s></a>' % (b.c(role), it['href'], b.img(it), E(it['title']), b.S.W, b.S.H, ' loading="lazy"' if lazy else '')


# ============================================================================ 频道导览 cnav
def cnav(b, kind):
    c = b.c
    chs = b.chans
    if kind == 'tiles':
        a = ''.join('<a class="%s" href="%s">%s<b>%s</b><small>%d 条</small></a>' % (c('rcti'), u_ch(ch['slug']), _icon(b, i, ch['name']), E(ch['name']), len(ch['items'])) for i, ch in enumerate(chs))
        return '<nav class="%s" aria-label="频道导览">%s<a class="%s" href="/sitemap.html">全部目录</a></nav>' % (c('rct'), a, c('rcall'))
    if kind == 'tabs':
        a = ''.join('<a href="%s">%s<sup>%d</sup></a>' % (u_ch(ch['slug']), E(ch['name']), len(ch['items'])) for ch in chs)
        return '<nav class="%s" aria-label="频道导览">%s</nav>' % (c('rtabs'), a)
    if kind == 'cards':
        a = ''.join('<a href="%s"><em>%02d</em><b>%s</b><small>%d 部作品</small></a>' % (u_ch(ch['slug']), i + 1, E(ch['name']), len(ch['items'])) for i, ch in enumerate(chs))
        return '<nav class="%s" aria-label="频道导览">%s</nav>' % (c('rcm'), a)
    return ''


# ============================================================================ 首屏(8种)
def hero_banner(b):
    c = b.c; L = _L(b, 1); top = L[0]
    ban = '<div class="%s"><div class="%s">%s</div>%s</div>' % (c('rbn'), c('rbnl'), _h1(b), _search(b))
    feat = '<div class="%s">%s<div class="%s"><span>%s</span><b>%s</b><a href="%s">立即观看 ›</a></div></div>' % (c('rfeat'), _hm(b, top), c('rfcap'), E(top['channel']), E(top['title']), top['href'])
    lis = ''.join('<li><a href="%s"><i>%d</i><span>%s</span><small>%s</small></a></li>' % (x['href'], k + 1, E(x['title']), E(x['channel'])) for k, x in enumerate(L[1:8]))
    hl = '<aside class="%s"><h3>今日头条</h3><ol>%s</ol></aside>' % (c('rhl'), lis)
    return '<section class="%s"><div class="%s">%s<!--CNAV--><div class="%s">%s%s</div></div></section>' % (c('rhp'), c('mw'), ban, c('rfg'), feat, hl)


def hero_cinema(b):
    c = b.c; L = _L(b, 2); top = L[0]; ch0 = b.chans[0]
    txt = '<div class="%s"><span class="%s">今日主推 · %s</span>%s<div class="%s"><a class="%s" href="/sitemap.html">浏览全部</a><a class="%s" href="%s">%s</a></div></div>' % (
        c('rhrt'), c('rkick'), E(b.line), _h1(b), c('rbs'), c('rb1'), c('rb2'), u_ch(ch0['slug']), E(ch0['name']))
    strip = '<ul class="%s">%s</ul>' % (c('rstrip'), ''.join('<li>%s</li>' % mcard(b, it, 'over', ctx='article') for it in L[1:7]))
    hero = '<section class="%s" style="--bgi:url(%s)"><div class="%s"></div><div class="%s"><div class="%s">%s<div>%s</div></div></div></section>' % (
        c('rhr'), b.img(top), c('rhrbg'), c('mw'), c('rhrg'), txt, _hm(b, top))
    return hero + '<div class="%s"><!--CNAV--></div><div class="%s %s">%s</div>' % (c('mw'), c('mw'), c('rstripw'), strip)


def hero_split(b):
    c = b.c; L = _L(b, 3); top = L[0]
    chips = '<div class="%s"><span><b>%d</b>个频道</span><span><b>%d</b>部作品</span><span><b>%d</b>个标签</span></div>' % (c('rchip'), len(b.chans), len(b.items), len(b.tags))
    f = lambda it, k: '<a class="%s %s" href="%s"><img src="%s" alt="%s" width="%d" height="%d"></a>' % (c('rhf'), c('rhf%d' % k), it['href'], b.img(it), E(it['title']), b.S.W, b.S.H)
    left = '<div class="%s"><span class="%s">%s · 影视片库</span>%s%s%s</div>' % (c('rhmt'), c('rkick'), E(b.line), _h1(b), _search(b), chips)
    right = '<div class="%s">%s%s%s</div>' % (c('rhmv'), _hm(b, top), f(L[1], 1), f(L[2], 2))
    return '<section class="%s"><div class="%s"><div class="%s">%s%s</div><!--CNAV--></div></section>' % (c('rhm'), c('mw'), c('rhmg'), left, right)


def hero_carousel(b):
    c = b.c; L = _L(b, 4); top = L[0]
    head = '<div class="%s">%s</div>' % (c('rcah'), _h1(b))
    thumbs = '<ul class="%s">%s</ul>' % (c('rcat'), ''.join('<li><a href="%s"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy"><span>%s</span></a></li>' % (x['href'], b.img(x), E(x['title']), b.S.W, b.S.H, E(x['title'])) for x in L[1:9]))
    return '<section class="%s"><div class="%s">%s<div class="%s">%s%s</div><!--CNAV--></div></section>' % (c('rca'), c('mw'), head, c('rcav'), _hm(b, top), thumbs)


def hero_mag(b):
    c = b.c; L = _L(b, 5); top = L[0]
    names = ' · '.join([b.line] + [ch['name'] for ch in b.chans])
    tick = '<div class="%s"><span>%s</span></div>' % (c('rmqe'), E((names + '   ✦   ') * 6))
    left = '<div class="%s"><span class="%s">%s</span>%s<div class="%s">%s%s</div></div>' % (c('rmgl'), c('rkick'), E(b.line), _h1(b), c('rmgp'), _img(b, L[1]), _img(b, L[2]))
    return '<section class="%s">%s<div class="%s"><div class="%s">%s<div>%s</div></div><!--CNAV--></div></section>' % (c('rmg'), tick, c('mw'), c('rmgg'), left, _hm(b, top))


def hero_center(b):
    c = b.c; L = _L(b, 6); top = L[0]
    kw = _pills(b, 8)
    mid = '<div class="%s">%s</div>' % (c('rcn1'), _hm(b, top))
    return '<section class="%s"><div class="%s"><div class="%s">%s%s%s</div><div class="%s">%s%s%s</div><!--CNAV--></div></section>' % (
        c('rcn'), c('mw'), c('rcnt'), _h1(b), _search(b), kw, c('rcnm'), _img(b, L[1], 'rcs'), mid, _img(b, L[2], 'rcs'))


def hero_tabs(b):
    c = b.c; L = _L(b, 7); top = L[0]
    names = ['主推'] + [ch['name'] for ch in b.chans[:4]]
    panels = []
    lis0 = ''.join('<li>%s</li>' % mcard(b, x, 'row', ctx='article') for x in L[1:4])
    panels.append('<div class="%s"><div class="%s">%s<div class="%s"><span>%s</span><b>%s</b></div></div><ul class="%s">%s</ul></div>' % (
        c('rhtg'), c('rhtf'), _hm(b, top), c('rfcap'), E(top['channel']), E(top['title']), c('rhts'), lis0))
    for ch in b.chans[:4]:
        its = _CI(b, ch)
        lead = '<a class="%s" href="%s"><img src="%s" alt="%s" width="%d" height="%d"><div class="%s"><span>%s</span><b>%s</b></div></a>' % (c('rhtf'), its[0]['href'], b.img(its[0]), E(its[0]['title']), b.S.W, b.S.H, c('rfcap'), E(ch['name']), E(its[0]['title']))
        side = '<ul class="%s">%s</ul>' % (c('rhts'), ''.join('<li>%s</li>' % mcard(b, x, 'row', ctx='article') for x in its[1:4]))
        panels.append('<div class="%s">%s%s</div>' % (c('rhtg'), lead, side))
    return '<section class="%s"><div class="%s">%s%s<!--CNAV--></div></section>' % (c('rht'), c('mw'), _h1(b), _tabs(b, 'th', names, panels))


def hero_wall(b):
    c = b.c; L = _L(b, 8); top = L[0]
    wall = ''.join('<img src="%s" alt="%s" width="%d" height="%d" loading="lazy">' % (b.img(L[i % len(L)]), E(L[i % len(L)]['title']), b.S.W, b.S.H) for i in range(18))
    box = '<div class="%s">%s%s<div class="%s"><a class="%s" href="/sitemap.html">浏览全部</a></div></div>' % (c('rwb'), _h1(b), _search(b), c('rbs'), c('rb1'))
    return '<section class="%s"><div class="%s">%s</div><div class="%s">%s</div><div class="%s">%s<!--CNAV--></div></section>' % (c('rw'), c('rwi'), wall, c('mw'), box, c('mw') + ' ' + c('rwm'), _hm(b, top))



def hero_grid(b):
    c = b.c; L = _L(b, 41); top = L[0]
    slides = ''.join('<a class="%s" href="%s"><img src="%s" alt="%s" width="%d" height="%d"%s><div class="%s"><span>%s</span><b>%s</b></div></a>' % (
        c('rgs'), x['href'], b.img(x), E(x['title']), b.S.W, b.S.H, '' if k == 0 else ' loading="lazy"', c('rfcap'), E(x['channel']), E(x['title'])) for k, x in enumerate(L[:5]))
    dots = '<div class="%s">%s</div>' % (c('rdots'), ''.join('<i></i>' for _ in range(5)))
    cards = []
    for k, x in enumerate(L[5:11]):
        if k == 2 and b.M['rich'].get('vid') == 'tile':
            cards.append('<li class="%s">%s</li>' % (c('rgv'), _vtile(b, x)))
        else:
            cards.append('<li>%s</li>' % mcard(b, x, 'over', ctx='article'))
    head = '<div class="%s">%s%s</div>' % (c('rgh'), _h1(b), _search(b))
    return '<section class="%s"><div class="%s">%s<div class="%s"><div class="%s"><div class="%s">%s</div>%s</div><ul class="%s">%s</ul></div><!--CNAV--></div></section>' % (
        c('rgd'), c('mw'), head, c('rgg'), c('rgl'), c('rsl2'), slides, dots, c('rgr'), ''.join(cards))


def hero_posters(b):
    c = b.c; L = _L(b, 42)
    its = L[:5]
    row = ''.join('<li class="%s">%s</li>' % (c('rpo2') if k == 2 else c('rpo1'), _img(b, x, 'rpic', lazy=(k != 2)) + ('<div class="%s"><span>%s</span><b>%s</b></div>' % (c('rpoc'), E(x['channel']), E(x['title'])) if k == 2 else '')) for k, x in enumerate(its))
    vt = '<div class="%s">%s</div>' % (c('rpov'), _vtile(b, L[5])) if b.M['rich'].get('vid') == 'tile' else ''
    return '<section class="%s"><div class="%s"><div class="%s">%s%s</div><ul class="%s">%s</ul>%s<!--CNAV--></div></section>' % (
        c('rpo'), c('mw'), c('rpot'), _h1(b), _search(b), c('rpor'), row, vt)


def hero_duo(b):
    c = b.c; L = _L(b, 43)
    big = ''.join('<a class="%s" href="%s"><img src="%s" alt="%s" width="%d" height="%d"><div class="%s"><span>%s</span><b>%s</b></div></a>' % (
        c('rdb'), x['href'], b.img(x), E(x['title']), b.S.W, b.S.H, c('rfcap'), E(x['channel']), E(x['title'])) for x in L[:2])
    small = []
    for k, x in enumerate(L[2:7]):
        if k == 0 and b.M['rich'].get('vid') == 'tile':
            small.append('<li class="%s">%s</li>' % (c('rgv'), _vtile(b, x)))
        else:
            small.append('<li>%s</li>' % mcard(b, x, 'poster', ctx='article'))
    return '<section class="%s"><div class="%s"><div class="%s">%s</div><div class="%s">%s</div><ul class="%s">%s</ul><!--CNAV--></div></section>' % (
        c('rdu'), c('mw'), c('rdut'), _h1(b) + _search(b), c('rdb2'), big, c('rdus'), ''.join(small))


HEROES = {'banner': hero_banner, 'cinema': hero_cinema, 'split': hero_split, 'carousel': hero_carousel, 'mag': hero_mag, 'center': hero_center, 'tabs': hero_tabs, 'wall': hero_wall, 'grid': hero_grid, 'posters': hero_posters, 'duo': hero_duo}


# ============================================================================ 频道区块(7种)
def f_duo(b, ch, k):
    c = b.c; its = _CI(b, ch)
    body = '<div class="%s"><div class="%s">%s</div><div class="%s">%s</div></div>' % (c('rduo'), c('rduo1'), mcard(b, its[0], 'wide', ctx='article'), c('rduo2'), ''.join(mcard(b, it, 'row', ctx='article') for it in its[1:4]))
    return _sec(b, ch['name'], body, u_ch(ch['slug']), ch['slug'], '%d 部' % len(its))


def f_rail(b, ch, k):
    c = b.c; its = _pool(b, ch, 7)
    return '<section class="%s %s %s" id="%s"><div class="%s">%s</div><div class="%s">%s</div></section>' % (
        c('rs'), c('rsplit'), c('rrev') if k % 2 else c('rfwd'), ch['slug'], c('rsl'), _chan_head(b, ch), c('rsr'), _rail(b, its, 'poster' if k % 2 == 0 else 'tall'))


def f_bento(b, ch, k):
    its = _pool(b, ch, 5)
    cs = ''.join(mcard(b, it, 'over', ctx='article') for it in its)
    return _sec(b, ch['name'], '<div class="%s">%s</div>' % (b.c('rbento'), cs), u_ch(ch['slug']), ch['slug'], '%d 部' % len(ch['items']))


def f_grid5(b, ch, k):
    its = _pool(b, ch, 6)
    return _sec(b, ch['name'], _box(b, 'rgf', _cards(b, its, b.M['rich'].get('rc3', 'tall'))), u_ch(ch['slug']), ch['slug'], '%d 部' % len(ch['items']))


def f_rank(b, ch, k):
    c = b.c; its = _CI(b, ch)
    body = '<div class="%s"><div class="%s">%s</div><div class="%s">%s</div></div>' % (c('rrk'), c('rrk1'), _topn(b, _pool(b, ch, 5), 'num'), c('rrk2'), mcard(b, its[0], 'wide', ctx='article'))
    return _sec(b, ch['name'], body, u_ch(ch['slug']), ch['slug'], '%d 部' % len(its))


def f_mag(b, ch, k):
    c = b.c; its = _CI(b, ch); t = its[0]
    lead = '<div class="%s">%s<div class="%s"><span>%s</span><h3>%s</h3><p>%s</p><a href="%s">立即观看 ›</a></div></div>' % (c('rmag'), _img(b, t, 'rmgi'), c('rmgt'), E(ch['name']), E(t['title']), E(t['summary']), t['href'])
    body = lead + _box(b, 'rg3', _cards(b, its[1:4], 'poster'))
    return _sec(b, ch['name'], body, u_ch(ch['slug']), ch['slug'], '%d 部' % len(its))


def f_strip(b, ch, k):
    its = _pool(b, ch, 4)
    body = '<p class="%s">%s</p>%s' % (b.c('rdsc'), E(ch['desc'] or its[0]['summary']), _box(b, 'rg4', _cards(b, its, b.M['rich']['rc'])))
    return _sec(b, ch['name'], body, u_ch(ch['slug']), ch['slug'], '%d 部' % len(ch['items']))


FORMS = {'duo': f_duo, 'rail': f_rail, 'bento': f_bento, 'grid5': f_grid5, 'rank': f_rank, 'mag': f_mag, 'strip': f_strip}


# ============================================================================ 其他内容区
def m_rec(b):
    L = _L(b, 9); R = b.M['rich']
    return _sec(b, b.line + '今日推荐', _box(b, 'rg4', _cards(b, L[:8], R['rc'])), '/sitemap.html', 'rec', '精选 8 部')


def m_daily(b):
    L = _L(b, 10); chs = b.chans
    names = ['全部更新'] + [ch['name'] for ch in chs[:4]]
    panels = [_box(b, 'rg4', _cards(b, L[:12], b.M['rich'].get('rc2', 'poster')))] + [_box(b, 'rg4', _cards(b, _pool(b, ch, 8), b.M['rich'].get('rc2', 'poster'))) for ch in chs[:4]]
    return _sec(b, '每日更新', _tabs(b, 'td', names, panels), '/sitemap.html', 'daily')


def m_rank3(b):
    c = b.c; L = _L(b, 11); chs = b.chans
    cols = ''.join('<div class="%s"><h3>%s</h3>%s</div>' % (c('rcol'), E(t), _topn(b, its, 'num')) for t, its in
                   (('最新上线', L[:5]), ('频道首推', [_CI(b, ch)[0] for ch in chs]), ('编辑推荐', L[5:10])))
    return _sec(b, '榜单矩阵', '<div class="%s">%s</div>' % (c('r3c'), cols), None, 'rank')


def m_timeline(b):
    c = b.c; L = _L(b, 12)
    tl = ''.join('<li class="%s"><time>%s</time>%s</li>' % (c('rtli'), E(it['date']), mcard(b, it, 'row', ctx='article')) for it in L[:8])
    return _sec(b, '更新时间线', '<ul class="%s">%s</ul>' % (c('rtl2'), tl), None, 'new')


def m_wall(b):
    L = _L(b, 13); c = b.c
    wall = ''.join(mcard(b, it, ('polar' if i % 5 == 1 else 'poster'), ctx='article') for i, it in enumerate(L[:20]))
    return _sec(b, '全部作品墙', '<div class="%s">%s</div>' % (c('rwall'), wall), '/sitemap.html', 'wall', '20 部')


def m_feed(b):
    c = b.c; L = _L(b, 14)
    body = '<div class="%s"><div class="%s">%s</div><div class="%s">%s</div></div>' % (c('r2c'), c('rlist'), ''.join(mcard(b, it, 'bar', ctx='article') for it in L[:10]), c('rlist'), ''.join(mcard(b, it, 'bar', ctx='article') for it in L[10:20]))
    return _sec(b, '每日新增', body, None, 'feed')


def m_cats(b):
    chs = b.chans
    names = [ch['name'] for ch in chs[:5]]
    panes = [_box(b, 'rgf', _cards(b, _pool(b, ch, 6), b.M['rich'].get('rc3', 'tall'))) for ch in chs[:5]]
    return _sec(b, '分类速览', _tabs(b, 'tc', names, panes), None, 'cats')


def m_stats(b):
    c = b.c; L = _L(b, 15)
    st = '<div class="%s"><div><b>%d</b><span>个频道</span></div><div><b>%d</b><span>部作品</span></div><div><b>%d</b><span>个标签</span></div><div><b>%s</b><span>最近更新</span></div></div>' % (
        c('rstt'), len(b.chans), len(b.items), len(b.tags), E(L[0]['date']))
    return '<section class="%s">%s</section>' % (c('rs'), st)


EXTRA = {'rec': m_rec, 'daily': m_daily, 'rank3': m_rank3, 'timeline': m_timeline, 'wall': m_wall, 'feed': m_feed, 'cats': m_cats, 'stats': m_stats}


# ============================================================================ 侧栏
def w_hot(b):
    return '<div class="%s"><h3>%s热播榜</h3>%s</div>' % (b.c('rsb'), E(b.line), _topn(b, _L(b, 71)[:10], 'num'))


def w_recent(b):
    return '<div class="%s"><h3>最近更新</h3>%s</div>' % (b.c('rsb'), _box(b, 'rlist', _cards(b, _L(b, 72)[:8], 'bar')))


def w_tags(b):
    return '<div class="%s"><h3>相关搜索</h3>%s</div>' % (b.c('rsb'), _pills(b, 16))


def w_chans(b):
    return '<div class="%s"><h3>频道导览</h3><ul class="%s">%s</ul></div>' % (b.c('rsb'), b.c('rcl'), ''.join('<li><a href="%s">%s<small>%d</small></a></li>' % (u_ch(x['slug']), E(x['name']), len(x['items'])) for x in b.chans))


def w_topics(b):
    return '<div class="%s"><h3>编辑推荐</h3>%s</div>' % (b.c('rsb'), _box(b, 'rlist', _cards(b, _L(b, 73)[:6], 'row')))


def w_vid(b):
    top = _L(b, 61)[0]
    return '<div class="%s"><h3>今日短片</h3>%s<p class="%s">%s</p></div>' % (b.c('rsb'), _vtile(b, top), b.c('rvcap'), E(top['title']))


def _vidblock(b, k):
    c = b.c; top = _L(b, k)[0]
    txt = '<div class="%s"><span class="%s">%s</span><h3>%s</h3><p>%s</p><a class="%s" href="%s">查看详情 ›</a></div>' % (c('rvt'), c('rkick'), E(top['channel']), E(top['title']), E(top['summary']), c('rbtn'), top['href'])
    return '<div class="%s"><div class="%s">%s</div>%s</div>' % (c('rvd'), c('rvm'), _vtile(b, top), txt)


def m_vid(b):
    return _sec(b, '今日短片', _vidblock(b, 62), None, 'clip', '10 秒')


EXTRA['vid'] = m_vid
WIDGETS = {'vid': w_vid, 'hot': w_hot, 'recent': w_recent, 'tags': w_tags, 'chans': w_chans, 'topics': w_topics}


# ============================================================================ 标签打散(降低模板间结构相似度)
VOID = {'img', 'input', 'meta', 'br', 'hr', 'link', 'source'}
WRAP_ROLES = ['rsh', 'rduo', 'rrk', 'rmag', 'rtwo', 'rside', 'rsb', 'r3c', 'rcol', 'rtxt2', 'rhrg', 'rhmg', 'rmgg', 'rcnm', 'rhtg', 'rfg', 'rfeat', 'rrk1', 'rrk2', 'rduo1', 'rduo2', 'rmain', 'rcav', 'rwb', 'rhmt', 'rhrt', 'rcnt', 'rmgl', 'rsl', 'rsr', 'rcah', 'r2c']


def scramble(b, html):
    wl = set(b.c(r) for r in WRAP_ROLES)
    TAGS = ['div', 'section', 'article', 'aside', 'div']
    WR = ['div', 'section', 'article', 'aside']
    stack = []; out = []
    for tk in re.split(r'(<[^>]+>)', html):
        m = re.match(r'<(/?)([a-zA-Z0-9]+)([^>]*?)(/?)>$', tk)
        if not m or m.group(2) in VOID or m.group(4) or tk.startswith('<!'):
            out.append(tk); continue
        close, tag, attrs = m.group(1), m.group(2), m.group(3)
        if not close:
            new = tag; wrap = None
            if tag == 'div':
                cm = re.search(r'class="([^"]*)"', attrs)
                cls = cm.group(1).split() if cm else []
                key = ' '.join(cls)
                r1 = random.Random('%d|%s|%s' % (b.idx, key, b.M['rich'].get('sd', 0)))
                new = r1.choice(TAGS)
                if cls and any(x in wl for x in cls) and r1.random() < .55:
                    wrap = r1.choice(WR)
            stack.append((tag, new, wrap))
            out.append('<%s%s>' % (new, attrs))
            if wrap:
                out.append('<%s data-w>' % wrap)
        else:
            while stack:
                t0, n0, w0 = stack.pop()
                if w0: out.append('</%s>' % w0)
                out.append('</%s>' % n0)
                if t0 == tag: break
    return ''.join(out)


# ============================================================================ 组装
def index_body(b):
    b.rich_css = []; b._ri = 0
    c = b.c; R = b.M['rich']
    hero = HEROES[R['hero']](b)
    hero = hero.replace('<!--CNAV-->', cnav(b, R['cnav']))
    main = []
    for m in R['main']:
        if m.startswith('c') and m[1:].isdigit():
            k = int(m[1:])
            ch = b.chans[k % len(b.chans)]
            main.append(FORMS[R['forms'][k % len(R['forms'])]](b, ch, k))
        else:
            main.append(EXTRA[m](b))
    low = []
    for m in R['low']:
        if m == 'pills':
            low.append(_sec(b, '相关搜索', _pills(b, 30), None, 'kw'))
        elif m == 'topics':
            low.append(_sec(b, b.line + '精选专题', b.topics(), None, 'topic'))
        elif m == 'vid':
            low.append(_sec(b, '今日短片', _vidblock(b, 63), None, 'clip', '10 秒'))
        elif m == 'about':
            low.append('<section class="%s"><div class="%s">%s<div><h2 class="%s">%s%s</h2>%s</div></div></section>' % (c('rs'), c('rtxt2'), _about(b), c('rfh'), E(b.line), _guide_title(getattr(b, 'tp', 'video'), b.line), _faq(b)))
    if R['side'] == 'none':
        mid = '<div class="%s %s">%s</div>' % (c('mw'), c('rpn_' + R['panel']), ''.join(main))
    else:
        side = ''.join(WIDGETS[w](b) for w in R['widgets'])
        mid = '<div class="%s"><div class="%s %s %s"><div class="%s">%s</div><aside class="%s">%s</aside></div></div>' % (
            c('mw'), c('rtwo'), c('rsd_' + R['side']), c('rpn_' + R['panel']), c('rmain'), ''.join(main), c('rside'), side)
    return scramble(b, '<div class="%s">' % c('sk%d' % R.get('skin', 0)) + hero + mid + '<div class="%s">%s</div>' % (c('mw'), ''.join(low)) + '</div>')


def css(b):
    R = b.M['rich']
    extra = ''
    if b.M.get('frame') == 'sidel':
        extra = '@media(min-width:1000px){~root~{padding-left:176px}~hdr~{width:176px}~hdrin~{padding:26px 12px;gap:22px}~brand~{font-size:18px}~nav~ a{padding:9px 10px;font-size:13px}}'
    if b.M.get('frame') == 'sider':
        extra = '@media(min-width:1000px){~root~{padding-right:176px}~hdr~{width:176px}~hdrin~{padding:26px 12px;gap:22px}~brand~{font-size:18px}~nav~ a{padding:9px 10px;font-size:13px}}'
    return extra + CSS_COMMON + CSS_BLOCKS + CSS_HEROES + CSS_V3 + ''.join(getattr(b, 'rich_css', [])) + '~mm~{--cw:%dpx}' % R['cw']
