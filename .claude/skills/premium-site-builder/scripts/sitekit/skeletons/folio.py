# -*- coding: utf-8 -*-
"""folio: 极简竖版画廊流 — one centered 760px column, wordmark + inline nav, tall 3:4 plates in a 2-up gallery,
generous whitespace; detail = column-width player (760px) then text; index lives in an <aside> at the end."""
from .base import Skeleton, E


class Folio(Skeleton):
    NAME = 'folio'
    LABEL = '极简竖版画廊流'

    def frame(self, p, main, aside):
        c, s = self.c, self.s
        nav = ''.join('<li><a href="%s">%s</a></li>' % (u, E(n)) for n, u in self.nav_items())
        rs, email, year = self.footer_facts()
        head = ('<header class="%s"><a class="%s" href="/">%s</a><nav class="%s" aria-label="主导航"><ul>%s</ul></nav></header>'
                % (c('head'), c('word'), E(s.name), c('inline'), nav))
        foot = ('<footer class="%s"><section><h2>相关搜索</h2><p>%s</p></section><section><p><a href="/latest/">最近更新</a> · <a href="/sitemap.html">内容索引</a> · <a href="/search/">站内搜索</a> · <a href="/faq/">常见问题</a> · <a href="/about/">关于本站</a></p>'
                '<p><a href="mailto:%s">%s</a></p><p>© %s %s</p></section></footer>'
                % (c('foot'), '　'.join('<a href="%s">%s</a>' % (u, E(n)) for n, u in rs), email, email, year, E(s.name)))
        return '<div class="%s">%s<main class="%s">%s</main><aside class="%s">%s</aside>%s</div>' % (c('col'), head, c('main'), main, c('idx'), aside, foot)

    def plate(self, it, lazy=True):
        c = self.c
        return ('<article class="%s"><a href="%s">%s</a><h3><a href="%s">%s</a></h3><p>%s</p></article>'
                % (c('plate'), it['href'], self.img('pimg', it['img'], it['title'], it['iw'], it['ih'], lazy), it['href'], E(it['title']),
                   E(it['summary'][:40])))

    def gallery(self, items, eager=0):
        return '<div class="%s">%s</div>' % (self.c('gal'), ''.join(self.plate(it, i >= eager) for i, it in enumerate(items)))

    def index_aside(self):
        s = self.s
        return ('<h2>目录</h2><ul>%s</ul><h2>专题</h2><ul>%s</ul>'
                % (''.join('<li><a href="%s">%s</a></li>' % (s.u_ch(ch['slug']), E(ch['name'])) for ch in s.chans),
                   ''.join('<li><a href="%s">%s</a></li>' % (s.u_tag(t), E(t)) for t in s.tags)))

    def page_home(self, p):
        c, s = self.c, self.s
        hv = p.get('video')
        vid = self.video_tag('vid', hv['src'], hv['poster'], hv['w'], hv['h'], hv['label']) if hv else ''
        top = ('<section class="%s"><h1>%s</h1><p class="%s">%s</p>%s</section>'
               % (c('open'), E(p['h1']), c('sub'), E(s.ct['intro'].split('\n\n')[0]), vid))
        new = '<section class="%s"><h2>新作</h2>%s</section>' % (c('part'), self.gallery(s.by_date[:6]))
        chs = ''.join('<section class="%s"><h2>%s</h2>%s<p class="%s"><a href="%s">查看%s全部作品</a></p></section>'
                      % (c('part'), E(ch['name']), self.gallery(ch['items'][:4]), c('more'), s.u_ch(ch['slug']), E(ch['name'])) for ch in s.chans)
        guide = '<section class="%s"><h2>%s</h2>%s<p class="%s"><a href="/faq/">常见问题页</a></p></section>' % (
            c('part'), E(s.guide_title), ''.join('<h3>%s</h3><p>%s</p>' % (E(q), E(a)) for q, a in s.faq), c('more'))
        return top + new + chs + guide, self.index_aside()

    def listing(self, p):
        c = self.c
        return ('<section class="%s"><h1>%s</h1><p class="%s">%s</p></section><section class="%s">%s</section>'
                % (c('open'), E(p['h1']), c('sub'), E(p['lead']), c('part'), self.gallery(p['items'], 2))), self.index_aside()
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
            subs = '<nav class="%s" aria-label="%s"><ul>%s</ul></nav>' % (c('steps'), lab, ''.join('<li><a href="%s">%s</a></li>' % (x['url'], E(x['label'])) for x in it['subs']))
        art = ('<article class="%s"><div class="%s">%s</div><h1>%s</h1><p class="%s"><a href="%s">%s</a>　%s　%s%s</p><p class="%s">%s</p>%s<h2>%s</h2>%s%s'
               '<nav class="%s" aria-label="上下篇"><a href="%s">%s</a><a href="%s">%s</a></nav></article>'
               % (c('piece'), c('media'), media, E(p['h1']), c('by'), s.u_ch(it['cslug']), E(it['channel']), self.date(it['published']),
                  '　'.join('<a href="%s">%s</a>' % (s.u_tag(g), E(g)) for g in it['genres']), '　%s' % self.mins(it['dur']) if it.get('dur') else '',
                  c('sub'), E(it['dek']), subs, E(it['plot_head']), body, notes, c('pn'), p['prev'][0], E(p['prev'][1]), p['next'][0], E(p['next'][1])))
        rel = '<section class="%s"><h2>相关推荐</h2>%s</section>' % (c('part'), self.gallery(p['related'][:6]))
        return art + rel, self.index_aside()

    def page_sub(self, p):
        c, s, it, sb = self.c, self.s, p['item'], p['sub']
        if sb.get('media'):
            media = '<div class="%s">%s</div>' % (c('media'), self.video_tag('vid', sb['media'], sb.get('img') or it['img'], sb.get('vw'), sb.get('vh'), sb['label']))
        else:
            media = '<div class="%s">%s</div>' % (c('pages'), ''.join(self.img('pg', g['url'], '%s %s 第%d页' % (it['title'], sb['label'], j + 1), g['w'], g['h'], j > 0)
                                                                   for j, g in enumerate(sb['pages'])))
        lab = '分集' if s.type == 'drama' else '章节'
        steps = '<nav class="%s" aria-label="%s"><ul>%s</ul></nav>' % (c('steps'), lab, ''.join(
            '<li><a href="%s"%s>%s</a></li>' % (x['url'], ' aria-current="page"' if x['url'] == sb['url'] else '', E(x['label'])) for x in it['subs']))
        return ('<article class="%s">%s<h1>%s</h1><p class="%s">%s</p>%s<nav class="%s" aria-label="%s"><a href="%s">%s</a><a href="%s">%s</a></nav></article>'
                % (c('piece'), media, E(p['h1']), c('prose'), E(sb['text']), steps, c('pn'), '上下集' if lab == '分集' else '上下章',
                   p['prev'][0], E(p['prev'][1]), p['next'][0], E(p['next'][1]))), self.index_aside()

    def page_faq(self, p):
        c = self.c
        return ('<section class="%s"><h1>%s</h1>%s</section>' % (c('open'), E(p['h1']), ''.join(
            '<article class="%s"><h2>%s</h2><p class="%s">%s</p></article>' % (c('qa'), E(q), c('prose'), E(a)) for q, a in p['faq']))), self.index_aside()

    def page_index(self, p):
        c, s = self.c, self.s
        secs = ''.join('<section class="%s"><h2>%s</h2>%s<p class="%s"><a href="%s">进入%s</a></p></section>'
                       % (c('part'), E(ch['name']), self.gallery(ch['items']), c('more'), s.u_ch(ch['slug']), E(ch['name'])) for ch in s.chans)
        return '<section class="%s"><h1>%s</h1><p class="%s">%s</p></section>%s' % (c('open'), E(p['h1']), c('sub'), E(p['lead']), secs), self.index_aside()
