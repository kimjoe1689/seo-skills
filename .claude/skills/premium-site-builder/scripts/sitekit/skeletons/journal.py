# -*- coding: utf-8 -*-
"""journal: 浅色杂志非对称分栏 — centered masthead, ruled nav, 7/5 lead + list, editorial story rows;
detail = article column (player full column width) + 300px related column (「相关影片」; 「延伸阅读」 only on comic sites)."""
from .base import Skeleton, E


class Journal(Skeleton):
    NAME = 'journal'
    LABEL = '浅色杂志非对称分栏'

    def frame(self, p, main, aside):
        c, s = self.c, self.s
        nav = ''.join('<li><a href="%s">%s</a></li>' % (u, E(n)) for n, u in self.nav_items())
        rs, email, year = self.footer_facts()
        head = ('<header class="%s"><p class="%s">%s · %s</p><a class="%s" href="/">%s</a><nav class="%s" aria-label="主导航"><ul>%s</ul></nav></header>'
                % (c('mast'), c('dateline'), self.date(s.today), E(s.ct.get('theme') or ''), c('title'), E(s.name), c('rule'), nav))
        foot = ('<footer class="%s"><div class="%s"><section><h2>相关搜索</h2><p>%s</p></section><section><h2>编辑部</h2>'
                '<p>来信：<a href="mailto:%s">%s</a></p><p><a href="/latest/">最近更新</a> · <a href="/sitemap.html">内容索引</a> · <a href="/search/">站内搜索</a> · <a href="/faq/">常见问题</a> · <a href="/about/">关于本站</a></p><p>© %s %s</p></section></div></footer>'
                % (c('foot'), c('page'), ' / '.join('<a href="%s">%s</a>' % (u, E(n)) for n, u in rs), email, email, year, E(s.name)))
        return '%s<div class="%s %s"><main class="%s">%s</main><aside class="%s">%s</aside></div>%s' % (
            head, c('page'), c('split'), c('main'), main, c('aside'), aside, foot)

    def story(self, it, lazy=True, big=False):
        c = self.c
        return ('<article class="%s"><a class="%s" href="%s">%s</a><div><p class="%s">%s</p><h3><a href="%s">%s</a></h3><p>%s</p>%s</div></article>'
                % (c('big' if big else 'story'), c('thumb'), it['href'], self.img('timg', it['img'], it['title'], it['iw'], it['ih'], lazy),
                   c('kick'), E(it['genres'][0]), it['href'], E(it['title']), E(it['summary']), self.date(it['published'])))

    def further(self, items, title=None):
        c = self.c
        title = title or ('延伸阅读' if self.s.type == 'comic' else '相关影片')
        return '<section class="%s"><h2>%s</h2><ol>%s</ol></section>' % (c('further'), title, ''.join(
            '<li><a href="%s">%s</a><span>%s</span></li>' % (it['href'], E(it['title']), E(it['channel'])) for it in items))

    def topics(self):
        s = self.s
        return '<section class="%s"><h2>专题</h2><ul>%s</ul></section>' % (self.c('further'), ''.join(
            '<li><a href="%s">%s</a><span>%d 部</span></li>' % (s.u_tag(t), E(t), len(s.tags[t])) for t in s.tags))

    def page_home(self, p):
        c, s = self.c, self.s
        hv = p.get('video')
        vid = self.video_tag('vid', hv['src'], hv['poster'], hv['w'], hv['h'], hv['label']) if hv else ''
        lead = ('<section class="%s"><div class="%s">%s</div><article class="%s"><p class="%s">本期主推</p><h1>%s</h1>%s</article></section>'
                % (c('lead'), c('leadmedia'), vid, c('leadtext'), c('kick'), E(p['h1']),
                   ''.join('<p>%s</p>' % E(x) for x in s.ct['intro'].split('\n\n') if x.strip())))
        latest = '<section class="%s"><h2>最新文章</h2>%s</section>' % (c('sect'), ''.join(self.story(it, i > 1, i == 0) for i, it in enumerate(s.by_date[:5])))
        chs = ''.join('<section class="%s"><h2><a href="%s">%s</a></h2><div class="%s">%s</div></section>'
                      % (c('sect'), s.u_ch(ch['slug']), E(ch['name']), c('cols'), ''.join(self.story(it) for it in ch['items'][:4])) for ch in s.chans)
        guide = '<section class="%s"><h2>%s</h2>%s<p><a href="/faq/">常见问题页 →</a></p></section>' % (
            c('sect'), E(s.guide_title), ''.join('<h3>%s</h3><p>%s</p>' % (E(q), E(a)) for q, a in s.faq))
        return lead + latest + chs + guide, self.topics() + self.further(s.by_date[5:11], '编辑推荐')

    def listing(self, p):
        c = self.c
        return ('<section class="%s"><h1>%s</h1><p>%s</p></section><section class="%s">%s</section>'
                % (c('phead'), E(p['h1']), E(p['lead']), c('sect'), ''.join(self.story(it, i > 1) for i, it in enumerate(p['items'])))), self.topics()
    page_channel = page_tag = listing

    def page_detail(self, p):
        c, s, it = self.c, self.s, p['item']
        hv = p.get('video')
        media = (self.video_tag('vid', hv['src'], hv['poster'], hv['w'], hv['h'], it['title']) if hv
                 else self.img('cover', it['img'], it['title'], it['iw'], it['ih'], lazy=False))
        body = ''.join('<p class="%s">%s</p>' % (c('prose'), E(x)) for x in it['body'].split('\n\n') if x.strip())
        notes = ''.join('<h2>%s</h2>%s' % (E(h), ''.join('<p class="%s">%s</p>' % (c('prose'), E(x)) for x in ps)) for h, ps in it['notes'])
        tags = ' '.join('<a href="%s">#%s</a>' % (s.u_tag(g), E(g)) for g in it['genres'])
        subs = ''
        if it['subs']:
            lab = '分集' if s.type == 'drama' else '章节'
            subs = '<nav class="%s" aria-label="%s"><ul>%s</ul></nav>' % (c('toc'), lab, ''.join('<li><a href="%s">%s</a></li>' % (x['url'], E(x['label'])) for x in it['subs']))
        art = ('<article class="%s"><p class="%s"><a href="%s">%s</a> · %s%s</p><h1>%s</h1><p class="%s">%s</p><figure class="%s">%s</figure>'
               '<p class="%s">%s</p><h2>%s</h2>%s%s%s<nav class="%s" aria-label="上下篇"><a href="%s">← %s</a><a href="%s">%s →</a></nav></article>'
               % (c('art'), c('kick'), s.u_ch(it['cslug']), E(it['channel']), self.date(it['published']),
                  ' · %s' % self.mins(it['dur']) if it.get('dur') else '', E(p['h1']), c('dek'), E(it['dek']), c('fig'), media,
                  c('tagl'), tags, E(it['plot_head']), body, notes, subs, c('pn'), p['prev'][0], E(p['prev'][1]), p['next'][0], E(p['next'][1])))
        rel = '<section class="%s"><h2>相关推荐</h2><div class="%s">%s</div></section>' % (c('sect'), c('cols'), ''.join(self.story(x) for x in p['related'][:6]))
        return art + rel, self.further(p['related'][:5]) + self.topics()

    def page_sub(self, p):
        c, s, it, sb = self.c, self.s, p['item'], p['sub']
        if sb.get('media'):
            media = '<figure class="%s">%s</figure>' % (c('fig'), self.video_tag('vid', sb['media'], sb.get('img') or it['img'], sb.get('vw'), sb.get('vh'), sb['label']))
        else:
            media = '<div class="%s">%s</div>' % (c('reader'), ''.join(self.img('pg', g['url'], '%s %s 第%d页' % (it['title'], sb['label'], j + 1), g['w'], g['h'], j > 0)
                                                                    for j, g in enumerate(sb['pages'])))
        lab = '分集' if s.type == 'drama' else '章节'
        toc = '<nav class="%s" aria-label="%s"><ul>%s</ul></nav>' % (c('toc'), lab, ''.join(
            '<li><a href="%s"%s>%s</a></li>' % (x['url'], ' aria-current="page"' if x['url'] == sb['url'] else '', E(x['label'])) for x in it['subs']))
        return ('<article class="%s"><h1>%s</h1><p class="%s">%s</p>%s%s<nav class="%s" aria-label="%s"><a href="%s">← %s</a><a href="%s">%s →</a></nav></article>'
                % (c('art'), E(p['h1']), c('dek'), E(sb['text']), media, toc, c('pn'), '上下集' if lab == '分集' else '上下章',
                   p['prev'][0], E(p['prev'][1]), p['next'][0], E(p['next'][1]))), self.topics()

    def page_faq(self, p):
        c = self.c
        return ('<article class="%s"><h1>%s</h1>%s</article>' % (c('art'), E(p['h1']), ''.join(
            '<section class="%s"><h2>%s</h2><p class="%s">%s</p></section>' % (c('qa'), E(q), c('prose'), E(a)) for q, a in p['faq']))), self.topics()

    def page_index(self, p):
        c, s = self.c, self.s
        secs = ''.join('<section class="%s"><h2><a href="%s">%s</a></h2><div class="%s">%s</div></section>'
                       % (c('sect'), s.u_ch(ch['slug']), E(ch['name']), c('cols'), ''.join(self.story(it) for it in ch['items'])) for ch in s.chans)
        return '<section class="%s"><h1>%s</h1><p>%s</p></section>%s' % (c('phead'), E(p['h1']), E(p['lead']), secs), self.topics()
