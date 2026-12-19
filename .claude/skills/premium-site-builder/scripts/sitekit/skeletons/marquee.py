# -*- coding: utf-8 -*-
"""marquee: 顶部通栏 Hero + 4 列紧凑网格 — full-bleed banner video with the copy band BELOW it (nothing laid over
the player), chip rows, 4-column compact cells; detail = full-width player, then info + side box."""
from .base import Skeleton, E


class Marquee(Skeleton):
    NAME = 'marquee'
    LABEL = '顶部通栏Hero+4列紧凑网格'

    def frame(self, p, main, aside):
        c, s = self.c, self.s
        nav = ''.join('<li><a href="%s">%s</a></li>' % (u, E(n)) for n, u in self.nav_items())
        rs, email, year = self.footer_facts()
        head = ('<header class="%s"><a class="%s" href="/"><img src="/img/logo.svg" alt="%s" width="30" height="30"><strong>%s</strong></a>'
                '<nav class="%s" aria-label="主导航"><ul>%s</ul></nav></header>' % (c('top'), c('logo'), E(s.name), E(s.name), c('nav'), nav))
        foot = ('<footer class="%s"><div class="%s"><section><h2>相关搜索</h2><nav aria-label="相关搜索" class="%s">%s</nav></section>'
                '<section><h2>关于本站</h2><p>%s</p><p>邮箱：<a href="mailto:%s">%s</a></p><p><a href="/latest/">最近更新</a> · <a href="/sitemap.html">内容索引</a> · <a href="/search/">站内搜索</a> · <a href="/faq/">常见问题</a> · <a href="/about/">关于本站</a></p>'
                '<p>© %s %s</p></section></div></footer>'
                % (c('foot'), c('box'), c('rs'), ''.join('<a href="%s">%s</a>' % (u, E(n)) for n, u in rs), E(s.ct.get('theme') or s.name),
                   email, email, year, E(s.name)))
        return '%s<main class="%s">%s</main><aside class="%s"><div class="%s">%s</div></aside>%s' % (head, c('main'), main, c('more'), c('box'), aside, foot)

    def cell(self, it, lazy=True):
        c = self.c
        return ('<article class="%s"><a href="%s"><figure class="%s">%s<figcaption>%s</figcaption></figure></a><p><a href="%s">%s</a> · %s</p></article>'
                % (c('cell'), it['href'], c('fig'), self.img('cimg', it['img'], it['title'], it['iw'], it['ih'], lazy), E(it['title']),
                   self.s.u_tag(it['genres'][0]), E(it['genres'][0]), self.date(it['published'])))

    def grid4(self, items, eager=0):
        return '<div class="%s">%s</div>' % (self.c('g4'), ''.join(self.cell(it, i >= eager) for i, it in enumerate(items)))

    def chiprow(self):
        s = self.s
        return '<ul class="%s">%s%s</ul>' % (self.c('chips'), ''.join('<li><a href="%s">%s</a></li>' % (s.u_ch(ch['slug']), E(ch['name'])) for ch in s.chans),
                                            ''.join('<li><a href="%s">#%s</a></li>' % (s.u_tag(g), E(g)) for g in s.genres))

    def side(self):
        s = self.s
        return '<h2>按题材找</h2>%s' % self.chiprow()

    def page_home(self, p):
        c, s = self.c, self.s
        hv = p.get('video')
        vid = self.video_tag('vid', hv['src'], hv['poster'], hv['w'], hv['h'], hv['label']) if hv else ''
        banner = ('<section class="%s"><div class="%s">%s</div><div class="%s"><div class="%s"><article><h1>%s</h1><p>%s</p></article>%s</div></div></section>'
                  % (c('banner'), c('bleed'), vid, c('copy'), c('box'), E(p['h1']), E(s.ct['intro'].split('\n\n')[0]), self.chiprow()))
        hot = '<section class="%s"><div class="%s"><h2>热播推荐</h2>%s</div></section>' % (c('sec'), c('box'), self.grid4(s.by_date[:8], 4))
        chs = ''.join('<section class="%s"><div class="%s"><div class="%s"><h2>%s</h2><a href="%s">进入频道</a></div>%s</div></section>'
                      % (c('sec'), c('box'), c('sh'), E(ch['name']), s.u_ch(ch['slug']), self.grid4(ch['items'][:4])) for ch in s.chans)
        guide = ('<section class="%s"><div class="%s"><h2>%s</h2><div class="%s">%s</div><p><a href="/faq/">常见问题页</a></p></div></section>'
                 % (c('sec'), c('box'), E(s.guide_title), c('faq'), ''.join('<details open><summary>%s</summary><p>%s</p></details>' % (E(q), E(a)) for q, a in s.faq)))
        return banner + hot + chs + guide, self.side()

    def listing(self, p):
        c = self.c
        return ('<section class="%s"><div class="%s"><h1>%s</h1><p>%s</p></div></section><section class="%s"><div class="%s">%s</div></section>'
                % (c('ph'), c('box'), E(p['h1']), E(p['lead']), c('sec'), c('box'), self.grid4(p['items'], 4))), self.side()
    page_channel = page_tag = listing

    def page_detail(self, p):
        c, s, it = self.c, self.s, p['item']
        hv = p.get('video')
        media = (self.video_tag('vid', hv['src'], hv['poster'], hv['w'], hv['h'], it['title']) if hv
                 else self.img('cover', it['img'], it['title'], it['iw'], it['ih'], lazy=False))
        body = ''.join('<p class="%s">%s</p>' % (c('prose'), E(x)) for x in it['body'].split('\n\n') if x.strip())
        notes = ''.join('<h2>%s</h2>%s' % (E(h), ''.join('<p class="%s">%s</p>' % (c('prose'), E(x)) for x in ps)) for h, ps in it['notes'])
        subs = ''
        if it['subs']:
            lab = '分集' if s.type == 'drama' else '章节'
            subs = '<nav class="%s" aria-label="%s"><ul>%s</ul></nav>' % (c('eps'), lab, ''.join('<li><a href="%s">%s</a></li>' % (x['url'], E(x['label'])) for x in it['subs']))
        info = ('<div class="%s"><article class="%s"><h1>%s</h1><ul class="%s"><li><a href="%s">%s</a></li>%s<li>%s</li>%s</ul><p class="%s">%s</p>%s<h2>%s</h2>%s%s'
                '<nav class="%s" aria-label="上下篇"><a href="%s">‹ %s</a><a href="%s">%s ›</a></nav></article></div>'
                % (c('box'), c('info'), E(p['h1']), c('meta'), s.u_ch(it['cslug']), E(it['channel']),
                   ''.join('<li><a href="%s">%s</a></li>' % (s.u_tag(g), E(g)) for g in it['genres']), self.date(it['published']),
                   '<li>%s</li>' % self.mins(it['dur']) if it.get('dur') else '', c('sum'), E(it['dek']), subs, E(it['plot_head']), body, notes,
                   c('pn'), p['prev'][0], E(p['prev'][1]), p['next'][0], E(p['next'][1])))
        stage = '<section class="%s"><div class="%s"><div class="%s">%s</div></div></section>' % (c('stage'), c('box'), c('frame'), media)
        rel = '<section class="%s"><div class="%s"><h2>相关推荐</h2>%s</div></section>' % (c('sec'), c('box'), self.grid4(p['related'][:8]))
        return stage + info + rel, self.side()

    def page_sub(self, p):
        c, s, it, sb = self.c, self.s, p['item'], p['sub']
        if sb.get('media'):
            media = '<div class="%s">%s</div>' % (c('frame'), self.video_tag('vid', sb['media'], sb.get('img') or it['img'], sb.get('vw'), sb.get('vh'), sb['label']))
        else:
            media = '<div class="%s">%s</div>' % (c('reader'), ''.join(self.img('pg', g['url'], '%s %s 第%d页' % (it['title'], sb['label'], j + 1), g['w'], g['h'], j > 0)
                                                                    for j, g in enumerate(sb['pages'])))
        lab = '分集' if s.type == 'drama' else '章节'
        eps = '<nav class="%s" aria-label="%s"><ul>%s</ul></nav>' % (c('eps'), lab, ''.join(
            '<li><a href="%s"%s>%s</a></li>' % (x['url'], ' aria-current="page"' if x['url'] == sb['url'] else '', E(x['label'])) for x in it['subs']))
        return ('<section class="%s"><div class="%s">%s</div></section><div class="%s"><article class="%s"><h1>%s</h1><p class="%s">%s</p>%s'
                '<nav class="%s" aria-label="%s"><a href="%s">‹ %s</a><a href="%s">%s ›</a></nav></article></div>'
                % (c('stage'), c('box'), media, c('box'), c('info'), E(p['h1']), c('prose'), E(sb['text']), eps, c('pn'),
                   '上下集' if lab == '分集' else '上下章', p['prev'][0], E(p['prev'][1]), p['next'][0], E(p['next'][1]))), self.side()

    def page_faq(self, p):
        c = self.c
        return ('<section class="%s"><div class="%s"><h1>%s</h1><div class="%s">%s</div></div></section>'
                % (c('sec'), c('box'), E(p['h1']), c('faq'), ''.join('<article><h2>%s</h2><p>%s</p></article>' % (E(q), E(a)) for q, a in p['faq']))), self.side()

    def page_index(self, p):
        c, s = self.c, self.s
        secs = ''.join('<section class="%s"><div class="%s"><div class="%s"><h2>%s</h2><a href="%s">进入频道</a></div>%s</div></section>'
                       % (c('sec'), c('box'), c('sh'), E(ch['name']), s.u_ch(ch['slug']), self.grid4(ch['items'])) for ch in s.chans)
        return ('<section class="%s"><div class="%s"><h1>%s</h1><p>%s</p></div></section>%s' % (c('ph'), c('box'), E(p['h1']), E(p['lead']), secs)), self.side()
