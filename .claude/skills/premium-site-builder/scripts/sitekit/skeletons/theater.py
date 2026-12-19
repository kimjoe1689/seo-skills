# -*- coding: utf-8 -*-
"""theater: 宽屏顶部影院流 — top bar, full-width 16:9 stage, horizontal poster rows; detail = stage on top, info + aside below."""
from .base import Skeleton, E


class Theater(Skeleton):
    NAME = 'theater'
    LABEL = '宽屏顶部影院流'

    def frame(self, p, main, aside):
        c = self.c
        nav = ''.join('<li><a href="%s">%s</a></li>' % (u, E(n)) for n, u in self.nav_items())
        rs, email, year = self.footer_facts()
        foot = ('<footer class="%s"><div class="%s"><section class="%s"><h2>相关搜索</h2><p>%s</p></section>'
                '<section class="%s"><h2>%s</h2><p>内容反馈：<a href="mailto:%s">%s</a></p><p><a href="/latest/">最近更新</a> · <a href="/sitemap.html">内容索引</a> · <a href="/search/">站内搜索</a> · <a href="/faq/">常见问题</a> · <a href="/about/">关于本站</a> · <a href="/sitemap.xml">XML 地图</a></p>'
                '<p class="%s">© %s %s</p></section></div></footer>'
                % (c('foot'), c('wrap'), c('fcol'), ' '.join('<a href="%s">%s</a>' % (u, E(n)) for n, u in rs),
                   c('fcol'), E(self.s.name), email, email, c('fine'), year, E(self.s.name)))
        return ('<header class="%s"><div class="%s %s"><a class="%s" href="/"><img src="/img/logo.svg" alt="%s" width="28" height="28">%s</a>'
                '<nav class="%s" aria-label="主导航"><ul>%s</ul></nav></div></header>'
                '<main class="%s">%s</main><aside class="%s" aria-label="频道"><div class="%s">%s</div></aside>%s'
                % (c('top'), c('wrap'), c('bar'), c('brand'), E(self.s.name), E(self.s.name), c('menu'), nav,
                   c('main'), main, c('rail'), c('wrap'), aside, foot))

    # -------------------------------------------------------------- pieces
    def poster(self, it, lazy=True):
        c = self.c
        return ('<article class="%s"><a href="%s">%s<h3>%s</h3></a><p>%s · %s</p></article>'
                % (c('post'), it['href'], self.img('pimg', it['img'], it['title'], it['iw'], it['ih'], lazy), E(it['title']),
                   E(it['genres'][0]), self.date(it['published'])))

    def row(self, title, href, items, more='全部'):
        c = self.c
        return ('<section class="%s"><div class="%s"><h2>%s</h2>%s</div><div class="%s">%s</div></section>'
                % (c('shelf'), c('shead'), E(title), '<a href="%s">%s ›</a>' % (href, more) if href else '',
                   c('strip'), ''.join(self.poster(it) for it in items)))

    def chanlist(self):
        return '<ul class="%s">%s</ul>' % (self.c('chips'), ''.join(
            '<li><a href="%s">%s</a></li>' % (self.s.u_ch(ch['slug']), E(ch['name'])) for ch in self.s.chans))

    # -------------------------------------------------------------- pages
    def page_home(self, p):
        c, s = self.c, self.s
        hv = p.get('video')
        stage = self.video_tag('vid', hv['src'], hv['poster'], hv['w'], hv['h'], hv['label']) if hv else ''
        intro = ''.join('<p>%s</p>' % E(x) for x in s.ct['intro'].split('\n\n')[:2] if x.strip())
        top = ('<section class="%s"><div class="%s"><div class="%s">%s</div><article class="%s"><h1>%s</h1><p class="%s">%s</p>%s'
               '<p class="%s"><a href="%s">浏览%s</a><a href="/sitemap.html">全部作品</a></p></article></div></section>'
               % (c('stage'), c('wrap'), c('screen'), stage, c('lede'), E(p['h1']), c('tagline'), E(s.ct.get('theme') or s.name),
                  intro, c('acts'), s.u_ch(s.chans[0]['slug']), E(s.chans[0]['name'])))
        rows = self.row('最新上线', '/sitemap.html', s.by_date[:8], '内容索引')
        rows += ''.join(self.row(ch['name'], s.u_ch(ch['slug']), ch['items'][:8]) for ch in s.chans)
        qa = ''.join('<article class="%s"><h3>%s</h3><p>%s</p></article>' % (c('qa'), E(q), E(a)) for q, a in s.faq)
        guide = ('<section class="%s"><div class="%s"><h2>%s</h2><div class="%s">%s</div><p><a href="/faq/">常见问题页 ›</a></p></div></section>'
                 % (c('guide'), c('wrap'), E(s.guide_title), c('qas'), qa))
        aside = '<h2>频道</h2>%s<h2>题材</h2><ul class="%s">%s</ul>' % (self.chanlist(), c('chips'), ''.join(
            '<li><a href="%s">%s</a></li>' % (s.u_tag(g), E(g)) for g in s.genres))
        return top + '<div class="%s">%s</div>' % (c('wrap'), rows) + guide, aside

    def listing(self, p):
        c = self.c
        head = '<section class="%s"><div class="%s"><h1>%s</h1><p>%s</p></div></section>' % (c('phead'), c('wrap'), E(p['h1']), E(p['lead']))
        grid = '<section class="%s"><div class="%s"><div class="%s">%s</div></div></section>' % (
            c('list'), c('wrap'), c('grid'), ''.join(self.poster(it, i > 5) for i, it in enumerate(p['items'])))
        return head + grid, '<h2>频道</h2>' + self.chanlist()
    page_channel = page_tag = listing

    def meta(self, it, extra=''):
        c, s = self.c, self.s
        tags = ''.join('<li><a href="%s">%s</a></li>' % (s.u_tag(g), E(g)) for g in it['genres'])
        return ('<p class="%s"><a href="%s">%s</a> · 发布 %s%s%s</p><ul class="%s">%s</ul>'
                % (c('facts'), s.u_ch(it['cslug']), E(it['channel']), self.date(it['published']),
                   ' · 时长 %s' % self.mins(it.get('dur')) if it.get('dur') else '', extra, c('chips'), tags))

    def subnav(self, it, label, cur=None):
        c = self.c
        if not it['subs']:
            return ''
        return '<nav class="%s" aria-label="%s"><ul>%s</ul></nav>' % (c('eps'), label, ''.join(
            '<li><a href="%s"%s>%s</a></li>' % (x['url'], ' aria-current="page"' if x['url'] == cur else '', E(x['label'])) for x in it['subs']))

    def pager(self, label, prev, nxt):
        return '<nav class="%s" aria-label="%s">%s%s</nav>' % (
            self.c('pn'), label, '<a href="%s">‹ %s</a>' % prev, '<a href="%s">%s ›</a>' % nxt)

    def page_detail(self, p):
        c, it = self.c, p['item']
        hv = p.get('video')
        if hv:
            stage = self.video_tag('vid', hv['src'], hv['poster'], hv['w'], hv['h'], it['title'])
        else:
            stage = self.img('cover', it['img'], it['title'], it['iw'], it['ih'], lazy=False)
        body = ''.join('<p class="%s">%s</p>' % (c('prose'), E(x)) for x in it['body'].split('\n\n') if x.strip())
        notes = ''.join('<h2>%s</h2>%s' % (E(h), ''.join('<p class="%s">%s</p>' % (c('prose'), E(x)) for x in ps)) for h, ps in it['notes'])
        lab = '分集' if self.s.type == 'drama' else '章节'
        art = ('<article class="%s"><h1>%s</h1>%s<p class="%s">%s</p><h2>%s</h2>%s%s%s%s</article>'
               % (c('info'), E(p['h1']), self.meta(it), c('sum'), E(it['dek']), E(it['plot_head']), body, notes,
                  self.subnav(it, lab), self.pager('上下篇', p['prev'], p['next'])))
        rel = '<section class="%s"><h2>相关推荐</h2><div class="%s">%s</div></section>' % (
            c('more'), c('grid'), ''.join(self.poster(x) for x in p['related'][:6]))
        main = ('<section class="%s"><div class="%s"><div class="%s">%s</div></div></section><div class="%s %s">%s%s</div>'
                % (c('stage'), c('wrap'), c('screen'), stage, c('wrap'), c('cols'), art, rel))
        return main, '<h2>频道</h2>' + self.chanlist()

    def page_sub(self, p):
        c, it, sb = self.c, p['item'], p['sub']
        if sb.get('media'):
            stage = '<div class="%s">%s</div>' % (c('screen'), self.video_tag('vid', sb['media'], sb.get('img') or it['img'], sb.get('vw'), sb.get('vh'), sb['label']))
        else:
            stage = '<div class="%s">%s</div>' % (c('reader'), ''.join(
                self.img('page', pg['url'], '%s %s 第%d页' % (it['title'], sb['label'], j + 1), pg['w'], pg['h'], j > 0) for j, pg in enumerate(sb['pages'])))
        lab = '分集' if self.s.type == 'drama' else '章节'
        art = ('<article class="%s"><h1>%s</h1><p class="%s">%s</p>%s%s</article>'
               % (c('info'), E(p['h1']), c('prose'), E(sb['text']), self.subnav(it, lab, sb['url']),
                  self.pager('上下集' if lab == '分集' else '上下章', p['prev'], p['next'])))
        return ('<section class="%s"><div class="%s">%s</div></section><div class="%s">%s</div>'
                % (c('stage'), c('wrap'), stage, c('wrap'), art)), '<h2>频道</h2>' + self.chanlist()

    def page_faq(self, p):
        c = self.c
        qa = ''.join('<article class="%s"><h2>%s</h2><p>%s</p></article>' % (c('qa'), E(q), E(a)) for q, a in p['faq'])
        return ('<section class="%s"><div class="%s"><h1>%s</h1><div class="%s">%s</div></div></section>'
                % (c('guide'), c('wrap'), E(p['h1']), c('qas'), qa)), '<h2>频道</h2>' + self.chanlist()

    def page_index(self, p):
        c, s = self.c, self.s
        secs = ''.join(self.row(ch['name'], s.u_ch(ch['slug']), ch['items']) for ch in s.chans)
        tags = '<section class="%s"><h2>专题标签</h2><ul class="%s">%s</ul></section>' % (c('shelf'), c('chips'), ''.join(
            '<li><a href="%s">%s</a></li>' % (s.u_tag(t), E(t)) for t in s.tags))
        return ('<section class="%s"><div class="%s"><h1>%s</h1><p>%s</p></div></section><div class="%s">%s%s</div>'
                % (c('phead'), c('wrap'), E(p['h1']), E(p['lead']), c('wrap'), secs, tags)), '<h2>频道</h2>' + self.chanlist()
