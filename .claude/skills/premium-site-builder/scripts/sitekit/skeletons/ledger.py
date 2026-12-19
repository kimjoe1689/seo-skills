# -*- coding: utf-8 -*-
"""ledger: 暗黑网格多列影单 — search bar header, split hero, dense multi-column rows (thumb + facts);
detail = 2/3 player column + 1/3 facts table."""
from .base import Skeleton, E


class Ledger(Skeleton):
    NAME = 'ledger'
    LABEL = '暗黑网格多列影单'

    def frame(self, p, main, aside):
        c, s = self.c, self.s
        nav = ''.join('<li><a href="%s">%s</a></li>' % (u, E(n)) for n, u in self.nav_items())
        rs, email, year = self.footer_facts()
        head = ('<header class="%s"><div class="%s"><a class="%s" href="/">%s</a><form class="%s" action="/search/" role="search">'
                '<input type="search" name="q" placeholder="片名 / 题材 / 频道" aria-label="站内搜索"><button type="submit">搜索</button></form></div>'
                '<nav class="%s" aria-label="主导航"><ul>%s</ul></nav></header>'
                % (c('hd'), c('in'), c('mark'), E(s.name), c('find'), c('tabs'), nav))
        foot = ('<footer class="%s"><div class="%s"><section><h2>相关搜索</h2><ul class="%s">%s</ul></section><section><h2>站务</h2>'
                '<p><a href="/latest/">最近更新</a> · <a href="/sitemap.html">内容索引</a> · <a href="/search/">站内搜索</a> · <a href="/faq/">常见问题</a> · <a href="/about/">关于本站</a> · <a href="/sitemap.xml">Sitemap</a></p>'
                '<p>contact：<a href="mailto:%s">%s</a></p><p>© %s %s</p></section></div></footer>'
                % (c('ft'), c('in'), c('tl'), ''.join('<li><a href="%s">%s</a></li>' % (u, E(n)) for n, u in rs), email, email, year, E(s.name)))
        return '%s<div class="%s"><main class="%s">%s</main></div><aside class="%s"><div class="%s">%s</div></aside>%s' % (
            head, c('in'), c('main'), main, c('band'), c('in'), aside, foot)

    def row(self, it, n=None, lazy=True):
        c = self.c
        facts = '<li>%s</li><li>%s</li>%s' % (E(it['genres'][0]), self.date(it['published']), '<li>%s</li>' % self.mins(it['dur']) if it.get('dur') else '')
        return ('<article class="%s">%s<a class="%s" href="%s">%s</a><div class="%s"><h3><a href="%s">%s</a></h3><ul class="%s">%s</ul></div></article>'
                % (c('row'), '<b class="%s">%02d</b>' % (c('no'), n) if n else '', c('rt'), it['href'],
                   self.img('rimg', it['img'], it['title'], it['iw'], it['ih'], lazy), c('rb'), it['href'], E(it['title']), c('facts'), facts))

    def table(self, items, numbered=False):
        return '<div class="%s">%s</div>' % (self.c('table'), ''.join(self.row(it, i + 1 if numbered else None) for i, it in enumerate(items)))

    def genre_band(self):
        s = self.s
        return '<h2>题材</h2><ul class="%s">%s</ul><h2>频道</h2><ul class="%s">%s</ul>' % (
            self.c('tl'), ''.join('<li><a href="%s">%s · %d</a></li>' % (s.u_tag(g), E(g), len(s.tags[g])) for g in s.genres),
            self.c('tl'), ''.join('<li><a href="%s">%s</a></li>' % (s.u_ch(ch['slug']), E(ch['name'])) for ch in s.chans))

    def page_home(self, p):
        c, s = self.c, self.s
        hv = p.get('video')
        vid = self.video_tag('vid', hv['src'], hv['poster'], hv['w'], hv['h'], hv['label']) if hv else ''
        hero = ('<section class="%s"><div class="%s">%s</div><article class="%s"><h1>%s</h1><p>%s</p><dl class="%s"><dt>作品</dt><dd>%d</dd>'
                '<dt>频道</dt><dd>%d</dd><dt>专题</dt><dd>%d</dd></dl></article></section>'
                % (c('hero'), c('screen'), vid, c('ht'), E(p['h1']), E(s.ct['intro'].split('\n\n')[0]), c('stat'), len(s.items), len(s.chans), len(s.tags)))
        top = '<section class="%s"><h2>本周影单</h2>%s</section>' % (c('blk'), self.table(s.by_date[:9], True))
        chs = ''.join('<section class="%s"><div class="%s"><h2>%s</h2><a href="%s">完整影单</a></div>%s</section>'
                      % (c('blk'), c('bh'), E(ch['name']), s.u_ch(ch['slug']), self.table(ch['items'][:6])) for ch in s.chans)
        guide = '<section class="%s"><h2>%s</h2><div class="%s">%s</div><p><a href="/faq/">常见问题页</a></p></section>' % (
            c('blk'), E(s.guide_title), c('qa'), ''.join('<article><h3>%s</h3><p>%s</p></article>' % (E(q), E(a)) for q, a in s.faq))
        return hero + top + chs + guide, self.genre_band()

    def listing(self, p):
        c = self.c
        return ('<section class="%s"><h1>%s</h1><p>%s</p></section><section class="%s">%s</section>'
                % (c('ph'), E(p['h1']), E(p['lead']), c('blk'), self.table(p['items'], True))), self.genre_band()
    page_channel = page_tag = listing

    def page_detail(self, p):
        c, s, it = self.c, self.s, p['item']
        hv = p.get('video')
        media = (self.video_tag('vid', hv['src'], hv['poster'], hv['w'], hv['h'], it['title']) if hv
                 else self.img('cover', it['img'], it['title'], it['iw'], it['ih'], lazy=False))
        facts = ('<table class="%s"><caption>作品信息</caption><tbody><tr><th>频道</th><td><a href="%s">%s</a></td></tr><tr><th>题材</th><td>%s</td></tr>'
                 '<tr><th>发布</th><td>%s</td></tr>%s%s</tbody></table>'
                 % (c('spec'), s.u_ch(it['cslug']), E(it['channel']), ' '.join('<a href="%s">%s</a>' % (s.u_tag(g), E(g)) for g in it['genres']),
                    self.date(it['published']), '<tr><th>时长</th><td>%s</td></tr>' % self.mins(it['dur']) if it.get('dur') else '',
                    '<tr><th>%s</th><td>%d</td></tr>' % ('集数' if s.type == 'drama' else '话数', len(it['subs'])) if it['subs'] else ''))
        body = ''.join('<p class="%s">%s</p>' % (c('prose'), E(x)) for x in it['body'].split('\n\n') if x.strip())
        notes = ''.join('<h2>%s</h2>%s' % (E(h), ''.join('<p class="%s">%s</p>' % (c('prose'), E(x)) for x in ps)) for h, ps in it['notes'])
        subs = ''
        if it['subs']:
            lab = '分集' if s.type == 'drama' else '章节'
            subs = '<nav class="%s" aria-label="%s"><ul>%s</ul></nav>' % (c('grid'), lab, ''.join('<li><a href="%s">%s</a></li>' % (x['url'], E(x['label'])) for x in it['subs']))
        main = ('<section class="%s"><div class="%s">%s</div>%s</section><article class="%s"><h1>%s</h1><p class="%s">%s</p>%s<h2>%s</h2>%s%s'
                '<nav class="%s" aria-label="上下篇"><a href="%s">%s</a><a href="%s">%s</a></nav></article><section class="%s"><h2>相关推荐</h2>%s</section>'
                % (c('det'), c('screen'), media, facts, c('txt'), E(p['h1']), c('lede'), E(it['dek']), subs, E(it['plot_head']), body, notes,
                   c('pn'), p['prev'][0], E(p['prev'][1]), p['next'][0], E(p['next'][1]), c('blk'), self.table(p['related'][:6])))
        return main, self.genre_band()

    def page_sub(self, p):
        c, s, it, sb = self.c, self.s, p['item'], p['sub']
        if sb.get('media'):
            media = '<div class="%s">%s</div>' % (c('screen'), self.video_tag('vid', sb['media'], sb.get('img') or it['img'], sb.get('vw'), sb.get('vh'), sb['label']))
        else:
            media = '<div class="%s">%s</div>' % (c('reader'), ''.join(self.img('pg', g['url'], '%s %s 第%d页' % (it['title'], sb['label'], j + 1), g['w'], g['h'], j > 0)
                                                                    for j, g in enumerate(sb['pages'])))
        lab = '分集' if s.type == 'drama' else '章节'
        grid = '<nav class="%s" aria-label="%s"><ul>%s</ul></nav>' % (c('grid'), lab, ''.join(
            '<li><a href="%s"%s>%s</a></li>' % (x['url'], ' aria-current="page"' if x['url'] == sb['url'] else '', E(x['label'])) for x in it['subs']))
        return ('%s<article class="%s"><h1>%s</h1><p class="%s">%s</p>%s<nav class="%s" aria-label="%s"><a href="%s">%s</a><a href="%s">%s</a></nav></article>'
                % (media, c('txt'), E(p['h1']), c('prose'), E(sb['text']), grid, c('pn'), '上下集' if lab == '分集' else '上下章',
                   p['prev'][0], E(p['prev'][1]), p['next'][0], E(p['next'][1]))), self.genre_band()

    def page_faq(self, p):
        c = self.c
        return ('<section class="%s"><h1>%s</h1></section><section class="%s"><div class="%s">%s</div></section>'
                % (c('ph'), E(p['h1']), c('blk'), c('qa'), ''.join('<article><h2>%s</h2><p>%s</p></article>' % (E(q), E(a)) for q, a in p['faq']))), self.genre_band()

    def page_index(self, p):
        c, s = self.c, self.s
        secs = ''.join('<section class="%s"><div class="%s"><h2>%s</h2><a href="%s">频道页</a></div>%s</section>'
                       % (c('blk'), c('bh'), E(ch['name']), s.u_ch(ch['slug']), self.table(ch['items'])) for ch in s.chans)
        return '<section class="%s"><h1>%s</h1><p>%s</p></section>%s' % (c('ph'), E(p['h1']), E(p['lead']), secs), self.genre_band()
