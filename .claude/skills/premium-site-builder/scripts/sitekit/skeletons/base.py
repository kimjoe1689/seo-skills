# -*- coding: utf-8 -*-
"""Shared plumbing for skeletons: class hashing, palette tokens, <head>, JSON-LD, footer facts.

A skeleton subclass owns its DOM (frame/home/listing/detail/sub/faq/index/card) and its own CSS file
(`<name>.css` next to the module). Nothing structural is shared between skeletons.
"""
import hashlib
import html
import json
import re
from pathlib import Path

PALETTE_KEYS = ('bg', 'b2', 'sf', 'fg', 'mu', 'ac', 'a2', 'bf', 'ln', 'gl')
RADII = {0: ('0', '0'), 1: ('8px', '5px'), 2: ('18px', '12px')}


def E(s):
    return html.escape(str(s), quote=True)


class Skeleton:
    NAME = ''
    LABEL = ''

    def __init__(self, site, palette, radius, tongji):
        self.s = site
        self.palette = palette  # dict of PALETTE_KEYS
        self.radius = radius
        self.tongji = tongji
        h = hashlib.sha1(('%s|%s' % (site.host, self.NAME)).encode('utf-8')).hexdigest()
        self.pfx = 'abcdefghjkmnpqrstuvwxyz'[int(h[:2], 16) % 23]
        self._cls = {}

    # ---------------------------------------------------------------- naming
    def c(self, name):
        """hashed class name, matches the gate pattern [a-z]_[a-z0-9]{5,7}"""
        if name not in self._cls:
            self._cls[name] = '%s_%s' % (self.pfx, hashlib.sha1(('%s|%s|%s' % (self.s.host, self.NAME, name)).encode()).hexdigest()[:6])
        return self._cls[name]

    def css(self):
        src = (Path(__file__).with_name(self.NAME + '.css')).read_text(encoding='utf-8')
        var = lambda k: '--%s%s' % (self.pfx, hashlib.sha1(('%s|v|%s' % (self.s.host, k)).encode()).hexdigest()[:5])
        p = dict(self.palette)
        p['r'], p['r2'] = RADII[self.radius]
        root = ':root{%s}' % ';'.join('%s:%s' % (var(k), p[k]) for k in list(PALETTE_KEYS) + ['r', 'r2'])
        out = re.sub(r'\$(bg|b2|sf|fg|mu|ac|a2|bf|ln|gl|r2|r)\b', lambda m: 'var(%s)' % var(m.group(1)), src)
        out = re.sub(r'\.@([a-z0-9]+)', lambda m: '.' + self.c(m.group(1)), out)
        return root + '\n' + out

    def used_classes(self):
        return set(self._cls.values())

    # ---------------------------------------------------------------- head
    def head(self, p):
        s = self.s
        full = s.abs(p['url'])
        kws = list(dict.fromkeys(k.strip() for k in (p.get('keywords') or s.keywords) if k and k.strip()))[:12]  # no repeats, ≤12
        img = s.abs(p['image']) if p.get('image') else None
        tags = ['<meta charset="utf-8">', '<meta http-equiv="Cache-Control" content="no-transform" />',
                '<meta http-equiv="Cache-Control" content="no-siteapp" />', '<meta name="viewport" content="width=device-width,initial-scale=1">',
                '<title>%s</title>' % E(p['title']), '<meta name="description" content="%s">' % E(p['desc']),
                '<meta name="keywords" content="%s">' % E(','.join(kws)), '<link rel="canonical" href="%s">' % full,
                '<meta property="og:type" content="%s">' % ('video.other' if p.get('video') else 'website'),
                '<meta property="og:title" content="%s">' % E(p['title']), '<meta property="og:description" content="%s">' % E(p['desc']),
                '<meta property="og:url" content="%s">' % full, '<meta property="og:site_name" content="%s">' % E(s.name),
                '<meta name="theme-color" content="%s">' % self.palette['bg'], '<link rel="icon" href="/favicon.ico" sizes="32x32">',
                '<link rel="icon" href="/img/logo.svg" type="image/svg+xml">',
                '<link rel="stylesheet" href="/style.css">']
        if p.get('noindex'):
            tags.append('<meta name="robots" content="noindex,follow">')
        if img:
            tags.append('<meta property="og:image" content="%s">' % img)
        if p.get('video'):
            tags.append('<link rel="preload" as="image" href="%s">' % E(p['video']['poster']))
        for o in p.get('ld') or []:
            j = json.dumps(o, ensure_ascii=False).replace('</', '<\\/')
            j = re.sub(r'\}(?=\})', '} ', re.sub(r'\{(?=\{)', '{ ', j))  # no '{{'/'}}' (template-placeholder check)
            tags.append('<script type="application/ld+json">%s</script>' % j)
        tags.append(('<script>var _hmt=_hmt||[];(function(){var hm=document.createElement("script");hm.src="https://hm.baidu.com/hm.js?%s";'
                     'var s=document.getElementsByTagName("script")[0];s.parentNode.insertBefore(hm,s);})();</script>') % self.tongji)
        return ''.join(tags)

    def document(self, p, body):
        return ('<!DOCTYPE html>\n<html lang="zh-CN"><head>%s</head>\n<body class="%s">%s<script src="/app.js" defer></script></body></html>\n'
                % (self.head(p), self.c('body'), body))

    # ---------------------------------------------------------------- small shared facts (markup stays per skeleton)
    def nav_items(self):
        return self.s.main_nav()

    def video_tag(self, cls, src, poster, w, h, label):
        return ('<video class="%s" controls playsinline preload="metadata" poster="%s" width="%d" height="%d" aria-label="%s">'
                '<source src="%s" type="video/mp4"></video>' % (self.c(cls), E(poster), w or 1280, h or 720, E(label), E(src)))

    def img(self, cls, src, alt, w, h, lazy=True):
        return '<img class="%s" src="%s" alt="%s" width="%d" height="%d"%s decoding="async">' % (
            self.c(cls), E(src), E(alt), w, h, ' loading="lazy"' if lazy else '')

    def date(self, d):
        return '<time datetime="%s">%s</time>' % (d, d)

    def mins(self, sec):
        if not sec:
            return ''
        s = int(round(sec))
        return '%d秒' % s if s < 60 else '%d分%02d秒' % divmod(s, 60)

    def footer_facts(self):
        """(related-search links, email, year)"""
        return self.s.related_search(), self.s.email, self.s.ct.get('year') or self.s.today[:4]

    # ---------------------------------------------------------------- interface
    def frame(self, p, main, aside):
        raise NotImplementedError

    def render(self, p):
        fn = getattr(self, 'page_' + p['kind'], None) or self.page_faq  # 'about' = heading/paragraph pairs
        main, aside = fn(p)
        return self.document(p, self.frame(p, main, aside))
