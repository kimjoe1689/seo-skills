# -*- coding: utf-8 -*-
"""Homepage skin engine: layout archetype x palette x detail variant.

All styles are original, written from the operator's verbal brief. Nothing is copied
from any existing site (no markup, CSS, branding or media).

skin_id format:  <layout>-<palette>-r<radius>b<button>t<texture>,  e.g.  cinema-inkgreen-r1b0t3
  8 layouts x 10 palettes x 3 radii x 3 button styles x 4 textures = 2880 combinations.

Per site the class names (k_xxxxxx) and CSS custom-property names (--qxxxxx) are hashed
from domain + skin_id, so no two sites share a class or variable vocabulary.
Every video keeps poster/controls/playsinline/preload="metadata" and every media box has a
fixed aspect-ratio + object-fit:cover, so switching skins cannot stretch or black out media.
"""
import re
from html import escape as _esc
from itertools import product
from urllib.parse import quote

from _common import short_hash

# ------------------------------------------------------------------ dimensions
LAYOUTS = {
    'cinema':   '居中 16:9 宽屏播放器 + 双列大卡（电影感）',
    'cardflow': '浅色圆角容器 + 左竖屏视频右文 + 中部频道网格',
    'arch':     '左文右拱形视频框 + 胶囊导航 + 非对称主推',
    'sidebar':  '左侧固定边栏导航 + 右侧宽幅瀑布流海报墙',
    'banner':   '顶部沉浸式通栏 Hero + 4 列紧凑网格',
    'magazine': '杂志编辑风：居中刊头 + 分割线导航 + 非对称图文主推',
    'split':    '顶部横向频道条 + 左大卡右列表推荐',
    'gallery':  '极简画廊：大留白 + 3:4 人像卡 + 悬浮播放按钮',
}

# bg, b2 (second bg), sf (surface), fg, mu (muted), ac (accent), a2 (accent 2), bf (text on accent), ln (line), gl (glow)
PALETTES = {
    'inkgreen': ('深墨绿霓虹', '#07130f', '#0d2a22', '#10231d', '#eafff7', '#9fcfbe', '#19f5b0', '#ff4fa3', '#04110c', 'rgba(25,245,176,.22)', 'rgba(25,245,176,.30)'),
    'paper':    ('浅灰极简白', '#f6f7f9', '#e8ebf0', '#ffffff', '#111827', '#5b6472', '#111827', '#4f46e5', '#ffffff', 'rgba(17,24,39,.10)', 'rgba(79,70,229,.14)'),
    'ember':    ('暗黑橙撞色', '#0d0f14', '#171b24', '#1b2029', '#f3f4f6', '#a3a9b5', '#ff7a1a', '#ffd166', '#111111', 'rgba(255,255,255,.07)', 'rgba(255,122,26,.25)'),
    'abyss':    ('午夜深海蓝', '#061226', '#0b2147', '#0e1d3a', '#e6f0ff', '#9db4d8', '#38bdf8', '#a78bfa', '#04121f', 'rgba(56,189,248,.18)', 'rgba(56,189,248,.28)'),
    'wine':     ('酒红暗夜', '#16070b', '#2a0d15', '#24101a', '#fdecef', '#d6a7b1', '#c0304a', '#f5b971', '#ffffff', 'rgba(224,72,95,.20)', 'rgba(224,72,95,.30)'),
    'beige':    ('暖米色纸感', '#f6efe3', '#ece1cf', '#fffaf2', '#2b2118', '#6f5f4e', '#9a3412', '#b45309', '#ffffff', 'rgba(43,33,24,.12)', 'rgba(154,52,18,.12)'),
    'cyber':    ('赛博紫粉', '#0e0820', '#1d0f3d', '#1a1033', '#f5ecff', '#c3b2e6', '#d946ef', '#22d3ee', '#12051c', 'rgba(217,70,239,.22)', 'rgba(217,70,239,.32)'),
    'goldnoir': ('黑金奢华', '#0a0a0a', '#17140e', '#15130f', '#f7f1e3', '#bfb49b', '#d4a64a', '#f0d48a', '#14100a', 'rgba(212,166,74,.22)', 'rgba(212,166,74,.24)'),
    'mint':     ('薄荷清新', '#f0fbf7', '#dcf5ec', '#ffffff', '#0f2e25', '#4d6e64', '#047857', '#0d9488', '#ffffff', 'rgba(15,46,37,.10)', 'rgba(4,120,87,.14)'),
    'graphite': ('石墨灰极简', '#1c1f24', '#262a31', '#2a2f37', '#eceff3', '#a7afba', '#e5e7eb', '#94a3b8', '#16181c', 'rgba(255,255,255,.10)', 'rgba(229,231,235,.10)'),
}
PKEYS = ('name', 'bg', 'b2', 'sf', 'fg', 'mu', 'ac', 'a2', 'bf', 'ln', 'gl')

RADII = {0: ('直角', '0', '0'), 1: ('微圆', '6px', '4px'), 2: ('大圆角', '18px', '12px')}
BUTTONS = {0: '实心', 1: '描边', 2: '胶囊'}
TEXTURES = {0: '纯色', 1: '渐变', 2: '微网格', 3: '光晕'}

# curated starting points (still go through the same allocator rules)
PRESETS = [
    'cinema-inkgreen-r2b2t3', 'cardflow-paper-r2b0t1', 'arch-ember-r2b0t2', 'sidebar-abyss-r1b1t1',
    'banner-wine-r1b2t3', 'magazine-beige-r0b1t0', 'split-cyber-r2b2t3', 'gallery-mint-r2b1t0',
    'cinema-goldnoir-r0b1t3', 'cardflow-graphite-r1b0t2', 'arch-cyber-r2b2t2', 'magazine-paper-r0b0t0',
    'sidebar-wine-r2b0t1', 'banner-abyss-r0b0t2', 'split-beige-r1b1t1', 'gallery-goldnoir-r0b1t3',
]

LOGICAL = ('sk', 'wrap', 'nav', 'btn', 'btn2', 'tags', 'vid', 'txt', 'cards', 'card', 'cap', 'feat',
           'big', 'kick', 'box', 'sub', 'row', 'side', 'main', 'mast', 'lead', 'list', 'item', 'play',
           'panel', 'grid')
VARS = PKEYS[1:] + ('r', 'r2')
CSS_START = '/*skin:start*/'
CSS_END = '/*skin:end*/'
ID_RE = re.compile(r'^(%s)-(%s)-r([0-2])b([0-2])t([0-3])$' % ('|'.join(LAYOUTS), '|'.join(PALETTES)))


def parse_id(skin_id):
    m = ID_RE.match(skin_id or '')
    if not m:
        raise ValueError('非法 skin_id: %r（格式 <layout>-<palette>-r0-2b0-2t0-3）' % skin_id)
    return m.group(1), m.group(2), int(m.group(3)), int(m.group(4)), int(m.group(5))


def all_ids():
    return ['%s-%s-r%db%dt%d' % x for x in product(LAYOUTS, PALETTES, RADII, BUTTONS, TEXTURES)]


def describe(skin_id):
    l, p, r, b, t = parse_id(skin_id)
    return '%s / %s / %s·%s按钮·%s背景' % (LAYOUTS[l].split('：')[0].split(' +')[0], PALETTES[p][0], RADII[r][0], BUTTONS[b], TEXTURES[t])


# ------------------------------------------------------------------ allocation
def choose(history, domain):
    """history: skin_ids already used, in site order. Returns a new, unused skin_id whose
    layout, palette and variant all differ from the previous site, balancing usage counts."""
    used = set(history)
    prev = parse_id(history[-1]) if history else None
    lc, pc = {}, {}
    for h in history:
        l, p = parse_id(h)[:2]
        lc[l] = lc.get(l, 0) + 1
        pc[p] = pc.get(p, 0) + 1
    best = None
    for sid in all_ids():
        if sid in used:
            continue
        l, p, r, b, t = parse_id(sid)
        if prev and (l == prev[0] or p == prev[1] or (r, b, t) == prev[2:]):
            continue
        rank = (lc.get(l, 0), pc.get(p, 0), 0 if sid in PRESETS else 1, short_hash(domain, sid, n=8))
        if best is None or rank < best[0]:
            best = (rank, sid)
    if not best:
        raise RuntimeError('皮肤组合已用尽')
    return best[1]


# ------------------------------------------------------------------ naming
def names(domain, skin_id):
    """Per-site class + custom-property names, collision-free."""
    taken, c, v = set(), {}, {}
    for kind, keys, out, pre in (('c', LOGICAL, c, 'k_'), ('v', VARS, v, '--q')):
        for k in keys:
            salt = 0
            while True:
                h = pre + short_hash(domain, skin_id, kind, k, salt, n=6)
                if h not in taken:
                    break
                salt += 1
            taken.add(h)
            out[k] = h
    return c, v


# ------------------------------------------------------------------ markup pieces
EAGER = {'split': 2, 'gallery': 2}  # card images rendered above the fold next to the hero video

def E(s):
    return _esc(str(s), quote=True)


def _video(c, hero, extra=''):
    return ('<video class="%s%s" controls playsinline preload="metadata" poster="/%s" width="%d" height="%d" aria-label="%s">'
            '<source src="/%s" type="video/mp4"></video>'
            % (c['vid'], (' ' + c[extra]) if extra else '', hero['poster'], hero.get('width') or 1280,
               hero.get('height') or 720, E(hero.get('label') or '首屏预览'), hero['video']))


def _card(c, it, extra=None, play=False):
    cls = c['card'] + ''.join(' ' + c[x] for x in (extra or []))
    pl = '<span class="%s" aria-hidden="true">▶</span>' % c['play'] if play else ''
    return ('<article class="%s"><a href="%s"><img src="/%s" alt="%s" loading="lazy" decoding="async" width="%d" height="%d">%s'
            '<span class="%s">%s</span></a></article>'
            % (cls, it['href'], it['cover'], E(it['title']), it.get('width') or 720, it.get('height') or 960,
               pl, c['cap'], E(it['title'])))


def _item(c, it):
    return ('<article class="%s"><a href="%s"><img src="/%s" alt="%s" loading="lazy" decoding="async" width="%d" height="%d">'
            '<span class="%s">%s</span></a></article>'
            % (c['item'], it['href'], it['cover'], E(it['title']), it.get('width') or 720, it.get('height') or 960,
               c['cap'], E(it['title'])))


def _nav(c, chans, extra=None, label='频道导览', desc=False):
    lis = ''.join('<li><a href="/channel/%s/">%s%s</a></li>'
                  % (E(ch['slug']), ('<strong>%s</strong><span>%s</span>' % (E(ch['name']), E((ch.get('desc') or '')[:28])))
                     if desc else E(ch['name']), '') for ch in chans)
    cls = c['nav'] + ((' ' + c[extra]) if extra else '')
    return '<nav class="%s" aria-label="%s"><ul>%s</ul></nav>' % (cls, label, lis)


def _tags(c, fields):
    return '<p class="%s">相关搜索：%s</p>' % (c['tags'], ''.join(
        '<a href="/tag/%s/">%s</a>' % (quote(f, safe=''), E(f)) for f in fields))


def _btns(c, chans):
    return ('<p class="%s"><a class="%s" href="/channel/%s/">▶ 立即观看</a><a class="%s" href="/sitemap.html">浏览全部</a></p>'
            % (c['row'], c['btn'], E(chans[0]['slug']), c['btn2']))


def _head(c, d):
    kick = '<span class="%s">%s</span>' % (c['kick'], E(d['kicker'])) if d.get('kicker') else ''
    return kick + '<h1>%s</h1><p class="%s">%s</p>' % (E(d['h1']), c['sub'], E(d['sub']))


def render(skin_id, c, d):
    """d: h1, sub, kicker, chans[{slug,name,desc}], fields[], hero{video,poster,width,height,label}, featured[{href,title,cover,width,height}]"""
    l = parse_id(skin_id)[0]
    F = d['featured']
    head = _head(c, d)
    txt = '<div class="%s">%s%s%s</div>' % (c['txt'], head, _btns(c, d['chans']), _tags(c, d['fields']))
    open_ = '<section class="%s" data-skin="%s" aria-label="首屏">' % (c['sk'], skin_id)
    if l == 'cinema':
        body = (_nav(c, d['chans']) + '<div class="%s">%s%s<h2>主推短剧</h2><div class="%s">%s</div></div>'
                % (c['wrap'], _video(c, d['hero']), txt, c['cards'], ''.join(_card(c, it) for it in F)))
    elif l == 'cardflow':
        body = ('<div class="%s"><div class="%s">%s%s</div>%s<h2>主推短片</h2><div class="%s">%s</div></div>'
                % (c['wrap'], c['box'], _video(c, d['hero']), txt, _nav(c, d['chans'], 'grid', desc=True),
                   c['cards'], ''.join(_card(c, it) for it in F)))
    elif l == 'arch':
        body = ('<div class="%s"><div class="%s">%s%s</div>%s<h2>主推推荐</h2><div class="%s">%s</div></div>'
                % (c['wrap'], c['box'], txt, _video(c, d['hero']), _nav(c, d['chans']),
                   c['feat'], ''.join(_card(c, it, ['big'] if i == 0 else None) for i, it in enumerate(F))))
    elif l == 'sidebar':
        body = ('<div class="%s"><aside class="%s" aria-label="频道">%s</aside><div class="%s">%s%s<h2>海报墙</h2><div class="%s">%s</div></div></div>'
                % (c['wrap'], c['side'], _nav(c, d['chans']), c['main'], _video(c, d['hero']), txt,
                   c['cards'], ''.join(_card(c, it) for it in F)))
    elif l == 'banner':
        body = ('<div class="%s">%s</div><div class="%s"><div class="%s">%s</div>%s<h2>热播推荐</h2><div class="%s">%s</div></div>'
                % (c['panel'], _video(c, d['hero']), c['wrap'], c['box'], txt, _nav(c, d['chans']),
                   c['cards'], ''.join(_card(c, it) for it in F)))
    elif l == 'magazine':
        body = ('<div class="%s"><header class="%s">%s</header>%s<div class="%s"><div class="%s">%s</div><div class="%s">%s%s</div></div>'
                '<h2>编辑精选</h2><div class="%s">%s</div></div>'
                % (c['wrap'], c['mast'], head, _nav(c, d['chans']), c['box'], c['lead'], _video(c, d['hero']),
                   c['list'], _btns(c, d['chans']), _tags(c, d['fields']), c['feat'],
                   ''.join(_card(c, it, ['big'] if i == 0 else None) for i, it in enumerate(F))))
    elif l == 'split':
        body = (_nav(c, d['chans']) + '<div class="%s"><div class="%s"><div class="%s">%s%s</div><div class="%s"><h2>推荐列表</h2>%s</div></div></div>'
                % (c['wrap'], c['box'], c['lead'], _video(c, d['hero']), txt, c['list'],
                   ''.join(_item(c, it) for it in F)))
    elif l == 'gallery':
        body = ('<div class="%s">%s<div class="%s"><div class="%s">%s</div>%s</div>%s</div>'
                % (c['wrap'], txt, c['cards'], c['lead'], _video(c, d['hero']),
                   ''.join(_card(c, it, play=True) for it in F), _nav(c, d['chans'])))
        body = body.replace('<div class="%s">' % c['cards'], '<h2 class="%s">精选画廊</h2><div class="%s">' % (c['kick'], c['cards']), 1)
    else:
        raise ValueError(l)
    # Images that sit in the first screen beside the video load eagerly (LCP); the rest stay lazy.
    for _ in range(EAGER.get(l, 0)):
        body = body.replace(' loading="lazy" decoding="async"', ' decoding="async"', 1)
    return open_ + body + '</section>'


# ------------------------------------------------------------------ CSS
BASE = '''
.@sk{color:var($fg);margin:0 0 24px;padding:0 0 40px;overflow:hidden}
.@sk *{box-sizing:border-box}
.@sk h1{color:var($fg);font-size:clamp(22px,3vw,34px);line-height:1.3;margin:8px 0 10px}
.@sk h2{color:var($fg);font-size:19px;margin:28px 0 14px}
.@wrap{max-width:1160px;margin:0 auto;padding:24px 16px 0}
.@txt{min-width:0}
.@box,.@lead,.@list,.@main,.@panel,.@mast,.@feat,.@grid,.@side{min-width:0}
.@sk [class]{min-width:0}
.@kick{display:inline-block;color:var($a2);font-size:13px;letter-spacing:.14em;font-weight:600}
.@sub{color:var($mu);margin:0;max-width:760px}
.@row{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0 12px}
.@btn,.@btn2{display:inline-block;padding:10px 22px;text-decoration:none;font-weight:700;line-height:1.4}
.@btn2{color:var($fg);border:1px solid var($ln);border-radius:var($r2)}
.@tags{color:var($mu);font-size:13px;margin:0}
.@tags a{color:var($ac);margin:0 10px 0 4px;text-decoration:none}
.@nav ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.@nav a{display:inline-block;color:var($fg);text-decoration:none;padding:7px 14px;border:1px solid var($ln);border-radius:var($r2)}
.@nav a:hover{border-color:var($ac);color:var($ac)}
.@vid{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;background:#000;border-radius:var($r)}
.@card a,.@item a{display:block;position:relative;overflow:hidden;text-decoration:none;color:var($fg);background:var($sf);border-radius:var($r)}
.@card img{display:block;width:100%;height:auto;aspect-ratio:3/4;object-fit:cover}
.@cap{display:block;padding:10px 12px;font-size:14px;font-weight:600;line-height:1.4}
'''

BTN = {
    0: '.@btn{background:var($ac);color:var($bf);border:1px solid var($ac);border-radius:var($r2)}',
    1: '.@btn{background:transparent;color:var($ac);border:2px solid var($ac);border-radius:var($r2)}',
    2: '.@btn,.@btn2{border-radius:999px}.@btn{background:linear-gradient(90deg,var($ac),var($a2));color:var($bf);border:0;box-shadow:0 6px 20px var($gl)}',
}
TEX = {
    0: '.@sk{background:var($bg)}',
    1: '.@sk{background:linear-gradient(165deg,var($bg) 0,var($b2) 100%)}',
    2: '.@sk{background-color:var($bg);background-image:linear-gradient(var($ln) 1px,transparent 1px),linear-gradient(90deg,var($ln) 1px,transparent 1px);background-size:28px 28px}',
    3: '.@sk{background:radial-gradient(900px 420px at 50% -8%,var($gl),transparent 70%),var($bg)}',
}

LAYOUT_CSS = {
    'cinema': '''
.@sk>.@nav{background:var($sf);border-bottom:1px solid var($ln);padding:10px 12px}
.@sk>.@nav ul{justify-content:center}
.@wrap{text-align:center}
.@sk .@vid{max-width:960px;margin:0 auto 18px;box-shadow:0 18px 50px rgba(0,0,0,.45),0 0 0 1px var($ln)}
.@sub{margin:0 auto}.@row{justify-content:center}
.@cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;text-align:left}
.@card img{aspect-ratio:16/10}
.@cap{position:absolute;left:0;right:0;bottom:0;padding:28px 14px 12px;color:#fff;background:linear-gradient(transparent,rgba(0,0,0,.82))}
@media(max-width:760px){.@cards{grid-template-columns:1fr}}
''',
    'cardflow': '''
.@box{display:grid;grid-template-columns:minmax(0,360px) minmax(0,1fr);gap:28px;align-items:center;background:var($sf);border-radius:var($r);padding:22px;box-shadow:0 10px 30px rgba(0,0,0,.08)}
.@box .@vid{aspect-ratio:3/4}
.@grid ul{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:14px;margin-top:22px}
.@grid a{display:block;background:var($sf);padding:16px;border-radius:var($r)}
.@grid strong{display:block}.@grid span{display:block;color:var($mu);font-size:13px;margin-top:4px}
.@cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}
@media(max-width:900px){.@cards{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:760px){.@box{grid-template-columns:1fr;padding:14px}.@box .@vid{aspect-ratio:1/1}}
''',
    'arch': '''
.@box{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:36px;align-items:center}
.@box .@vid{max-width:420px;justify-self:end;aspect-ratio:4/5;border-radius:999px 999px var($r) var($r);border:2px solid var($ac)}
.@sk .@nav{margin-top:28px}
.@sk .@nav ul{flex-wrap:nowrap;overflow-x:auto;padding-bottom:6px}
.@sk .@nav a{border-radius:999px;white-space:nowrap;background:var($sf)}
.@feat{display:grid;grid-template-columns:2fr 1fr 1fr;grid-auto-rows:minmax(160px,auto);gap:14px}
.@feat .@card a{height:100%}
.@feat .@card img{height:100%;min-height:160px;aspect-ratio:auto}
.@big{grid-row:span 2}
.@feat .@cap{position:absolute;left:10px;right:10px;bottom:10px;background:rgba(0,0,0,.66);color:#fff;border-radius:var($r2)}
@media(max-width:760px){.@box{grid-template-columns:1fr}.@box .@vid{justify-self:center;max-width:300px}.@feat{grid-template-columns:1fr 1fr}.@big{grid-column:span 2;grid-row:auto}}
''',
    'sidebar': '''
.@wrap{display:grid;grid-template-columns:220px minmax(0,1fr);gap:28px;align-items:start}
.@side{position:sticky;top:12px;background:var($sf);border:1px solid var($ln);border-radius:var($r);padding:14px}
.@side ul{flex-direction:column;flex-wrap:nowrap}
.@side a{display:block;border:0;border-left:3px solid transparent;border-radius:0}
.@side a:hover{border-left-color:var($ac)}
.@main{min-width:0}
.@main .@vid{margin-bottom:16px}
.@cards{columns:3 200px;column-gap:14px}
.@cards .@card{break-inside:avoid;margin:0 0 14px}
.@cards .@card:nth-child(odd) img{aspect-ratio:3/4}.@cards .@card:nth-child(even) img{aspect-ratio:4/5}
@media(max-width:860px){.@wrap{grid-template-columns:minmax(0,1fr)}.@side{position:static;min-width:0}.@side ul{flex-direction:row;flex-wrap:nowrap;overflow-x:auto}.@side a{white-space:nowrap}}
''',
    'banner': '''
.@panel{position:relative;background:#000}
.@panel .@vid{max-height:72vh;border-radius:0}
.@wrap{padding-top:0}
.@box{position:relative;margin:-56px 0 0;background:var($sf);border:1px solid var($ln);border-radius:var($r);padding:20px 22px;box-shadow:0 18px 40px rgba(0,0,0,.3)}
.@sk .@nav{margin-top:20px}
.@cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.@cap{font-size:13px;padding:8px 10px}
@media(max-width:900px){.@cards{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:600px){.@cards{grid-template-columns:repeat(2,minmax(0,1fr))}.@box{margin-top:0;border-radius:0}}
''',
    'magazine': '''
.@sk{font-family:Georgia,"Songti SC","SimSun",serif}
.@mast{text-align:center;border-bottom:3px double var($fg);padding:0 0 16px}
.@mast .@sub{margin:0 auto}
.@sk .@nav{border-bottom:1px solid var($ln);padding:10px 0}
.@sk .@nav ul{justify-content:center;gap:0}
.@sk .@nav li+li{border-left:1px solid var($ln)}
.@sk .@nav a{border:0;border-radius:0;padding:4px 18px}
.@box{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:28px;margin-top:24px;align-items:start}
.@list{border-left:1px solid var($ln);padding-left:22px}
.@feat{display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr;gap:16px;align-items:start}
.@feat .@big img{aspect-ratio:4/5}
.@cap{font-weight:400;font-style:italic}
@media(max-width:860px){.@box{grid-template-columns:1fr}.@list{border-left:0;padding-left:0}.@feat{grid-template-columns:1fr 1fr}}
''',
    'split': '''
.@sk>.@nav{background:var($sf);border-bottom:1px solid var($ln);padding:8px 12px}
.@sk>.@nav ul{flex-wrap:nowrap;overflow-x:auto}
.@sk>.@nav a{white-space:nowrap;border:0}
.@box{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);gap:24px;align-items:start}
.@lead{background:var($sf);border-radius:var($r);padding:14px}
.@lead .@vid{margin-bottom:12px}
.@list h2{margin-top:0}
.@item{margin:0 0 12px}
.@item a{display:grid;grid-template-columns:96px minmax(0,1fr);gap:12px;align-items:center;padding:8px}
.@item img{display:block;width:96px;height:auto;aspect-ratio:3/4;object-fit:cover;border-radius:var($r2)}
.@item .@cap{padding:0}
@media(max-width:860px){.@box{grid-template-columns:1fr}}
''',
    'gallery': '''
.@wrap{max-width:1080px;padding:64px 20px 0}
.@txt{text-align:center;margin-bottom:40px}.@sub{margin:0 auto}.@row{justify-content:center}
.@cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:32px}
.@lead .@vid{aspect-ratio:3/4}
.@card a{background:transparent}
.@play{position:absolute;top:50%;left:50%;width:54px;height:54px;margin:-44px 0 0 -27px;border-radius:50%;background:rgba(0,0,0,.55);color:#fff;display:flex;align-items:center;justify-content:center;font-size:18px;opacity:.85;transition:transform .2s}
.@card a:hover .@play{transform:scale(1.12)}
.@cap{text-align:center;font-weight:500}
.@sk h2.@kick{display:block;text-align:center;font-size:15px}
.@sk>.@wrap>.@nav{margin-top:40px}.@sk>.@wrap>.@nav ul{justify-content:center}
@media(max-width:760px){.@cards{grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.@lead{grid-column:span 2}.@lead .@vid{aspect-ratio:4/5}.@wrap{padding-top:32px}}
''',
}


def css(skin_id, c, v):
    l, p, r, b, t = parse_id(skin_id)
    pal = dict(zip(PKEYS, PALETTES[p]))
    decl = ''.join('$%s:%s;' % (k, pal[k]) for k in PKEYS[1:]) + '$r:%s;$r2:%s;' % (RADII[r][1], RADII[r][2])
    src = '.@sk{%s}' % decl + BASE + TEX[t] + BTN[b] + LAYOUT_CSS[l]
    src = re.sub(r'\.@(\w+)', lambda m: '.' + c[m.group(1)], src)
    src = re.sub(r'\$(\w+)', lambda m: v[m.group(1)], src)
    src = re.sub(r'\s*\n\s*', '', src)
    return CSS_START + src + CSS_END


# ------------------------------------------------------------------ contrast check (used by tests)
def _lum(hexc):
    hexc = hexc.lstrip('#')
    rgb = [int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    rgb = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in rgb]
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)
