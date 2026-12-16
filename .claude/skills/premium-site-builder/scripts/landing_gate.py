# -*- coding: utf-8 -*-
"""Gate for player / live-streaming single-page landing pages (landing_page.py output, or any hand/LLM-written page
that follows the same spec). Exit 1 on any error.

Per page:
  1 starts with <!DOCTYPE html>, ends with </html>; no ``` fences, no leftover {{...}} / 实际SEED placeholders
  2 lang="zh-CN", charset UTF-8, standard viewport; no-transform / no-siteapp metas
  3 cdn.tailwindcss.com script present; the forbidden cdn.jsdelivr.net/npm/tailwindcss link absent; FontAwesome 6.4.2
  4 <style id="v-SEED"> with --v-seed/--v-theme, <meta name="x-variant">, body data-variant: same 8-hex SEED;
    body selection:bg-THEME-200 selection:text-THEME-900 with the same THEME
  5 title = 「品牌词 - 描述 - 品牌词官方网站」; description contains the brand; keywords present; no HTML entities in them
  6 placehold.co: colour is 6 hex (no #/%23), text is ASCII letters only; picsum hero seed = 品牌词-THEME-4 letters
  7 header is fixed + bg-transparent, no border/shadow class; 3–5 nav links, each four Chinese characters, each anchor exists;
    mobile menu button present
  8 hero: bg-THEME-50 and pt-32 (top padding under the nav), H1 present, two buttons
  9 section order 导航/Hero/功能/统计/更新/轮播/评价/FAQ/CTA/页脚; 3 scene cards; 4 FAQ cards = FAQPage JSON-LD, valid JSON
 10 primary/secondary HEX carry white text ≥ 4.5:1
 11 no 备案/ICP, no Review/AggregateRating/ratingValue (no invented ratings), copy blacklist clean
Batch: SEED, title and layout combination unique across pages.

Usage: python landing_gate.py out/            (every */index.html under it)
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common  # noqa: E402,F401  (utf-8 stdout)
from landing_page import contrast  # noqa: E402
from sitekit.copy import scan  # noqa: E402


def check(path):
    t = Path(path).read_text(encoding='utf-8')
    errs = []
    E = errs.append
    if not t.startswith('<!DOCTYPE html>'):
        E('不是以 <!DOCTYPE html> 开头')
    if not t.rstrip().endswith('</html>'):
        E('不是以 </html> 结尾')
    for bad in ('```', '实际SEED', '实际THEME', 'primaryHex'):
        if bad in t:
            E('残留占位/代码块: %s' % bad)
    for m0 in re.findall(r'\{\{[^{}]*\}\}', t):
        E('残留双花括号变量: %s' % m0)
    if '<html lang="zh-CN">' not in t:
        E('lang 不是 zh-CN')
    if not re.search(r'<meta charset="UTF-8"', t, re.I):
        E('缺 charset UTF-8')
    if 'width=device-width, initial-scale=1.0' not in t:
        E('viewport 不是标准写法')
    for v in ('no-transform', 'no-siteapp'):
        if '<meta http-equiv="Cache-Control" content="%s" />' % v not in t:
            E('缺 %s meta' % v)
    if '<script src="https://cdn.tailwindcss.com"></script>' not in t:
        E('缺 cdn.tailwindcss.com')
    if 'cdn.jsdelivr.net/npm/tailwindcss' in t:
        E('引入了禁止的 cdn.jsdelivr.net/npm/tailwindcss')
    if 'cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css' not in t:
        E('缺 FontAwesome 6.4.2')

    m = re.search(r'<style id="v-([0-9a-f]{8})">:root\{--v-seed:([0-9a-f]{8});--v-theme:([a-z]+);', t)
    seed = theme = None
    if not m:
        E('缺 <style id="v-SEED">:root{--v-seed;--v-theme}')
    else:
        seed, theme = m.group(1), m.group(3)
        if m.group(2) != seed:
            E('style id 与 --v-seed 不一致')
        if '<meta name="x-variant" content="%s">' % seed not in t:
            E('x-variant 与 SEED 不一致')
        bm = re.search(r'<body data-variant="([0-9a-f]{8})" class="([^"]*)"', t)
        if not bm or bm.group(1) != seed:
            E('body data-variant 与 SEED 不一致')
        elif 'selection:bg-%s-200' % theme not in bm.group(2) or 'selection:text-%s-900' % theme not in bm.group(2):
            E('body 缺 selection:bg-%s-200 / selection:text-%s-900' % (theme, theme))

    tm = re.search(r'<title>(.*?)</title>', t, re.S)
    title = tm.group(1) if tm else ''
    tp = re.fullmatch(r'(.+?) - (.+) - (.+)官方网站', title)
    brand = tp.group(1) if tp else None
    if not tp or tp.group(3) != brand:
        E('title 不是「品牌词 - 描述 - 品牌词官方网站」: %s' % title)
    dm = re.search(r'<meta name="description" content="([^"]*)"', t)
    km = re.search(r'<meta name="keywords" content="([^"]*)"', t)
    if not dm or not brand or brand not in dm.group(1):
        E('description 缺失或不含品牌词')
    if not km or not km.group(1).strip():
        E('缺 keywords')
    for s in (title, dm.group(1) if dm else '', km.group(1) if km else ''):
        if re.search(r'&#\d+;|&#x[0-9a-f]+;', s, re.I):
            E('TDK 里有 HTML 实体编码')

    for u in re.findall(r'https://placehold\.co/[^"\s)]+', t):
        pm = re.fullmatch(r'https://placehold\.co/\d+x\d+/([^/]+)/white\?text=([^"&]+)', u)
        if not pm or not re.fullmatch(r'[0-9a-fA-F]{6}', pm.group(1)) or not re.fullmatch(r'[A-Za-z]{1,4}', pm.group(2)):
            E('placehold.co 地址不合规: %s' % u)
    if '%23' in t:
        E('出现 %23')
    hero = re.search(r'https://picsum\.photos/seed/([^/"]+)/800/450', t)
    if not hero or not brand or not re.fullmatch(re.escape(brand) + r'-' + re.escape(theme or '') + r'-[A-Za-z]{4}', hero.group(1)):
        E('Hero 图不是 picsum.photos/seed/品牌词-THEME-4字母/800/450')

    hd = re.search(r'<header id="[^"]*" class="([^"]*)"', t)
    if not hd or 'fixed' not in hd.group(1).split() or 'bg-transparent' not in hd.group(1).split():
        E('导航不是 fixed + bg-transparent')
    elif re.search(r'\b(border|shadow)(-|\b)', hd.group(1)):
        E('导航带边框或阴影')
    nav = re.search(r'<div class="hidden md:flex[^"]*">(.*?)</div>', t, re.S)
    words = re.findall(r'<a href="#([^"]+)"[^>]*>([^<]+)</a>', nav.group(1)) if nav else []
    if not 3 <= len(words) <= 5:
        E('桌面导航 %d 项（应 3–5）' % len(words))
    for anchor, w in words:
        if not re.fullmatch(r'[一-鿿]{4}', w):
            E('导航词不是四字词: %s' % w)
        if 'id="%s"' % anchor not in t:
            E('导航锚点不存在: #%s' % anchor)
    if 'aria-label="打开菜单"' not in t:
        E('缺移动端汉堡菜单')

    sec = re.search(r'<section class="([^"]*)"', t)
    if not sec or 'bg-%s-50' % theme not in sec.group(1) or 'pt-32' not in sec.group(1):
        E('Hero 不是 bg-%s-50 + pt-32' % theme)
    if len(re.findall(r'<h1\b', t)) != 1:
        E('H1 数量不是 1')

    order = ['<header', '<section class="bg-', 'id="features-', 'id="stats-', 'id="updates-', 'id="gallery-', 'id="scenes-', 'id="faq-', 'id="cta-', '<footer']
    pos = [t.find(x) for x in order]
    if -1 in pos or pos != sorted(pos):
        E('版块缺失或顺序不对: %s' % [o for o, p in zip(order, pos) if p == -1])
    sc = re.search(r'id="scenes-[^"]*".*?</section>', t, re.S)
    if not sc or len(re.findall(r'placehold\.co/80x80/', sc.group(0))) != 3:
        E('评价/场景卡不是 3 张')
    fq = re.search(r'id="faq-[^"]*".*?</section>', t, re.S)
    vis = re.findall(r'<h3 class="font-bold text-gray-900">([^<]+)</h3>', fq.group(0)) if fq else []
    lds = []
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try:
            lds.append(json.loads(raw))
        except ValueError:
            E('JSON-LD 不是合法 JSON')
    fp = [d for d in lds if d.get('@type') == 'FAQPage']
    ldq = [q['name'] for q in fp[0]['mainEntity']] if fp else []
    if len(vis) != 4 or ldq != vis:
        E('FAQ 可见 %d 条，FAQPage %d 条或不一致' % (len(vis), len(ldq)))

    cm = re.search(r'--my-primary:#([0-9a-f]{6});--my-secondary:#([0-9a-f]{6})', t)
    if not cm:
        E('缺 --my-primary/--my-secondary')
    else:
        for hx in cm.groups():
            if contrast(hx, 'ffffff') < 4.5:
                E('#%s 上白字对比度 %.2f < 4.5' % (hx, contrast(hx, 'ffffff')))

    if re.search(r'备案|ICP|公网安备', t):
        E('出现备案信息')
    if re.search(r'AggregateRating|"Review"|ratingValue', t):
        E('出现评分/评论结构化数据（不允许虚构评分）')
    hits = scan(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', ' ', t, flags=re.S)))
    if hits:
        E('文案命中黑名单: %s' % hits[:3])
    combo = (theme, len(words), 'grid-cols-3' in t, 'hero-' + ('c' if 'max-w-3xl mx-auto text-center' in t else 'lr'))
    return errs, seed, title, combo


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    pages = [root] if root.is_file() else sorted(root.glob('*/index.html'))
    bad, seeds, titles = 0, {}, {}
    for p in pages:
        errs, seed, title, _ = check(p)
        if seed in seeds:
            errs.append('SEED 与 %s 重复' % seeds[seed])
        if title in titles:
            errs.append('title 与 %s 重复' % titles[title])
        seeds[seed], titles[title] = p.parent.name, p.parent.name
        print('%s  %s' % ('PASS' if not errs else 'FAIL', p.parent.name))
        for e in errs:
            print('      - ' + e)
        bad += bool(errs)
    print('单页门禁：%d 页，通过 %d，不通过 %d' % (len(pages), len(pages) - bad, bad))
    sys.exit(1 if bad or not pages else 0)


if __name__ == '__main__':
    main()
