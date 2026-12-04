# -*- coding: utf-8 -*-
import os, re, sys, random, colorsys, shutil, json
from .css_parts import BASE, NAV, HERO, CARD, FOOT, LAYOUT
from .styles import STYLES

OUT = os.path.join(os.getcwd(), "out")
TYPES = {'video': '视频精品独立站', 'comic': '漫画精品独立站', 'drama': 'AI短剧精品独立站'}
LAYOUT_NAMES = {
 'A': '侧边栏+主内容瀑布流', 'B': '纯网格Grid视频卡片', 'C': '沉浸式大焦点图+分屏Hero', 'D': '杂志专题流',
 'E': 'OTT流媒体频道横滑', 'F': '榜单排行榜', 'G': '时间线叙事', 'H': '搜索聚合门户', 'I': '分屏导航卡片',
 'J': '沉浸式封面墙', 'K': '多频道首页门户', 'L': '视频专题聚合页', 'M': '热门榜单+编辑精选混合',
 'N': '影院级深色内容流', 'O': '玻璃拟态多层卡片'}
LKEYS = list(LAYOUT_NAMES)
HEROS = {
 'A': ['strip', 'searchc', 'split', 'slider'], 'B': ['strip', 'searchc', 'full', 'slider', 'split', 'wallr'],
 'C': ['split', 'full', 'searchl'], 'D': ['strip', 'full', 'split', 'wallr'], 'E': ['slider', 'full', 'wallr'],
 'F': ['strip', 'searchc', 'split', 'searchl'], 'G': ['strip', 'split', 'full', 'wallr'], 'H': ['searchc', 'searchl'],
 'I': ['split', 'slider', 'strip', 'full', 'searchl'], 'J': ['wallg', 'wallr'], 'K': ['slider', 'split', 'full', 'searchc'],
 'L': ['strip', 'split', 'slider', 'wallr'], 'M': ['strip', 'slider', 'split', 'full', 'searchl'],
 'N': ['full', 'slider', 'wallr'], 'O': ['split', 'searchc', 'full', 'searchl']}
NAVS = ['n1', 'n2', 'n3', 'n4', 'n5', 'n6']
CARDS = ['ovl', 'blw', 'tlt', 'sid', 'frm', 'min', 'pil', 'gls']
FOOTS = ['f1', 'f2', 'f3', 'f4', 'f5', 'f6']
RATIOS = {'video': ['16/9', '3/2', '4/3', '1/1', '4/5', '2/3'], 'comic': ['3/4', '2/3', '4/5', '1/1', '3/2', '16/9'],
          'drama': ['2/3', '3/4', '9/16', '16/9', '4/5', '1/1']}
HEADS = [dict(brand='p', hero='h1', sec='h2', card='h3', foot='h4'), dict(brand='h1', hero='h2', sec='h2', card='h3', foot='h3'),
         dict(brand='p', hero='h1', sec='h2', card='h3', foot='h2'), dict(brand='h1', hero='strong', sec='h2', card='h3', foot='h4'),
         dict(brand='p', hero='h1', sec='h2', card='h3', foot='strong')]
INTERS = ['reveal', 'tilt', 'spot', 'shrink', 'backtop', 'progress', 'ticker', 'filter']
MODS = {
 'A': ['mas_new', 'rail_hot', 'rank', 'topics'], 'B': ['grid_new', 'grid_hot', 'grid_rec', 'tags'],
 'C': ['grid_new', 'rail_hot', 'topics'], 'D': ['mag', 'topics', 'grid_new', 'rank'],
 'E': ['rail_a', 'rail_b', 'rail_c', 'rail_d'], 'F': ['rank', 'grid_new', 'tags'],
 'G': ['timeline', 'grid_new', 'rail_hot'], 'H': ['tags', 'portal', 'grid_new'],
 'I': ['tiles', 'grid_new', 'rank'], 'J': ['wallgrid', 'tags', 'grid_new'],
 'K': ['portal', 'chips_grid', 'rail_hot'], 'L': ['topics', 'rail_hot', 'grid_new'],
 'M': ['duo', 'grid_new', 'tags'], 'N': ['feed', 'rail_hot', 'tags'], 'O': ['grid_new', 'rank', 'topics']}
ASIDE = {'A': 'cats', 'D': 'rank', 'F': 'rank', 'M': 'rank', 'K': 'rank'}

# 预览模板文案池：禁止出现 docs 红线词（正版/授权/官方/独家/下载/会员/追更/全集/全网热播等）
POOL = {
 'video': dict(cats=['热门推荐', '国产精选', '日韩佳作', '欧美精选', '综艺现场', '纪录短片', '动画放映', '音乐现场'],
   a=['午夜', '晨光', '远山', '城市', '深海', '霓虹', '风起', '星河', '旧梦', '烟火', '迷雾', '逐光', '雨巷', '长夜', '夏至', '极光', '白昼', '孤岛', '余晖', '彼岸'],
   b=['来信', '纪事', '档案', '回响', '笔记', '奇谭', '漫游', '独白', '航线', '日记', '传说', '幻境', '计划', '行动', '序曲', '终章', '往事', '物语', '纪行', '密码'],
   unit='集', hot='播放', kick=['精品影视 · 精选整理', '高清影像 · 流畅浏览', '站内精选 · 一站直达'], tags=['高清', '精选', '热播', '新片', '推荐', '4K', '国语', '字幕'],
   word='影片', logo='play'),
 'comic': dict(cats=['热血冒险', '都市恋爱', '悬疑推理', '奇幻异世', '国漫精选', '校园日常', '科幻机甲', '古风仙侠'],
   a=['少年', '灵域', '月下', '王座', '千面', '星陨', '山海', '镜中', '逆光', '猎魂', '绯色', '苍穹', '夜航', '拾梦', '百鬼', '无限', '落樱', '剑影', '终焉', '黎明'],
   b=['物语', '战记', '录', '少女', '纪元', '学院', '奇缘', '之门', '旅人', '契约', '骑士', '日和', '密语', '神谕', '异闻', '传', '回廊', '联盟', '纪事', '彼端'],
   unit='话', hot='热度', kick=['精品漫画 · 连载整理', '高清条漫 · 分话阅读', '站内精选 · 随心浏览'], tags=['连载', '完结', '热血', '恋爱', '新作', '条漫', '日漫', '国漫'],
   word='漫画', logo='book'),
 'drama': dict(cats=['热播短剧', '逆袭爽剧', '甜宠恋爱', '悬疑反转', '古装穿越', '都市职场', '家庭情感', 'AI奇幻'],
   a=['重生', '闪婚', '总裁', '千金', '影帝', '替身', '神医', '战神', '赘婿', '女王', '天降', '契约', '离婚后', '错嫁', '觉醒', '归来', '豪门', '逆袭', '盲盒', '赴约'],
   b=['之后', '的秘密', '逆袭', '日记', '风云', '反击', '神话', '时刻', '来袭', '传奇', '进行时', '大作战', '的第二春', '入局', '登场', '复仇记', '反转', '双面', '宣言', '日常'],
   unit='集', hot='播放', kick=['AI短剧 · 竖屏爽看', '每集一分钟 · 一口气看完', '新剧首发 · 剧情反转'], tags=['AI短剧', '爽剧', '甜宠', '反转', '精选', '首发', '竖屏', '热播'],
   word='短剧', logo='clap')}

# ---------------------------------------------------------------- 颜色工具
def h2rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def rgb2h(r, g, b):
    return '#%02x%02x%02x' % (max(0, min(255, int(r))), max(0, min(255, int(g))), max(0, min(255, int(b))))
def shift(hexc, deg=0, dl=0.0, ds=0.0):
    if not hexc.startswith('#'): return hexc
    r, g, b = [x / 255 for x in h2rgb(hexc)]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    h = (h + deg / 360.0) % 1
    l = max(0.04, min(0.96, l + dl)); s = max(0, min(1, s + ds))
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return rgb2h(r * 255, g * 255, b * 255)

# ---------------------------------------------------------------- SVG 图片
def svg_art(tp, rng, ac, ac2, w, h, tag, big=False):
    c1 = shift(ac, rng.uniform(-35, 35), -0.12); c2 = shift(ac2, rng.uniform(-35, 35), -0.02)
    c0 = shift(ac, rng.uniform(-60, 60), -0.32, -0.1)
    ang = rng.choice([(0, 0, 1, 1), (1, 0, 0, 1), (0, 1, 1, 0), (0.5, 0, 0.5, 1)])
    uid = 'g%d' % rng.randint(100, 99999)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" preserveAspectRatio="xMidYMid slice">' % (w, h, w, h)]
    o.append('<defs><linearGradient id="%s" x1="%s" y1="%s" x2="%s" y2="%s"><stop offset="0" stop-color="%s"/><stop offset=".55" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (uid, *ang, c0, c1, c2))
    o.append('<radialGradient id="%sr" cx=".5" cy=".4" r=".7"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>' % uid)
    o.append('<pattern id="%sd" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(%d)"><circle cx="7" cy="7" r="%s" fill="#000" fill-opacity=".22"/></pattern>' % (uid, rng.choice([15, 30, 45]), rng.choice([2, 2.6, 3.2])))
    o.append('</defs>')
    o.append('<rect width="%d" height="%d" fill="url(#%s)"/>' % (w, h, uid))
    cx, cy = w * rng.uniform(.38, .62), h * rng.uniform(.3, .46)
    if tp == 'video':
        o.append('<circle cx="%.0f" cy="%.0f" r="%.0f" fill="url(#%sr)"/>' % (cx, cy, min(w, h) * .6, uid))
        for i in range(rng.randint(3, 5)):
            y = h * (0.55 + i * 0.08); amp = rng.randint(10, 34)
            o.append('<path d="M0 %.0f Q%.0f %.0f %.0f %.0f T%d %.0f V%d H0Z" fill="#fff" fill-opacity="%.2f"/>' % (y, w * .25, y - amp, w * .5, y, w, y, h, 0.05 + i * 0.03))
        r = min(w, h) * rng.uniform(.13, .2)
        o.append('<circle cx="%.0f" cy="%.0f" r="%.0f" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="%d"/>' % (cx, cy, r, max(3, w // 130)))
        o.append('<path d="M%.0f %.0f L%.0f %.0f L%.0f %.0f Z" fill="#fff" fill-opacity=".9"/>' % (cx - r * .3, cy - r * .45, cx + r * .5, cy, cx - r * .3, cy + r * .45))
        for i in range(rng.randint(6, 12)):
            bx = rng.uniform(0, w); bh = rng.uniform(.04, .2) * h
            o.append('<rect x="%.0f" y="%.0f" width="%d" height="%.0f" fill="#fff" fill-opacity=".14"/>' % (bx, h - bh, max(3, w // 60), bh))
    elif tp == 'comic':
        o.append('<rect width="%d" height="%d" fill="url(#%sd)"/>' % (w, h, uid))
        n = rng.randint(22, 34)
        import math
        for i in range(n):
            a = 2 * math.pi * i / n + rng.uniform(-.05, .05); r1 = min(w, h) * rng.uniform(.14, .25); r2 = max(w, h) * 1.2
            o.append('<path d="M%.0f %.0f L%.0f %.0f L%.0f %.0f Z" fill="#fff" fill-opacity="%.2f"/>' % (cx + r1 * math.cos(a), cy + r1 * math.sin(a), cx + r2 * math.cos(a - .035), cy + r2 * math.sin(a - .035), cx + r2 * math.cos(a + .035), cy + r2 * math.sin(a + .035), rng.uniform(.1, .26)))
        pts = []
        for i in range(16):
            a = 2 * math.pi * i / 16; r = min(w, h) * (0.26 if i % 2 == 0 else 0.15)
            pts.append('%.0f,%.0f' % (cx + r * math.cos(a), cy + r * math.sin(a)))
        o.append('<polygon points="%s" fill="#fff" fill-opacity=".92" stroke="#000" stroke-width="%d"/>' % (' '.join(pts), max(3, w // 110)))
        o.append('<path d="M%d %.0f L%d %.0f L%d %.0f Z" fill="#000" fill-opacity=".28"/>' % (0, h * .7, w, h * .45, w, h))
        o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="#000" stroke-width="%d" stroke-opacity=".7"/>' % (w * .04, h * .03, w * .92, h * .94, max(4, w // 90)))
    else:
        o.append('<polygon points="%.0f,0 %.0f,0 %.0f,%d %.0f,%d" fill="#fff" fill-opacity=".2"/>' % (w * .42, w * .58, w * .95, h, w * .05, h))
        o.append('<circle cx="%.0f" cy="%.0f" r="%.0f" fill="#000" fill-opacity=".55"/>' % (w * .5, h * .42, min(w, h) * .13))
        o.append('<path d="M%.0f %d C%.0f %.0f %.0f %.0f %.0f %.0f S%.0f %d %.0f %d Z" fill="#000" fill-opacity=".55"/>' % (w * .18, h, w * .2, h * .62, w * .35, h * .56, w * .5, h * .56, w * .8, h, w * .82, h))
        for i in range(rng.randint(8, 14)):
            o.append('<circle cx="%.0f" cy="%.0f" r="%.0f" fill="#fff" fill-opacity="%.2f"/>' % (rng.uniform(0, w), rng.uniform(0, h * .8), rng.uniform(4, min(w, h) * .06), rng.uniform(.06, .22)))
        sw = max(8, w // 22)
        for side in (0, 1):
            x = 0 if side == 0 else w - sw
            o.append('<rect x="%d" y="0" width="%d" height="%d" fill="#000" fill-opacity=".55"/>' % (x, sw, h))
            for k in range(0, h, sw * 2):
                o.append('<rect x="%.0f" y="%d" width="%.0f" height="%.0f" rx="2" fill="#fff" fill-opacity=".7"/>' % (x + sw * .25, k + sw * .3, sw * .5, sw * .9))
        o.append('<rect x="%.0f" y="%.0f" width="%.0f" height="%.0f" rx="6" fill="#000" fill-opacity=".5"/>' % (w * .62, h * .06, w * .3, h * .07))
    fs = max(14, int(min(w, h) * (.08 if big else .075)))
    o.append('<text x="%d" y="%d" font-family="Bahnschrift,Impact,sans-serif" font-size="%d" font-weight="700" fill="#fff" fill-opacity=".92" letter-spacing="2">%s</text>' % (int(w * .06), int(h * .95 - fs * .3), fs, tag))
    o.append('</svg>')
    return ''.join(o)

def svg_logo(tp, ac, ac2, rng):
    w = 96
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96"><defs><linearGradient id="l" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>' % (ac, ac2)]
    rx = rng.choice([14, 22, 30, 48])
    o.append('<rect width="96" height="96" rx="%d" fill="url(#l)"/>' % rx)
    if tp == 'video': o.append('<path d="M38 28 L70 48 L38 68Z" fill="#fff"/>')
    elif tp == 'comic': o.append('<path d="M26 30 H48 V70 H26Z M48 30 H70 V70 H48Z" fill="#fff" fill-opacity=".92"/><path d="M48 30 V70" stroke="%s" stroke-width="3"/>' % ac)
    else: o.append('<rect x="26" y="40" width="44" height="30" rx="4" fill="#fff"/><path d="M26 40 L32 26 L44 26 L38 40Z M46 40 L52 26 L64 26 L58 40Z" fill="#fff" fill-opacity=".8"/>')
    o.append('</svg>')
    return ''.join(o)

# ---------------------------------------------------------------- 站点构建

# ---------------------------------------------------------------- 全局唯一配色(300套)
_PV = None
def _lum(hexc):
    r, g, b = [x / 255 for x in h2rgb(hexc)]
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
def _contrast(a, b):
    la, lb = _lum(a), _lum(b)
    if la < lb: la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)
def _pv_table():
    global _PV
    if _PV is None:
        groups = {}
        for ti, tp_ in enumerate(('video', 'comic', 'drama')):
            for i, sp_ in enumerate(get_specs(tp_), 1):
                groups.setdefault(sp_['style'], []).append((ti, i))
        _PV = {}
        for st_, lst in groups.items():
            for rank, key in enumerate(sorted(lst)):
                _PV[key] = (rank, st_)
    return _PV
def _fit(hexc, deg, dl, dark, lo, hi, ds=0.0):
    c = shift(hexc, deg, dl, ds)
    for _ in range(14):
        L = _lum(c)
        if L > hi: c = shift(c, 0, -0.04)
        elif L < lo: c = shift(c, 0, 0.04)
        else: break
    return c
def _hex_to_rgbs(h): return ','.join(str(x) for x in h2rgb(h))
def variant_palette(tp, idx, st):
    """所有风格都按全局排名取唯一色相: 黄金角分布, 并配合明度/饱和度循环, 文字对比度校正"""
    rank, sid = _pv_table().get((('video', 'comic', 'drama').index(tp), idx), (idx, 0))
    deg = (rank * 137.50776 + sid * 29) % 360
    dl = [-0.10, 0.0, 0.10][rank % 3]; ds = [0.0, -0.30, 0.22][(rank // 3) % 3]
    pal = dict(st['pal']); dark = st['dark']
    lo, hi = (0.16, 0.8) if dark else (0.05, 0.36)
    for k in ('ac', 'ac2'):
        base = st['pal'][k]
        r_, g_, b_ = h2rgb(base)
        if max(r_, g_, b_) - min(r_, g_, b_) < 24:   # 近乎无彩色(如极简风黑色强调): 先染成同明度的有彩色
            base = shift('#c84040', 0, (colorsys.rgb_to_hls(r_ / 255, g_ / 255, b_ / 255)[1] - 0.5) * 0.9, 0.0)
        pal[k] = _fit(base, deg + (0 if k == 'ac' else 12), dl, dark, lo, hi, ds)
    for k in ('bg', 'sf', 'sf2', 'ln', 'mu'):
        if pal[k].startswith('#'): pal[k] = shift(pal[k], deg, 0, 0)
    dk = '#101018'; wt = '#ffffff'
    pal['act'] = wt if _contrast(wt, pal['ac']) >= _contrast(dk, pal['ac']) else dk
    return pal, deg
def _recolor(text, old, new):
    for k in ('ac', 'ac2'):
        o, n = old[k].lower(), new[k]
        text = re.sub(re.escape(o), n, text, flags=re.I)
        r, g, b = h2rgb(o)
        pat = r'rgba?\(\s*%d\s*,\s*%d\s*,\s*%d\s*,' % (r, g, b)
        nr, ng, nb = h2rgb(n)
        text = re.sub(pat, 'rgba(%d,%d,%d,' % (nr, ng, nb), text)
    return text

class Site:
    pass

def gen_class(rng, used):
    al = 'abcdefghijklmnopqrstuvwxyz'; ad = al + '0123456789'
    while True:
        n = rng.choice([5, 6, 6, 7])
        nm = rng.choice(al) + '_' + ''.join(rng.choice(ad) for _ in range(n))
        if nm not in used:
            used.add(nm); return nm

VARS = ['bg', 'sf', 'sf2', 'tx', 'mu', 'ac', 'ac2', 'act', 'ln', 'rd', 'sh', 'fb', 'fd', 'ra', 'gap', 'wd', 'hh', 'cm', 'ct', 'cd', 'cc', 'mx', 'my']

def make_site(tp, idx, spec, seed, build=True):
    rng = random.Random(seed)
    S = Site(); S.tp = tp; S.idx = idx; S.spec = spec
    st = STYLES[spec['style']]; S.style = st
    P = POOL[tp]
    used = set(); S.cls = {}
    def c(role):
        if role not in S.cls: S.cls[role] = gen_class(rng, used)
        return S.cls[role]
    S.c = c
    # --- 变量名体系
    scheme = spec['varscheme']
    pre = ''.join(rng.choice('abcdefghjkmnpqrstuvwxyz') for _ in range(rng.choice([1, 2, 3])))
    S.vars = {}; vused = set()
    for v in VARS:
        while True:
            if scheme == 0: nm = '%s-%s' % (pre, ''.join(rng.choice('abcdefghijklmnopqrstuvwxyz0123456789') for _ in range(3)))
            elif scheme == 1: nm = '%s%d' % (rng.choice('abcdefghjkmnpqrstuvwxyz'), rng.randint(10, 999))
            elif scheme == 2: nm = '%s_%s' % (pre, v)
            else: nm = '%s%s%d' % (pre, v[0], rng.randint(0, 99))
            if nm not in vused: vused.add(nm); S.vars[v] = nm; break
    # --- 调色
    pal, _deg = variant_palette(tp, idx, st)
    st = dict(st); st['css'] = _recolor(st['css'], STYLES[spec['style']]['pal'], pal); st['sh'] = _recolor(st['sh'], STYLES[spec['style']]['pal'], pal)
    S.style = st
    S.pal = pal
    fb, fd = st['fonts'][spec['font'] % len(st['fonts'])]
    rd = st['rd'][spec['rd'] % len(st['rd'])]
    cm, ct, cd = spec['cols']
    S.varvals = dict(bg=pal['bg'], sf=pal['sf'], sf2=pal['sf2'], tx=pal['tx'], mu=pal['mu'], ac=pal['ac'], ac2=pal['ac2'], act=pal['act'], ln=pal['ln'],
                     rd='%dpx' % rd, sh=st['sh'], fb=fb, fd=fd, ra=spec['ratio'], gap='%dpx' % spec['gap'], wd='%dpx' % spec['wd'], hh='%dpx' % spec['hh'],
                     cm=str(cm), ct=str(ct), cd=str(cd), cc=None, mx='50%', my='50%')
    num, den = [int(x) for x in spec['ratio'].split('/')]
    S.W = 600; S.H = int(round(600 * den / num))
    # --- 内容
    S.items = []
    names = set()
    for i in range(48):
        while True:
            t = rng.choice(P['a']) + rng.choice(P['b'])
            if t not in names: names.add(t); break
        if tp == 'video': dur = '%02d:%02d' % (rng.randint(3, 59), rng.randint(0, 59))
        elif tp == 'comic': dur = '第%d话' % rng.randint(8, 48)
        else: dur = '%d片段' % rng.randint(4, 12)
        S.items.append(dict(title=t, cat=P['cats'][i % 8] if rng.random() < .7 else rng.choice(P['cats']), img='c%02d.svg' % (i % 12 + 1), dur=dur,
                            views='站内精选', score='',
                            date='2026-%02d-%02d' % (rng.randint(1, 10), rng.randint(1, 28))))
    S.P = P
    S.rng = rng
    if build: build_pages(S, rng)
    return S

def build_pages(S, rng):
    c = S.c; sp = S.spec; tp = S.tp; P = S.P; H = HEADS[sp['head']]
    L = sp['layout']; items = S.items
    NAVL = [('首页', 'index.html'), ('全部' + P['word'], 'list.html'), ('热门榜单', 'index.html#rank'), ('精选专题', 'index.html#topic'), ('最新更新', 'index.html#new')]
    GLY = ['⌂', '▦', '★', '◈', '☰']

    def card(it, mode=None, num=None):
        v = mode or sp['card']
        t = it['title']
        img = '<img src="img/%s" alt="%s" width="%d" height="%d" loading="lazy">' % (it['img'], t, S.W, S.H)
        tagh = '<span class="%s">%s</span>' % (c('tag'), it['cat'])
        durh = '<span class="%s">%s</span>' % (c('dur'), it['dur'])
        cap = '<%s class="%s">%s</%s>' % (H['card'], c('cap'), t, H['card'])
        meta = '<p class="%s">%s · %s</p>' % (c('meta'), it['cat'], it['views'])
        numh = '<span class="%s">%02d</span>' % (c('num'), num) if (v == 'frm' and num) else ''
        a = '<a href="detail.html" title="%s">' % t
        if v == 'ovl':
            inner = '<figure class="%s">%s%s%s%s%s</figure>' % (c('fig'), img, tagh, durh, cap, meta)
        elif v == 'tlt':
            inner = '%s<figure class="%s">%s%s%s</figure>%s' % (cap, c('fig'), img, tagh, durh, meta)
        elif v == 'sid':
            inner = '<figure class="%s">%s%s%s</figure><hgroup>%s%s</hgroup>' % (c('fig'), img, tagh, durh, cap, meta)
        else:
            inner = '<figure class="%s">%s%s%s%s</figure>%s%s' % (c('fig'), img, tagh, durh, numh, cap, meta)
        return '<article class="%s" data-cat="%s" data-t="%s">%s%s</a></article>' % (c('card'), it['cat'], t, a, inner)

    def sech(title, more=True, sid=None):
        idh = ' id="%s"' % sid if sid else ''
        mh = '<a href="list.html">更多 ›</a>' if more else ''
        return '<%s class="%s"%s>%s%s</%s>' % (H['sec'], c('sech'), idh, title, mh, H['sec'])

    def sec(title, body, sid=None, more=True, extra=''):
        return '<section class="%s %s%s">%s%s</section>' % (c('sec'), c('wrap'), extra, sech(title, more, sid), body)

    def cards(lst, **kw):
        return ''.join(card(it, num=i + 1, **kw) for i, it in enumerate(lst))

    def chips(stick=False):
        cats = ['全部'] + P['cats']
        li = ''.join('<li><button type="button" class="%s%s" data-f="%s">%s</button></li>' % (c('chip'), ' ' + c('on') if i == 0 else '', x, x) for i, x in enumerate(cats))
        return '<nav class="%s%s" aria-label="%s分类"><ul>%s</ul></nav>' % (c('chips'), ' ' + c('stick') if stick else '', P['word'], li)

    def tagsm(title='热门搜索'):
        li = ''.join('<li><a href="list.html">%s</a></li>' % x for x in (P['tags'] + P['cats'][:4]))
        return '<nav class="%s" aria-label="%s"><ul>%s</ul></nav>' % (c('tags'), title, li)

    def rank(n=10, start=0):
        rows = ''
        for i, it in enumerate(items[start:start + n]):
            rows += ('<li class="%s" data-cat="%s" data-t="%s"><a href="detail.html"><span class="%s">%d</span><figure class="%s"><img src="img/%s" alt="%s" width="%d" height="%d" loading="lazy"></figure><hgroup><%s class="%s">%s</%s><p class="%s">%s · %s</p></hgroup></a></li>'
                     % (c('rankrow'), it['cat'], it['title'], c('num'), i + 1, c('fig'), it['img'], it['title'], S.W, S.H, H['card'], c('cap'), it['title'], H['card'], c('meta'), it['cat'], it['views']))
        return '<ol class="%s">%s</ol>' % (c('rank'), rows)

    def grid(lst, cls_extra=''):
        return '<section class="%s%s">%s</section>' % (c('grid'), cls_extra, cards(lst))

    def rail(lst):
        return '<section class="%s">%s</section>' % (c('rail'), cards(lst))

    def topics(n=3):
        out = ''
        for k in range(n):
            cat = P['cats'][(k * 3 + 1) % 8]
            ls = items[k * 5:k * 5 + 5]
            lis = ''.join('<li><a href="detail.html"><img src="img/%s" alt="%s" width="%d" height="%d" loading="lazy"><span>%s</span></a></li>' % (x['img'], x['title'], S.W, S.H, x['title']) for x in ls[1:])
            out += ('<article><a href="list.html"><figure class="%s"><img src="img/hero%d.svg" alt="%s专题" width="1280" height="720" loading="lazy"></figure></a><header><%s>%s</%s><p>%s专题精选，汇集%s相关条目，便于按主题浏览。</p></header><ul>%s</ul></article>'
                    % (c('fig'), k % 3 + 1, cat, H['card'], cat + '专题', H['card'], cat, P['word'], lis))
        return '<section class="%s">%s</section>' % (c('topic'), out)

    def portal(n=6):
        out = ''
        for k in range(n):
            cat = P['cats'][k % 8]
            ls = items[k * 6:k * 6 + 6]
            lis = ''.join('<li><a href="detail.html">%s</a></li>' % x['title'] for x in ls[1:])
            out += ('<article><%s>%s<a href="list.html">更多</a></%s><a href="detail.html"><figure class="%s"><img src="img/%s" alt="%s" width="%d" height="%d" loading="lazy"></figure></a><ul>%s</ul></article>'
                    % (H['card'], cat, H['card'], c('fig'), ls[0]['img'], ls[0]['title'], S.W, S.H, lis))
        return '<section class="%s">%s</section>' % (c('portal'), out)

    def tiles():
        out = ''.join('<a href="list.html"><img src="img/c%02d.svg" alt="%s" width="%d" height="%d" loading="lazy"><strong>%s</strong><small>共 %d 部</small></a>' % (k + 1, P['cats'][k], S.W, S.H, P['cats'][k], 120 + k * 37) for k in range(8))
        return '<nav class="%s" aria-label="分类导航">%s</nav>' % (c('tiles'), out)

    def timeline():
        lis = ''
        for it in items[:8]:
            lis += '<li><time datetime="%s">%s</time>%s</li>' % (it['date'], it['date'], card(it, mode='sid'))
        return '<ol class="%s">%s</ol>' % (c('tl'), lis)

    def mag():
        f = items[0]
        feat = ('<article class="%s"><a href="detail.html"><figure class="%s"><img src="img/hero1.svg" alt="%s" width="1280" height="720"></figure><%s>%s</%s><p>%s</p></a></article>'
                % (c('card'), c('fig'), f['title'], H['card'], f['title'] + ' · 主编推荐', H['card'], '本期焦点：' + f['cat'] + '，口碑与热度双高，值得一看。'))
        lis = ''.join('<li><a href="detail.html"><span class="%s">%s</span><br>%s</a></li>' % (c('meta'), x['cat'] + ' · ' + x['date'], x['title']) for x in items[1:6])
        return '<section class="%s">%s<ul>%s</ul></section>' % (c('mag'), feat, lis)

    def duo():
        r = rank(5)
        eds = '<section class="%s">%s%s</section>' % (c('ed'), card(items[6], mode='blw'), ''.join(card(x, mode='sid') for x in items[7:11]))
        return ('<section class="%s %s"><section class="%s">%s</section></section>' % (c('sec'), c('wrap'), c('duo'),
                '<section>%s%s</section><section>%s%s</section>' % (sech('热门榜单', True, 'rank'), r, sech('编辑精选', True, 'topic'), eds)))

    def wallgrid():
        return '<section class="%s">%s</section>' % (c('wallgrid'), ''.join(card(it, mode='ovl') for it in items[:20]))

    def feed():
        return '<section class="%s">%s</section>' % (c('feed'), ''.join(card(it, mode='sid') for it in items[:10]))

    def textm():
        return ('<section class="%s %s"><article class="%s"><h2>关于{{SITE_NAME}}</h2><p>{{SITE_NAME}}是专注于%s的精品内容平台，提供高清、流畅、每日更新的%s资源。{{SITE_DESC}} 欢迎收藏本站 {{DOMAIN}}，第一时间获取最新%s更新。</p></article></section>'
                % (c('sec'), c('wrap'), c('txt'), P['word'], P['word'], P['word']))

    def hero_text():
        k = P['kick'][sp['kick'] % 3]
        return k

    def search_form():
        return '<form class="%s" action="list.html" role="search"><input type="search" name="q" placeholder="搜索%s、关键词…" aria-label="搜索"><button type="submit">搜索</button></form>' % (c('search'), P['word'])

    def hero():
        v = sp['hero']; k = hero_text(); T = H['hero']
        title = '<%s>{{SITE_NAME}} · %s精选</%s>' % (T, P['word'], T)
        sub = '<p>{{SITE_DESC}}</p>'
        btns = '<a class="%s" href="list.html">立即观看</a><a class="%s" href="#rank">热门榜单</a>' % (c('btn'), c('btn2'))
        himg = '<figure class="%s"><img src="img/hero1.svg" alt="{{SITE_NAME}}" width="1280" height="720"></figure>' % c('fig')
        kick = '<span class="%s">%s</span>' % (c('kicker'), k)
        if v == 'split':
            return '<section class="%s"><div class="%s"><article class="%s">%s%s%s%s</article>%s</div></section>' % (c('hero'), c('wrap'), c('herotxt'), kick, title, sub, btns, himg)
        if v == 'full':
            return '<section class="%s">%s<div class="%s"><article class="%s">%s%s%s%s</article></div></section>' % (c('hero'), himg, c('wrap'), c('herotxt'), kick, title, sub, btns)
        if v == 'slider':
            sl = ''
            for i in range(3):
                sl += ('<article class="%s%s"><figure class="%s"><img src="img/hero%d.svg" alt="{{SITE_NAME}}" width="1280" height="720"></figure><div class="%s">%s<%s>%s</%s><p>%s</p>%s</div></article>'
                       % (c('slide'), ' ' + c('on') if i == 0 else '', c('fig'), i + 1, c('herotxt'), kick, T, items[i]['title'] + ' · ' + items[i]['cat'], T, '{{SITE_DESC}}', '<a class="%s" href="detail.html">立即观看</a>' % c('btn')))
            dots = '<nav class="%s" aria-label="轮播">%s</nav>' % (c('dots'), ''.join('<button type="button" aria-label="第%d张"%s></button>' % (i + 1, ' class="%s"' % c('on') if i == 0 else '') for i in range(3)))
            return '<section class="%s">%s%s</section>' % (c('hero'), sl, dots)
        if v in ('searchc', 'searchl'):
            if v == 'searchc':
                return '<section class="%s"><div class="%s">%s%s%s%s%s</div></section>' % (c('hero'), c('wrap'), title, sub, search_form(), tagsm(), '')
            return '<section class="%s"><div class="%s"><article>%s%s%s%s</article>%s</div></section>' % (c('hero'), c('wrap'), title, sub, search_form(), tagsm(), himg)
        if v in ('wallg', 'wallr'):
            n = 12 if v == 'wallg' else 8
            w = ''.join('<figure class="%s"><img src="img/c%02d.svg" alt="" width="%d" height="%d"></figure>' % (c('fig'), (i * 3) % 12 + 1, S.W, S.H) for i in range(n))
            return '<section class="%s"><div class="%s">%s</div><div class="%s">%s%s%s%s</div></section>' % (c('hero'), c('wall'), w, c('herotxt'), title, sub, btns if v == 'wallg' else '', '')
        return '<section class="%s"><div class="%s">%s%s</div></section>' % (c('hero'), c('wrap'), title, sub)

    # ----- 模块渲染
    def render_mod(m):
        if m == 'mas_new': return sec('最新更新', '<section class="%s">%s</section>' % (c('mas'), cards(items[:16])), 'new')
        if m == 'grid_new': return sec('最新更新', grid(items[:12]), 'new')
        if m == 'grid_hot': return sec('热门推荐', grid(items[12:24]), 'hot')
        if m == 'grid_rec': return sec('编辑推荐', grid(items[24:36]))
        if m == 'rail_hot': return sec('热门推荐', rail(items[10:22]), 'hot')
        if m == 'rail_a': return sec(P['cats'][0], rail(items[0:10]), 'hot')
        if m == 'rail_b': return sec(P['cats'][1], rail(items[10:20]), 'new')
        if m == 'rail_c': return sec(P['cats'][2], rail(items[20:30]))
        if m == 'rail_d': return sec(P['cats'][3], rail(items[30:40]), 'topic')
        if m == 'rank': return sec('热门榜单', rank(10), 'rank')
        if m == 'topics': return sec('精选专题', topics(3), 'topic')
        if m == 'tags': return sec('热门标签', tagsm(), more=False)
        if m == 'mag': return sec('今日焦点', mag(), 'topic')
        if m == 'timeline': return sec('更新时间线', timeline(), 'new')
        if m == 'portal': return sec('频道总览', portal(6 if L == 'H' else 8), 'topic')
        if m == 'tiles': return sec('分类导航', tiles(), 'topic')
        if m == 'wallgrid': return sec('封面墙', wallgrid(), 'new', extra='')
        if m == 'chips_grid': return sec('分类浏览', chips() + grid(items[:12]), 'new')
        if m == 'feed': return sec('为你推荐', chips(stick=True) + feed(), 'new')
        if m == 'duo': return duo()
        return ''

    def cat_aside():
        lis = ''.join('<li><a href="list.html">%s</a></li>' % x for x in P['cats'])
        return '<aside class="%s"><strong>%s分类</strong><ul>%s</ul></aside>' % (c('catside'), P['word'], lis)

    def rank_aside():
        return '<aside class="%s %s"><%s class="%s">热门榜单</%s>%s</aside>' % (c('side'), c('rkside'), H['sec'], c('sech'), H['sec'], rank(6))

    # ----- 页面外壳
    nv = sp['nav']
    def navlinks(cur):
        li = ''.join('<li><a href="%s"%s>%s</a></li>' % (u, ' class="%s"' % c('on') if u == cur else '', n) for n, u in NAVL)
        return li
    brand_inner = '<a class="%s" href="index.html"><img src="img/logo.svg" alt="{{SITE_NAME}}" width="32" height="32"><span>{{SITE_NAME}}</span></a>' % c('brand')
    brand = '<%s class="%s">%s</%s>' % (H['brand'], c('bt'), brand_inner, H['brand'])
    ticker = ('<aside class="%s" aria-label="公告"><p>{{SITE_NAME}} 公告：本站所有%s均来自互联网，每日定时更新，请收藏最新地址 {{DOMAIN}}，防止迷路。</p></aside>' % (c('tick'), P['word'])) if 'ticker' in sp['inter'] else ''
    def header(cur):
        if nv == 'n3':
            return ('<header class="%s"><div class="%s %s">%s<button type="button" class="%s" aria-label="菜单"><i></i><i></i><i></i></button></div><nav class="%s" aria-label="主导航"><ul>%s</ul></nav><p class="%s"></p></header>'
                    % (c('hdr'), c('wrap'), c('hdrin'), brand, c('burger'), c('nav'), navlinks(cur), c('mask')))
        if nv == 'n2':
            return '<header class="%s"><div class="%s %s">%s<nav class="%s" aria-label="主导航"><ul>%s</ul></nav></div></header>' % (c('hdr'), c('wrap'), c('hdrin'), brand, c('nav'), navlinks(cur))
        return '<header class="%s"><div class="%s %s">%s<nav class="%s" aria-label="主导航"><ul>%s</ul></nav></div></header>' % (c('hdr'), c('wrap'), c('hdrin'), brand, c('nav'), navlinks(cur))
    def tabbar(cur):
        if nv != 'n4': return ''
        li = ''.join('<li><a href="%s"%s><b>%s</b>%s</a></li>' % (u, ' class="%s"' % c('on') if u == cur else '', GLY[i], n[:2]) for i, (n, u) in enumerate(NAVL))
        return '<nav class="%s" aria-label="底部导航"><ul>%s</ul></nav>' % (c('tabbar'), li)
    def footer():
        f = sp['foot']; FH = H['foot']
        links = ''.join('<li><a href="%s">%s</a></li>' % (u, n) for n, u in NAVL)
        cats = ''.join('<li><a href="list.html">%s</a></li>' % x for x in P['cats'][:5])
        copy = '<small>© {{YEAR}} {{SITE_NAME}} · {{DOMAIN}} · 本站内容均来自互联网，如有侵权请联系删除。</small>'
        if f == 'f1': return '<footer class="%s"><div class="%s"><p>© {{YEAR}} {{SITE_NAME}} · {{DOMAIN}}</p><p>本站内容均来自互联网，如有侵权请联系删除。</p></div></footer>' % (c('foot'), c('wrap'))
        if f == 'f2':
            return ('<footer class="%s"><div class="%s"><div class="%s"><section><%s>{{SITE_NAME}}</%s><p class="%s">{{SITE_DESC}}</p></section><section><%s>快速导航</%s><ul>%s</ul></section><section><%s>%s分类</%s><ul>%s</ul></section><section><%s>关于</%s><ul><li><a href="index.html">版权声明</a></li><li><a href="index.html">联系我们</a></li><li><a href="index.html">网站地图</a></li></ul></section></div>%s</div></footer>'
                    % (c('foot'), c('wrap'), c('footgrid'), FH, FH, c('meta'), FH, FH, links, FH, P['word'], FH, cats, FH, FH, copy))
        if f == 'f3':
            return '<footer class="%s"><div class="%s"><div class="%s"><%s>{{SITE_NAME}}</%s><ul>%s%s</ul></div>%s</div></footer>' % (c('foot'), c('wrap'), c('footgrid'), FH, FH, links, cats, copy)
        if f == 'f4':
            return '<footer class="%s"><div class="%s"><ul>%s</ul>%s</div></footer>' % (c('foot'), c('wrap'), links + cats, copy)
        if f == 'f5':
            return '<footer class="%s"><div class="%s"><%s>收藏 {{DOMAIN}}，永不迷路</%s><p>{{SITE_DESC}}</p><ul>%s</ul>%s</div></footer>' % (c('foot'), c('wrap'), FH, FH, links, copy)
        return ('<footer class="%s"><div class="%s"><div class="%s"><section><%s>{{SITE_NAME}}</%s><p>{{SITE_DESC}}</p></section><section><%s>站点导航</%s><ul>%s</ul></section></div>%s</div></footer>'
                % (c('foot'), c('wrap'), c('footgrid'), FH, FH, FH, FH, links + cats, copy))

    notice = '' if ticker else '<aside class="%s" aria-label="站点公告"><p>收藏本站 {{DOMAIN}}，每日更新最新%s。</p></aside>' % (c('notice'), P['word'])
    def shell(cur, page, title, main):
        back = '<button type="button" class="%s" aria-label="返回顶部">↑</button>' % c('back') if 'backtop' in sp['inter'] else ''
        return ('<!DOCTYPE html>\n<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
                '<title>%s</title><meta name="description" content="{{SITE_DESC}}"><meta name="keywords" content="{{SITE_KEYWORDS}}">'
                '<meta name="theme-color" content="%s"><link rel="canonical" href="https://{{DOMAIN}}/%s"><link rel="icon" href="img/logo.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css"></head>\n'
                '<body class="%s">\n%s%s\n<main>%s</main>\n%s\n%s%s<script src="app.js" defer></script></body></html>'
                % (title, S.pal['bg'] if S.pal['bg'].startswith('#') else '#111111', page, c('root'), ticker, header(cur), main, notice, footer(), tabbar(cur) + back))

    def wrap_lay(col_html, aside_html, force=False):
        has = bool(aside_html)
        if not has: return col_html
        return '<div class="%s %s %s">%s<div class="%s">%s</div></div>' % (c('wrap'), c('lay'), c('hasside'), aside_html, c('col'), col_html)

    # ---- index
    order = list(sp['order'])
    parts = [render_mod(m) for m in order] + [textm()]
    aside_kind = ASIDE.get(L)
    col = ''.join(parts)
    if aside_kind == 'cats':
        body = hero() + wrap_lay(col, cat_aside())
        body = body.replace('<section class="%s %s"' % (c('sec'), c('wrap')), '<section class="%s %s"' % (c('sec'), c('wrap')))
    else:
        body = hero() + col
    S.index = shell('index.html', 'index.html', '{{SITE_NAME}} - {{SITE_DESC}}', body)

    # ---- list
    cat_cls = '' if L != 'A' else ''
    lst_items = items[:24]
    if L == 'A': lgrid = '<section class="%s">%s</section>' % (c('mas'), cards(lst_items))
    elif L == 'J': lgrid = '<section class="%s">%s</section>' % (c('wallgrid'), ''.join(card(it, mode='ovl') for it in lst_items))
    else: lgrid = grid(lst_items)
    pager = '<nav class="%s" aria-label="分页"><ul>%s</ul></nav>' % (c('pager'), ''.join('<li><a href="list.html"%s>%s</a></li>' % (' class="%s"' % c('on') if i == 1 else '', x) for i, x in enumerate(['1', '2', '3', '4', '5', '下一页'], 1)))
    ph = '<header class="%s %s"><%s>全部%s</%s><p>浏览 {{SITE_NAME}} 精选%s条目，按频道与标签整理</p></header>' % (c('pagehead'), c('wrap'), 'h2' if H['brand'] == 'h1' else 'h1', P['word'], 'h2' if H['brand'] == 'h1' else 'h1', P['word'])
    colh = '<section class="%s %s">%s</section><section class="%s %s">%s</section><section class="%s %s">%s</section>' % (c('sec'), c('wrap'), chips(), c('sec'), c('wrap'), lgrid, c('sec'), c('wrap'), pager)
    if aside_kind == 'cats': lbody = ph + wrap_lay(colh, cat_aside())
    elif aside_kind == 'rank': lbody = ph + wrap_lay(colh, rank_aside())
    else: lbody = ph + colh
    S.list = shell('list.html', 'list.html', '全部%s - {{SITE_NAME}}' % P['word'], lbody)

    # ---- detail
    it = items[0]
    if tp == 'comic':
        media = '<section class="%s">%s</section>' % (c('reader'), ''.join('<figure class="%s"><img src="img/p%d.svg" alt="%s 第%d页" width="600" height="800" loading="lazy"></figure>' % (c('fig'), k + 1, it['title'], k + 1) for k in range(4)))
        eptitle = '章节列表'
    else:
        media = '<a class="%s" href="#" aria-label="播放"><img src="img/hero1.svg" alt="%s" width="1280" height="720"><span class="%s">▶</span></a>' % (c('player'), it['title'], c('play'))
        eptitle = '选集播放' if tp == 'drama' else '相关片段'
    tt = 'h2' if H['brand'] == 'h1' else 'h1'
    info = ('<article class="%s"><%s>%s</%s><p>%s · %s · 编辑于 %s</p>%s<p>%s《%s》简介：本页为模板骨架说明，正式站点由内容清单覆盖。{{SITE_DESC}}</p></article>'
            % (c('info'), tt, it['title'], tt, it['cat'], it['views'], it['date'], tagsm('标签'), P['word'], it['title']))
    eps = ''
    if tp in ('drama', 'comic'):
        eps = '<nav class="%s" aria-label="%s"><ul>%s</ul></nav>' % (c('eps'), eptitle, ''.join('<li><a href="detail.html"%s>%d</a></li>' % (' class="%s"' % c('on') if i == 1 else '', i) for i in range(1, 31)))
    rel = sech('猜你喜欢', False) + (rail(items[2:12]) if L in ('E', 'N', 'L') else grid(items[2:10]))
    dcol = '<section class="%s %s">%s%s%s</section><section class="%s %s">%s</section>' % (c('sec'), c('wrap'), media, info, eps, c('sec'), c('wrap'), rel)
    if aside_kind == 'cats': dbody = wrap_lay(dcol, cat_aside())
    elif aside_kind == 'rank': dbody = wrap_lay(dcol, rank_aside())
    else: dbody = dcol
    S.detail = shell('detail.html', 'detail.html', '%s - {{SITE_NAME}}' % it['title'], dbody)

# ---------------------------------------------------------------- CSS / JS 组装
BARE = {'tickan', 'mtk'}
def process(text, S):
    text = re.sub(r'\$(\w+)\$([0-9a-fA-F]{2})(?![0-9a-zA-Z])', lambda m: 'color-mix(in srgb,$%s$ %d%%,transparent)' % (m.group(1), round(int(m.group(2), 16) / 255 * 100)), text)
    text = re.sub(r'~(\w+)~', lambda m: (S.c(m.group(1)) if m.group(1) in BARE else '.' + S.c(m.group(1))), text)
    text = text.replace('..', '.')
    text = re.sub(r'\$(\w+)\$', lambda m: 'var(--%s)' % S.vars[m.group(1)], text)
    text = text.replace('--cc:', '--%s:' % S.vars['cc'])
    return text

def build_css(S):
    sp = S.spec; st = S.style
    root = ':root{' + ''.join('--%s:%s;' % (S.vars[k], v) for k, v in S.varvals.items() if v is not None) + '--%s:var(--%s);}\n' % (S.vars['cc'], S.vars['cm'])
    parts = [BASE, NAV[sp['nav']], HERO[sp['hero']], CARD[sp['card']], FOOT[sp['foot']], LAYOUT[sp['layout']], st['css']]
    css = root + '\n'.join(process(p, S) for p in parts)
    return css

JS = {
'reveal': "var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('__in__');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.__card__,.__rankrow__,.__sech__').forEach(function(n){n.classList.add('__rv__');io.observe(n)});",
'tilt': "if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.__card__').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}",
'spot': "document.querySelectorAll('.__card__').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--§mx§',(e.clientX-r.left)+'px');n.style.setProperty('--§my§',(e.clientY-r.top)+'px')})});",
'shrink': "var hd=document.querySelector('.__hdr__');if(hd){addEventListener('scroll',function(){hd.classList.toggle('__sm__',scrollY>24)},{passive:true})}",
'backtop': "var bt=document.querySelector('.__back__');if(bt){addEventListener('scroll',function(){bt.classList.toggle('__in__',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}",
'progress': "var pg=document.createElement('p');pg.className='__prog__';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});",
'ticker': "",
'filter': "var cp=document.querySelectorAll('.__chip__');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('__on__',x===b)});document.querySelectorAll('.__card__,.__rankrow__').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('__hide__',!ok)})})});",
'search': "var sf=document.querySelector('.__search__ input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.__card__').forEach(function(n){n.classList.toggle('__hide__',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}",
'drawer': "var bg=document.querySelector('.__burger__'),nv=document.querySelector('.__nav__'),mk=document.querySelector('.__mask__');function tg(o){[bg,nv,mk].forEach(function(n){n&&n.classList.toggle('__open__',o)})}if(bg){bg.addEventListener('click',function(){tg(!nv.classList.contains('__open__'))});mk&&mk.addEventListener('click',function(){tg(false)});nv.addEventListener('click',function(e){if(e.target.tagName==='A')tg(false)})}",
'slider': "var sl=document.querySelectorAll('.__slide__'),dt=document.querySelectorAll('.__dots__ button'),cur=0,tm;function go(i){cur=(i+sl.length)%sl.length;sl.forEach(function(s,k){s.classList.toggle('__on__',k===cur)});dt.forEach(function(d,k){d.classList.toggle('__on__',k===cur)})}if(sl.length){dt.forEach(function(d,k){d.addEventListener('click',function(){go(k);rs()})});function rs(){clearInterval(tm);tm=setInterval(function(){go(cur+1)},5200)}rs()}",
}
def build_js(S):
    sp = S.spec
    keys = [k for k in sp['inter'] if k in JS and JS[k]]
    if sp['hero'] in ('searchc', 'searchl'): keys.append('search')
    if sp['nav'] == 'n3': keys.append('drawer')
    if sp['hero'] == 'slider': keys.append('slider')
    body = '\n'.join(JS[k] for k in keys)
    body = re.sub(r'__(\w+?)__', lambda m: S.c(m.group(1)), body)
    body = re.sub(r'§(\w+)§', lambda m: S.vars[m.group(1)], body)
    return '(function(){"use strict";\n' + body + '\n})();\n'

def write_site(S, root):
    d = os.path.join(root, TYPES_DIR[S.tp], '%s_%03d' % (S.tp, S.idx))
    if os.path.exists(d): shutil.rmtree(d)
    os.makedirs(os.path.join(d, 'img'))
    sw = lambda p, t: open(os.path.join(d, p), 'w', encoding='utf-8', newline='\n').write(t)
    sw('index.html', S.index); sw('list.html', S.list); sw('detail.html', S.detail)
    sw('style.css', build_css(S)); sw('app.js', build_js(S))
    # 图片
    rng = random.Random(S.spec['seed'] + 99)
    ac, ac2 = S.pal['ac'], S.pal['ac2']
    num, den = [int(x) for x in S.spec['ratio'].split('/')]
    w, h = 600, int(round(600 * den / num))
    label = {'video': 'EP', 'comic': 'CH', 'drama': 'EP'}[S.tp]
    for i in range(12):
        sw('img/c%02d.svg' % (i + 1), svg_art(S.tp, rng, ac, ac2, w, h, '%s.%02d' % (label, i + 1)))
    for i in range(3):
        sw('img/hero%d.svg' % (i + 1), svg_art(S.tp, rng, ac, ac2, 1280, 720, 'No.%d' % (i + 1), True))
    if S.tp == 'comic':
        for i in range(4): sw('img/p%d.svg' % (i + 1), svg_art('comic', rng, ac, ac2, 600, 800, 'P.%02d' % (i + 1)))
    sw('img/logo.svg', svg_logo(S.tp, ac, ac2, rng))
    meta = dict(type=S.tp, idx=S.idx, layout=S.spec['layout'], layout_name=LAYOUT_NAMES[S.spec['layout']], style=S.style['name'],
                hero=S.spec['hero'], nav=S.spec['nav'], card=S.spec['card'], footer=S.spec['foot'], ratio=S.spec['ratio'], heading=S.spec['head'],
                interactions=sorted(S.spec['inter']), module_order=S.spec['order'], placeholders=['{{SITE_NAME}}', '{{SITE_DESC}}', '{{SITE_KEYWORDS}}', '{{DOMAIN}}', '{{YEAR}}'])
    sw('template.json', json.dumps(meta, ensure_ascii=False, indent=1))
    return d

TYPES_DIR = {'video': '视频精品独立站', 'comic': '漫画精品独立站', 'drama': 'AI短剧精品独立站'}

# ---------------------------------------------------------------- 规格选择(保证 10 项中至少 7 项不同)
def axes(sp):
    return (sp['layout'], sp['hero'], sp['nav'], sp['card'], tuple(sp['order']), sp['seed'], frozenset(sp['inter']), sp['ratio'], sp['head'], sp['foot'])
def dist(a, b):
    return sum(1 for x, y in zip(axes(a), axes(b)) if x != y)

def choose_specs(tp, n=100, base_seed=0):
    rng = random.Random('%s-%d' % (tp, base_seed))
    layouts = (LKEYS * 7)[:n]; rng.shuffle(layouts)
    styles = [(i % 12) for i in range(n)]; rng.shuffle(styles)
    specs = []
    for i in range(n):
        L = layouts[i]
        for attempt in range(60000):
            order = MODS[L][:]; rng.shuffle(order)
            inter = set(rng.sample(INTERS, rng.choice([3, 4])))
            hero = rng.choice(HEROS[L]); nav = rng.choice(NAVS)
            if hero == 'slider': inter.add('slider')
            if nav == 'n3': inter.add('drawer')
            if hero in ('searchc', 'searchl'): inter.add('search')
            sp = dict(layout=L, style=styles[i], hero=hero, nav=nav, card=rng.choice(CARDS), foot=rng.choice(FOOTS),
                      ratio=rng.choice(RATIOS[tp]), head=rng.randrange(5), order=order, inter=inter,
                      seed=(hash(tp) % 1000) * 100000 + i * 97 + attempt, varscheme=rng.randrange(4),
                      hue=rng.choice([0, 0, 25, -25, 50, -50, 90, 140, 200]), font=rng.randrange(3), rd=rng.randrange(3),
                      gap=rng.choice([10, 12, 14, 16, 18, 22]), wd=rng.choice([1100, 1180, 1240, 1320, 1400]), hh=rng.choice([52, 56, 60, 64, 72]),
                      kick=rng.randrange(3))
            cm = rng.choice([1, 2, 2, 2]); ct = rng.choice([3, 3, 4]); cd = rng.choice([4, 5, 6])
            sp['cols'] = (cm, ct, cd)
            sp['seed'] = rng.randrange(10 ** 9)
            if all(dist(sp, o) >= 7 for o in specs):
                specs.append(sp); break
        else:
            raise RuntimeError('cannot satisfy distance for %s %d' % (tp, i))
    return specs

def get_specs(tp):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'specs_%s.json' % tp)
    if os.path.exists(path):
        L = json.load(open(path, encoding='utf-8'))
        for sp in L:
            sp['inter'] = set(sp['inter']); sp['cols'] = tuple(sp['cols'])
        return L
    L = choose_specs(tp, 100)
    D = [dict(sp, inter=sorted(sp['inter']), cols=list(sp['cols'])) for sp in L]
    json.dump(D, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
    return L

def get_rich_specs(tp):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'specs_rich_%s.json' % tp)
    L = json.load(open(path, encoding='utf-8'))
    for sp in L:
        sp['inter'] = set(sp['inter']); sp['cols'] = tuple(sp['cols'])
    return L

def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    os.makedirs(OUT, exist_ok=True)
    for tp in TYPES:
        if only and only != 'all' and tp != only: continue
        specs = choose_specs(tp, 100)
        for i, sp in enumerate(specs[:n], 1):
            S = make_site(tp, i, sp, sp['seed'])
            write_site(S, OUT)
        print(tp, 'done', min(n, len(specs)))

if __name__ == '__main__':
    main()
