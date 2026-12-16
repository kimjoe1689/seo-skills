# -*- coding: utf-8 -*-
"""Single-file landing page for a player / live-streaming app brand (one keyword → one index.html).

Fixed section order: 导航 / Hero / 功能 / 统计 / 更新动态 / 轮播 / 评价（使用场景） / FAQ / CTA / 页脚.
Everything random is drawn from a seeded RNG (brand + --salt), so a rerun gives the same page and two brands
in one batch never share the same layout combination (variant tuple) or SEED.

Random axes: feature columns 3|4, stats style A(cards)|B(gradient bar), 3–5 four-character nav words,
nav position centre|right, favicon on|off, hero image left|right|centre, gradient angle, CTA gradient|white card,
update-feed style, carousel slide count, primary/secondary HEX (generated, not picked from a palette; both keep
white text ≥ 4.5:1), Tailwind THEME name = the Tailwind hue nearest to the primary HEX.

Honesty rules baked in (do not remove):
- no invented user counts, downloads, ratings or star scores: the stats band shows product capabilities;
- the 评价 section shows typical usage scenarios labelled as examples, with A/B/C avatars and role labels,
  never fabricated personal names, and no Review/AggregateRating JSON-LD;
- the update feed carries no back-dated entries (no dates at all);
- no ICP/备案 text, no 正版/官方授权 claims (copy.scan runs on the output).

Usage:
  python landing_page.py --key 品牌词 [--domain www.example.cn] --out out/
  python landing_page.py --keys keys.txt --out out/          # one 品牌词[\\t域名] per line
"""
import argparse
import colorsys
import hashlib
import html
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import write_text  # noqa: E402
from sitekit.copy import scan  # noqa: E402

# ------------------------------------------------------------------ pinyin initial (stdlib: GB2312 level-1 is sorted by pinyin)
_GB_BOUNDS = [(0xB0A1, 'A'), (0xB0C5, 'B'), (0xB2C1, 'C'), (0xB4EE, 'D'), (0xB6EA, 'E'), (0xB7A2, 'F'), (0xB8C1, 'G'),
              (0xB9FE, 'H'), (0xBBF7, 'J'), (0xBFA6, 'K'), (0xC0AC, 'L'), (0xC2E8, 'M'), (0xC4C3, 'N'), (0xC5B6, 'O'),
              (0xC5BE, 'P'), (0xC6DA, 'Q'), (0xC8BB, 'R'), (0xC8F6, 'S'), (0xCBFA, 'T'), (0xCDDA, 'W'), (0xCEF4, 'X'),
              (0xD1B9, 'Y'), (0xD4D1, 'Z'), (0xD7FA, None)]
# level-2 / non-GB2312 characters common in brand words (not pinyin-sorted in GBK)
_PY_EXTRA = {'喵': 'M', '萌': 'M', '嗨': 'H', '咪': 'M', '璇': 'X', '琪': 'Q', '琳': 'L', '璃': 'L', '瑶': 'Y', '玥': 'Y',
             '昊': 'H', '旻': 'M', '晗': 'H', '炫': 'X', '飒': 'S', '芊': 'Q', '菁': 'J', '萱': 'X', '蔻': 'K', '薇': 'W',
             '蕾': 'L', '荔': 'L', '枭': 'X', '麒': 'Q', '麟': 'L', '鹿': 'L', '狸': 'L', '鲸': 'J', '黛': 'D', '睿': 'R'}


def pinyin_initial(ch):
    if ch in _PY_EXTRA:
        return _PY_EXTRA[ch]
    try:
        b = ch.encode('gb2312')
    except UnicodeEncodeError:
        return None
    if len(b) != 2:
        return None
    code = (b[0] << 8) | b[1]
    for (lo, letter), (hi, _) in zip(_GB_BOUNDS, _GB_BOUNDS[1:]):
        if lo <= code < hi:
            return letter
    return None


def logo_text(brand, rng):
    """First Chinese character's pinyin initial (upper) + one random upper-case letter; ASCII-only."""
    first = None
    for ch in brand:
        if '一' <= ch <= '鿿':
            first = pinyin_initial(ch)
            break
    if not first:
        m = re.search(r'[A-Za-z]', brand)
        first = m.group(0).upper() if m else 'V'
    return first + rng.choice('ABCDEFGHJKLMNPQRSTUVWXYZ')


# ------------------------------------------------------------------ colour
def _lum(hexs):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hexs[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _hex(h, s, l):
    r, g, b = colorsys.hls_to_rgb(h % 1, l, s)
    return '%02x%02x%02x' % (round(r * 255), round(g * 255), round(b * 255))


def pick_colors(rng):
    """Random primary/secondary HEX (no '#'); both carry white text at ≥ 4.6:1."""
    while True:
        h = rng.random()
        p = _hex(h, rng.uniform(.55, .85), rng.uniform(.26, .40))
        if contrast(p, 'ffffff') >= 4.6:
            break
    shift = rng.choice([rng.uniform(.06, .14), -rng.uniform(.06, .14), rng.uniform(.42, .58)])
    while True:
        s = _hex(h + shift, rng.uniform(.5, .85), rng.uniform(.24, .38))
        if contrast(s, 'ffffff') >= 4.6:
            return p, s, h
        shift += .01


TW_HUES = [(0, 'red'), (25, 'orange'), (40, 'amber'), (52, 'yellow'), (80, 'lime'), (130, 'green'), (155, 'emerald'),
           (172, 'teal'), (188, 'cyan'), (200, 'sky'), (220, 'blue'), (240, 'indigo'), (260, 'violet'), (275, 'purple'),
           (295, 'fuchsia'), (325, 'pink'), (345, 'rose'), (360, 'red')]


def tw_theme(h):
    deg = (h % 1) * 360
    return min(TW_HUES, key=lambda t: min(abs(t[0] - deg), 360 - abs(t[0] - deg)))[1]


# ------------------------------------------------------------------ copy banks (player / live-streaming app)
NAV = {
    'features': ['开播神器', '播放利器', '核心玩法', '画质引擎', '互动玩法', '直播工具'],
    'stats': ['硬核参数', '性能速览', '画质档位', '能力一览'],
    'updates': ['版本动态', '新版速递', '迭代日志', '更新速报'],
    'gallery': ['精彩瞬间', '画面欣赏', '视觉画廊', '直播现场'],
    'scenes': ['使用体验', '观看场景', '玩法场景', '用户场景'],
    'faq': ['疑难解答', '答疑中心', '使用答疑', '新手指南'],
}
CTA_BTN = ['立即体验', '马上开播', '开始观看', '免费体验', '进入直播间']
HERO_TAG = ['新一代直播与播放体验', '为直播和追剧打造的播放器', '开播、看播、回放，一个应用搞定', '轻量、流畅、低延迟的播放体验', '主播和观众都顺手的直播应用', '直播、回放、投屏一站式']
HERO_H = ['{b}，让每一场直播都清晰流畅', '用{b}，开播和看播都更简单', '{b}：低延迟直播，高清好画质', '在{b}，随时开播，随地观看', '{b}，把直播间装进口袋', '弱网也流畅，{b}陪你看完整场', '{b}：开播一键起，互动零距离', '想看就看，想播就播，都在{b}']
HERO_P = ['{b}把直播间、点播播放器和回放放在同一个应用里：手机一键开播，观众用浏览器或 App 即可进入，弹幕、连麦和礼物互动都在同一块屏幕上完成。',
          '从开播推流到观众端解码，{b}针对弱网做了自适应码率和断点续播，地铁、宿舍、出差路上都能稳定观看。',
          '{b}支持多档清晰度切换、倍速、小窗和投屏，主播端提供美颜、场景切换和直播回放管理，适合个人主播和兴趣社群。',
          '在{b}里，关注的主播开播会第一时间提醒你；错过了也没关系，回放和精彩片段都留在主播主页。',
          '{b}的播放器只做一件事：让画面尽快出来、尽量不卡。首帧加载、码率切换和断点续播都围绕这一点优化。']
DESC = ['高清低延迟的直播与视频播放平台', '一站式开播看播与回放应用', '流畅好用的直播播放器与互动社区', '多端同步的直播与点播播放工具', '低延迟直播与高清回放播放器', '手机开播与弹幕互动直播应用', '支持投屏小窗的高清直播播放器']
FEATURES = [
    ('fa-bolt', '低延迟开播', '手机端一键推流，开播准备时间短，观众进入直播间后很快就能看到画面。'),
    ('fa-signal', '自适应码率', '根据网络状况自动切换清晰度，弱网下优先保证不卡顿，网络恢复后再回到高清。'),
    ('fa-comments', '弹幕互动', '弹幕、点赞和礼物特效同屏显示，可按需调整弹幕密度和透明度，不遮挡主画面。'),
    ('fa-users', '连麦同框', '主播可邀请观众或其他主播连麦，画面自动分屏，适合访谈、教学和双人直播。'),
    ('fa-sliders', '多档画质', '提供流畅、标清、高清、超清等档位，观众可手动选择，也可交给自动模式。'),
    ('fa-gauge-high', '倍速与续播', '点播和回放支持 0.5–2 倍速，退出后再次打开会从上次的位置继续播放。'),
    ('fa-tv', '投屏与小窗', '支持投屏到电视，也可切到悬浮小窗，一边聊天一边看直播。'),
    ('fa-clock-rotate-left', '直播回放', '直播结束后自动生成回放，主播可剪出精彩片段，错过的观众随时补看。'),
    ('fa-wand-magic-sparkles', '美颜与滤镜', '主播端内置美颜、滤镜和背景虚化，参数可保存为常用方案。'),
    ('fa-shield-halved', '房间管理', '支持房管、关键词屏蔽和禁言，主播可以把直播间秩序交给管理员协助维护。'),
    ('fa-mobile-screen', '多端同步', '手机、平板和电脑浏览器共用一个账号，关注列表和观看记录自动同步。'),
    ('fa-bell', '开播提醒', '关注的主播开播时推送提醒，提醒方式和免打扰时段都可以自己设置。'),
]
STATS = [('4', '档', '清晰度可切换'), ('0.5–2', '×', '倍速播放'), ('3', '端', '手机 · 平板 · 电脑'), ('1', '键', '手机开播'),
         ('24', 'h', '回放随时补看'), ('6', '种', '互动方式')]
UPDATES = [('画质', '新增超清档位，自动模式在网络稳定时会优先切到更高清晰度。'),
           ('互动', '弹幕支持按关键词过滤，并可设置弹幕区域只占屏幕上半部分。'),
           ('开播', '主播端新增场景切换，开播中可以在摄像头、屏幕共享和图片之间切换。'),
           ('播放', '回放页新增章节标记，主播打点后观众可以直接跳到对应片段。'),
           ('体验', '优化弱网下的首帧加载，进入直播间后画面出现得更快。'),
           ('管理', '房管可以批量处理举报，处理记录在后台保留，方便主播回看。')]
SCENES = [('通勤路上', '地铁信号时好时坏，打开自适应画质后基本不卡，下车前把直播切到小窗继续听。'),
          ('宿舍追直播', '晚上和室友一起投屏看比赛直播，弹幕开半屏，画面不被挡住。'),
          ('新手主播', '第一次开播只用了手机，美颜方案存好以后，每次开播点一下就能用。'),
          ('兴趣社群', '读书会每周固定直播，结束后把回放剪成片段发群里，没赶上的人也能补。'),
          ('出差酒店', '酒店 Wi-Fi 一般，切到标清后整场直播都没断，回家再看高清回放。'),
          ('线上教学', '连麦让学生上来提问，分屏显示两个人的画面，讲解和答疑都在一个直播间完成。')]
FAQ = [('fa-circle-question', '{b}需要付费才能看直播吗？', '下载和注册{b}不收费，大部分直播间可以直接观看；个别主播设置的付费内容会在进入前明确提示。'),
       ('fa-wifi', '网络不好时看直播会卡吗？', '{b}默认开启自适应码率，网络变差时会自动降到较低清晰度保证流畅，网络恢复后再自动回到高清。'),
       ('fa-video', '怎样在{b}开始第一场直播？', '在 App 里点击“开播”，选择直播分类、填写标题并允许摄像头和麦克风权限后即可开始，首次开播会有简短引导。'),
       ('fa-laptop', '电脑上可以用{b}吗？', '可以。电脑浏览器打开官网即可观看直播和回放，登录同一账号后关注列表和观看记录会同步。'),
       ('fa-rotate', '错过的直播还能看吗？', '主播开启回放后，直播结束会自动生成回放，在主播主页的回放列表里就能找到。'),
       ('fa-user-shield', '遇到不良内容怎么处理？', '直播间右上角可以一键举报，平台和房管会处理；你也可以屏蔽关键词或拉黑对应用户。')]
CTA_H = ['现在就打开{b}，开始你的第一场直播', '和{b}一起，把精彩实时分享出去', '下载{b}，看播开播都更轻松', '{b}已经准备好，就差你的第一场直播', '打开{b}，今晚的直播不再错过']
UPDATE_STYLES = ['timeline', 'chips', 'list']
GRAD_ANGLES = [90, 120, 135, 150, 45, 210, 225, 315]


def _rand_letters(rng, n=4):
    return ''.join(rng.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(n))


def _seed_rng(brand, salt=''):
    return random.Random(int(hashlib.sha256(('landing|%s|%s' % (brand, salt)).encode()).hexdigest()[:16], 16))


def plan(brand, salt=''):
    rng = _seed_rng(brand, salt)
    p, s, h = pick_colors(rng)
    nav_secs = ['features', 'stats', 'updates', 'gallery', 'scenes', 'faq']
    picked = sorted(rng.sample(nav_secs, rng.randint(3, 5)), key=nav_secs.index)
    cols = rng.choice([3, 4])
    return dict(
        brand=brand, seed='%08x' % rng.getrandbits(32), primary=p, secondary=s, theme=tw_theme(h),
        logo=logo_text(brand, rng), cols=cols, n_feat=cols * 2 if cols == 3 else 4 * rng.choice([1, 2]),
        stats=rng.choice('AB'), nav=[(sec, rng.choice(NAV[sec])) for sec in picked], nav_pos=rng.choice(['center', 'right']),
        favicon=rng.random() < .5, hero=rng.choice(['left', 'right', 'center']), angle=rng.choice(GRAD_ANGLES),
        cta=rng.choice(['gradient', 'card']), updates=rng.choice(UPDATE_STYLES), slides=rng.randint(3, 5),
        hero_letters=_rand_letters(rng), rng_state=rng.getstate())


def variant_key(pl):
    return (pl['cols'], pl['stats'], pl['nav_pos'], pl['favicon'], pl['hero'], pl['cta'], pl['updates'])


# ------------------------------------------------------------------ render
def render(pl, domain=None, year=2026, used=None):
    """used: dict shared across a batch so headline/description/CTA phrasings spread evenly instead of repeating."""
    rng = random.Random()
    rng.setstate(pl['rng_state'])
    used = {} if used is None else used

    def pick(bank):
        low = min(used.get(x, 0) for x in bank)
        x = rng.choice([y for y in bank if used.get(y, 0) == low])
        used[x] = used.get(x, 0) + 1
        return x
    b, T, P, S, SEED, L = pl['brand'], pl['theme'], pl['primary'], pl['secondary'], pl['seed'], pl['logo']
    e = lambda x: html.escape(x, quote=False)  # noqa: E731  (Chinese stays as-is, only < > & are escaped)
    a = lambda x: html.escape(x, quote=True)  # noqa: E731
    fb = lambda t: t.format(b=b)  # noqa: E731
    grad = 'linear-gradient(%ddeg,#%s,#%s)' % (pl['angle'], P, S)
    title = '%s - %s - %s官方网站' % (b, pick(DESC), b)
    desc = '%s是一款集直播、点播播放和回放于一体的应用，支持低延迟开播、自适应画质、弹幕连麦互动和多端同步，手机和电脑都能使用。' % b
    kw = ','.join([b, '%s直播' % b, '%s播放器' % b, '%s官网' % b, '直播平台', '高清直播', '直播回放', '手机开播', '弹幕互动'])
    btn1, btn2 = rng.sample(CTA_BTN, 2)
    logo_img = 'https://placehold.co/48x48/%s/white?text=%s' % (P, L)
    foot_img = 'https://placehold.co/40x40/%s/white?text=%s' % (P, L)
    hero_img = 'https://picsum.photos/seed/%s-%s-%s/800/450' % (b, T, pl['hero_letters'])
    feats = rng.sample(FEATURES, pl['n_feat'])
    stats = rng.sample(STATS, 4)
    ups = rng.sample(UPDATES, 4)
    scenes = rng.sample(SCENES, 3)
    faqs = [(i, fb(q), fb(x)) for i, q, x in rng.sample(FAQ, 4)]
    slides = [('https://picsum.photos/seed/%s-%s-%s/1200/520' % (b, T, _rand_letters(rng)), t)
              for t in rng.sample(['直播间画面', '连麦分屏', '弹幕互动', '投屏观看', '回放片段', '开播准备', '小窗播放'], pl['slides'])]
    nav_label = dict(pl['nav'])
    sec_id = {k: '%s-%s' % (k, SEED[:4]) for k in NAV}

    def heading(sec, default):
        return nav_label.get(sec, default)

    ld = [{'@context': 'https://schema.org', '@type': 'WebSite', 'name': b, **({'url': 'https://%s/' % domain} if domain else {})},
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
              {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': x}} for _, q, x in faqs]}]

    o = []
    w = o.append
    w('<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8">\n'
      '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n')
    w('<meta http-equiv="Cache-Control" content="no-transform" />\n<meta http-equiv="Cache-Control" content="no-siteapp" />\n')
    w('<title>%s</title>\n<meta name="description" content="%s">\n<meta name="keywords" content="%s">\n' % (e(title), a(desc), a(kw)))
    if domain:
        w('<link rel="canonical" href="https://%s/">\n' % a(domain))
    w('<meta name="x-variant" content="%s">\n' % SEED)
    w('<style id="v-%s">:root{--v-seed:%s;--v-theme:%s;--my-primary:#%s;--my-secondary:#%s;--my-grad:%s;}</style>\n' % (SEED, SEED, T, P, S, grad))
    if pl['favicon']:
        w('<link rel="icon" href="%s">\n' % logo_img)
    w('<script src="https://cdn.tailwindcss.com"></script>\n'
      '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">\n')
    w('<style>\nhtml{scroll-behavior:smooth}\n.btn-p{background-color:var(--my-primary);color:#fff}\n.btn-p:hover{filter:brightness(1.1)}\n'
      '.btn-o{border:2px solid var(--my-primary);color:var(--my-primary);background:#fff}\n.txt-p{color:var(--my-primary)}\n'
      '.bg-grad{background:var(--my-grad)}\n.ic{background-color:#%s1a;color:var(--my-primary)}\n'
      '#nav-%s.scrolled{background-color:rgba(255,255,255,.88);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}\n'
      '.slide{transition:opacity .6s ease}\n</style>\n' % (P, SEED))
    for d in ld:
        w('<script type="application/ld+json">%s</script>\n' % json.dumps(d, ensure_ascii=False))
    w('</head>\n<body data-variant="%s" class="bg-white text-gray-900 antialiased selection:bg-%s-200 selection:text-%s-900">\n' % (SEED, T, T))

    # nav
    pos = 'mx-auto' if pl['nav_pos'] == 'center' else 'ml-auto'
    links = ''.join('<a href="#%s" class="text-gray-800 hover:text-gray-950 font-medium">%s</a>' % (sec_id[k], e(v)) for k, v in pl['nav'])
    mlinks = ''.join('<a href="#%s" class="block py-2 text-gray-900">%s</a>' % (sec_id[k], e(v)) for k, v in pl['nav'])
    w('<header id="nav-%s" class="fixed top-0 inset-x-0 z-50 bg-transparent transition-colors">\n'
      '<nav class="max-w-7xl mx-auto px-5 h-16 flex items-center gap-6" aria-label="主导航">\n'
      '<a href="#top" class="flex items-center gap-2 shrink-0"><img src="%s" width="40" height="40" alt="%s" class="rounded-lg">'
      '<span class="text-xl font-bold text-gray-900">%s</span></a>\n'
      '<div class="hidden md:flex items-center gap-7 %s">%s</div>\n'
      '<a href="#cta-%s" class="hidden md:inline-flex %s btn-p px-5 py-2 rounded-full font-semibold">%s</a>\n'
      '<button id="mb-%s" class="md:hidden ml-auto text-gray-900 text-2xl" aria-label="打开菜单" aria-expanded="false"><i class="fa-solid fa-bars"></i></button>\n'
      '</nav>\n<div id="mm-%s" class="md:hidden hidden px-5 pb-4 bg-white">%s<a href="#cta-%s" class="mt-2 block text-center btn-p px-5 py-2 rounded-full font-semibold">%s</a></div>\n'
      '</header>\n' % (SEED, logo_img, a(b + ' Logo'), e(b), pos, links, SEED, '' if pos == 'ml-auto' else 'ml-0', e(btn1),
                       SEED, SEED, mlinks, SEED, e(btn1)))

    # hero
    img = ('<img src="%s" alt="%s直播画面" width="800" height="450" class="w-full rounded-2xl shadow-2xl object-cover aspect-video">'
           % (hero_img, a(b)))
    text = ('<p class="inline-flex items-center gap-2 text-sm font-semibold txt-p"><i class="fa-solid fa-tower-broadcast"></i>%s</p>'
            '<h1 class="mt-4 text-4xl md:text-5xl font-extrabold leading-tight text-gray-900">%s</h1>'
            '<p class="mt-5 text-lg leading-8 text-gray-700">%s</p>'
            '<div class="mt-8 flex flex-wrap gap-4 %s"><a href="#cta-%s" class="btn-p px-7 py-3 rounded-full font-semibold shadow-lg">%s</a>'
            '<a href="#%s" class="btn-o px-7 py-3 rounded-full font-semibold">%s</a></div>'
            % (e(pick(HERO_TAG)), e(fb(pick(HERO_H))), e(fb(pick(HERO_P))),
               'justify-center' if pl['hero'] == 'center' else '', SEED, e(btn1), sec_id['features'], e(btn2)))
    if pl['hero'] == 'center':
        inner = '<div class="max-w-3xl mx-auto text-center">%s</div><div class="mt-12 max-w-4xl mx-auto">%s</div>' % (text, img)
    else:
        first, second = (img, text) if pl['hero'] == 'left' else (text, img)
        inner = '<div class="grid md:grid-cols-2 gap-12 items-center"><div>%s</div><div>%s</div></div>' % (first, second)
    w('<main id="top">\n<section class="bg-%s-50 pt-32 pb-20 px-5"><div class="max-w-7xl mx-auto">%s</div></section>\n' % (T, inner))

    # features
    cols = 'lg:grid-cols-3' if pl['cols'] == 3 else 'lg:grid-cols-4'
    cards = ''.join('<div class="p-6 rounded-2xl border border-gray-100 bg-white hover:shadow-xl transition">'
                    '<div class="w-12 h-12 rounded-xl ic flex items-center justify-center text-xl"><i class="fa-solid %s"></i></div>'
                    '<h3 class="mt-4 text-lg font-bold text-gray-900">%s</h3><p class="mt-2 text-gray-600 leading-7">%s</p></div>'
                    % (i, e(t), e(d)) for i, t, d in feats)
    w('<section id="%s" class="py-20 px-5"><div class="max-w-7xl mx-auto"><h2 class="text-3xl font-bold text-center text-gray-900">%s</h2>'
      '<p class="mt-3 text-center text-gray-600">%s把开播、看播和回放需要的功能做在同一个应用里</p>'
      '<div class="mt-12 grid sm:grid-cols-2 %s gap-6">%s</div></div></section>\n'
      % (sec_id['features'], e(heading('features', '核心功能')), e(b), cols, cards))

    # stats
    if pl['stats'] == 'A':
        items = ''.join('<div class="p-8 rounded-2xl bg-white shadow-md text-center"><div class="text-4xl font-extrabold txt-p">%s<span class="text-2xl">%s</span></div>'
                        '<div class="mt-2 text-gray-700">%s</div></div>' % (e(n), e(u), e(t)) for n, u, t in stats)
        w('<section id="%s" class="py-16 px-5 bg-gray-50"><div class="max-w-6xl mx-auto"><h2 class="text-3xl font-bold text-center text-gray-900">%s</h2>'
          '<div class="mt-10 grid grid-cols-2 md:grid-cols-4 gap-6">%s</div></div></section>\n' % (sec_id['stats'], e(heading('stats', '能力一览')), items))
    else:
        items = ''.join('<div class="text-center"><div class="text-4xl font-extrabold text-white">%s<span class="text-2xl">%s</span></div>'
                        '<div class="mt-2 text-white/90">%s</div></div>' % (e(n), e(u), e(t)) for n, u, t in stats)
        w('<section id="%s" class="py-16 px-5"><div class="max-w-6xl mx-auto rounded-3xl bg-grad px-8 py-12"><h2 class="text-3xl font-bold text-center text-white">%s</h2>'
          '<div class="mt-10 grid grid-cols-2 md:grid-cols-4 gap-8">%s</div></div></section>\n' % (sec_id['stats'], e(heading('stats', '能力一览')), items))

    # updates (no dates: nothing back-dated)
    if pl['updates'] == 'timeline':
        body = '<ol class="mt-10 relative border-l-2 border-gray-200 ml-3 space-y-8">%s</ol>' % ''.join(
            '<li class="pl-8 relative"><span class="absolute -left-[11px] top-1 w-5 h-5 rounded-full btn-p"></span>'
            '<span class="text-sm font-semibold txt-p">%s</span><p class="mt-1 text-gray-700 leading-7">%s</p></li>' % (e(t), e(d)) for t, d in ups)
    elif pl['updates'] == 'chips':
        body = '<div class="mt-10 grid md:grid-cols-2 gap-5">%s</div>' % ''.join(
            '<div class="flex gap-4 p-5 rounded-2xl bg-white border border-gray-100"><span class="shrink-0 h-8 px-3 rounded-full btn-p text-sm font-semibold flex items-center">%s</span>'
            '<p class="text-gray-700 leading-7">%s</p></div>' % (e(t), e(d)) for t, d in ups)
    else:
        body = '<ul class="mt-10 divide-y divide-gray-200 bg-white rounded-2xl">%s</ul>' % ''.join(
            '<li class="p-5 flex gap-4"><i class="fa-solid fa-circle-check txt-p mt-1"></i><p class="text-gray-700 leading-7"><b class="text-gray-900">%s：</b>%s</p></li>'
            % (e(t), e(d)) for t, d in ups)
    w('<section id="%s" class="py-20 px-5 bg-%s-50"><div class="max-w-4xl mx-auto"><h2 class="text-3xl font-bold text-center text-gray-900">%s</h2>%s</div></section>\n'
      % (sec_id['updates'], T, e(heading('updates', '更新动态')), body))

    # carousel
    sl = ''.join('<figure class="slide absolute inset-0 %s" data-i="%d"><img src="%s" alt="%s%s" width="1200" height="520" class="w-full h-full object-cover" loading="lazy">'
                 '<figcaption class="absolute left-4 bottom-4 px-3 py-1 rounded-full bg-black/60 text-white text-sm">%s</figcaption></figure>'
                 % ('opacity-100' if i == 0 else 'opacity-0', i, u, a(b), a(t), e(t)) for i, (u, t) in enumerate(slides))
    dots = ''.join('<button class="dot w-2.5 h-2.5 rounded-full %s" data-i="%d" aria-label="第%d张"></button>' % ('btn-p' if i == 0 else 'bg-gray-300', i, i + 1)
                   for i in range(len(slides)))
    w('<section id="%s" class="py-20 px-5"><div class="max-w-6xl mx-auto"><h2 class="text-3xl font-bold text-center text-gray-900">%s</h2>'
      '<div id="car-%s" class="mt-10 relative rounded-3xl overflow-hidden aspect-[12/5] bg-gray-100">%s'
      '<button class="prev absolute left-3 top-1/2 -translate-y-1/2 w-10 h-10 rounded-full bg-white/90 text-gray-900" aria-label="上一张"><i class="fa-solid fa-chevron-left"></i></button>'
      '<button class="next absolute right-3 top-1/2 -translate-y-1/2 w-10 h-10 rounded-full bg-white/90 text-gray-900" aria-label="下一张"><i class="fa-solid fa-chevron-right"></i></button>'
      '</div><div class="mt-4 flex justify-center gap-2">%s</div></div></section>\n' % (sec_id['gallery'], e(heading('gallery', '精彩瞬间')), SEED, sl, dots))

    # scenes (in place of testimonials: labelled examples, no names, no stars, no Review schema)
    cards = ''.join('<div class="p-7 rounded-2xl bg-white shadow-md"><div class="flex items-center gap-3">'
                    '<img src="https://placehold.co/80x80/%s/white?text=%s" width="48" height="48" alt="场景%s" class="rounded-full">'
                    '<div class="font-bold text-gray-900">%s</div></div><p class="mt-4 text-gray-700 leading-7">%s</p></div>'
                    % (P, ch, ch, e(t), e(d)) for ch, (t, d) in zip('ABC', scenes))
    w('<section id="%s" class="py-20 px-5 bg-gray-50"><div class="max-w-6xl mx-auto"><h2 class="text-3xl font-bold text-center text-gray-900">%s</h2>'
      '<p class="mt-3 text-center text-gray-600">%s的几种典型使用场景（示例）</p><div class="mt-12 grid md:grid-cols-3 gap-6">%s</div></div></section>\n'
      % (sec_id['scenes'], e(heading('scenes', '使用场景')), e(b), cards))

    # faq
    cards = ''.join('<div class="p-6 rounded-2xl border border-gray-100 bg-white flex gap-4"><div class="w-11 h-11 shrink-0 rounded-xl ic flex items-center justify-center">'
                    '<i class="fa-solid %s"></i></div><div><h3 class="font-bold text-gray-900">%s</h3><p class="mt-2 text-gray-600 leading-7">%s</p></div></div>'
                    % (i, e(q), e(x)) for i, q, x in faqs)
    w('<section id="%s" class="py-20 px-5"><div class="max-w-5xl mx-auto"><h2 class="text-3xl font-bold text-center text-gray-900">%s</h2>'
      '<div class="mt-12 grid md:grid-cols-2 gap-6">%s</div></div></section>\n' % (sec_id['faq'], e(heading('faq', '常见问题')), cards))

    # cta
    h = e(fb(pick(CTA_H)))
    if pl['cta'] == 'gradient':
        w('<section id="cta-%s" class="py-20 px-5"><div class="max-w-5xl mx-auto rounded-3xl bg-grad p-12 text-center">'
          '<h2 class="text-3xl md:text-4xl font-extrabold text-white">%s</h2><p class="mt-4 text-white/90">支持手机、平板和电脑浏览器</p>'
          '<a href="#top" class="mt-8 inline-block bg-white text-gray-900 px-8 py-3 rounded-full font-bold">%s</a></div></section>\n' % (SEED, h, e(btn1)))
    else:
        w('<section id="cta-%s" class="py-20 px-5 bg-grad"><div class="max-w-4xl mx-auto rounded-3xl bg-white p-12 text-center shadow-2xl">'
          '<h2 class="text-3xl md:text-4xl font-extrabold text-gray-900">%s</h2><p class="mt-4 text-gray-600">支持手机、平板和电脑浏览器</p>'
          '<a href="#top" class="mt-8 inline-block btn-p px-8 py-3 rounded-full font-bold">%s</a></div></section>\n' % (SEED, h, e(btn1)))
    w('</main>\n')

    # footer (no ICP / 备案 text)
    w('<footer class="bg-gray-900 text-gray-300 py-10 px-5"><div class="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">'
      '<div class="flex items-center gap-3"><img src="%s" width="40" height="40" alt="%s" class="rounded-lg"><span class="text-white font-bold text-lg">%s</span></div>'
      '<p class="text-sm">© %d %s 版权所有</p></div></footer>\n' % (foot_img, a(b + ' Logo'), e(b), year, e(b)))

    w('<script>\n(function(){var n=document.getElementById("nav-%s"),b=document.getElementById("mb-%s"),m=document.getElementById("mm-%s");'
      'function s(){n.classList.toggle("scrolled",window.scrollY>40)}window.addEventListener("scroll",s,{passive:true});s();'
      'b.addEventListener("click",function(){var o=m.classList.toggle("hidden");b.setAttribute("aria-expanded",o?"false":"true")});'
      'm.querySelectorAll("a").forEach(function(a){a.addEventListener("click",function(){m.classList.add("hidden");b.setAttribute("aria-expanded","false")})});'
      'var c=document.getElementById("car-%s"),sl=c.querySelectorAll(".slide"),d=document.querySelectorAll("#%s .dot"),i=0,t;'
      'function go(k){i=(k+sl.length)%%sl.length;sl.forEach(function(e,j){e.classList.toggle("opacity-100",j===i);e.classList.toggle("opacity-0",j!==i)});'
      'd.forEach(function(e,j){e.classList.toggle("btn-p",j===i);e.classList.toggle("bg-gray-300",j!==i)})}'
      'function auto(){clearInterval(t);t=setInterval(function(){go(i+1)},4500)}'
      'c.querySelector(".prev").addEventListener("click",function(){go(i-1);auto()});c.querySelector(".next").addEventListener("click",function(){go(i+1);auto()});'
      'd.forEach(function(e){e.addEventListener("click",function(){go(+e.dataset.i);auto()})});auto();})();\n</script>\n'
      % (SEED, SEED, SEED, SEED, sec_id['gallery']))
    w('</body>\n</html>\n')
    page = ''.join(o)
    hits = scan(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', ' ', page, flags=re.S)))
    if hits:
        raise SystemExit('%s 文案命中黑名单: %s' % (b, hits[:3]))
    return page, title


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--key', help='品牌词')
    g.add_argument('--keys', help='每行 品牌词[\\t域名]')
    ap.add_argument('--domain', help='规范主机，如 www.example.cn（给了才写 canonical / WebSite.url）')
    ap.add_argument('--out', required=True, help='输出目录；每个品牌一个子目录 <域名或品牌>/index.html')
    ap.add_argument('--salt', default='', help='换一套随机组合时改它')
    ap.add_argument('--year', type=int, default=2026)
    args = ap.parse_args()
    rows = [(args.key.strip(), args.domain)] if args.key else []
    if args.keys:
        for line in Path(args.keys).read_text(encoding='utf-8-sig').splitlines():
            if line.strip() and not line.startswith('#'):
                parts = line.strip().split('\t')
                rows.append((parts[0].strip(), parts[1].strip() if len(parts) > 1 else None))
    out = Path(args.out)
    used_v, used_seed, report, used_copy = {}, set(), [], {}
    for brand, dom in rows:
        k = 0
        while True:  # re-roll until layout combination and SEED are unique within the batch
            pl = plan(brand, args.salt + ('#%d' % k if k else ''))
            if variant_key(pl) not in used_v and pl['seed'] not in used_seed:
                break
            k += 1
            if k > 200:
                break
        used_v[variant_key(pl)] = brand
        used_seed.add(pl['seed'])
        page, title = render(pl, dom, args.year, used_copy)
        slug = dom or ('lp-' + hashlib.sha1(brand.encode()).hexdigest()[:8])
        write_text(out / slug / 'index.html', page)
        info = {k2: v for k2, v in pl.items() if k2 != 'rng_state'}
        info.update(slug=slug, title=title)
        report.append(info)
        print('OK  %-22s %s  THEME=%s #%s/#%s logo=%s hero=%s cols=%d stats=%s nav=%s' % (
            slug, pl['seed'], pl['theme'], pl['primary'], pl['secondary'], pl['logo'], pl['hero'], pl['cols'], pl['stats'],
            '/'.join(v for _, v in pl['nav'])))
    write_text(out / 'landing_plan.json', json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
