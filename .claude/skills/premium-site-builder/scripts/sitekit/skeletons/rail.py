# -*- coding: utf-8 -*-
"""rail: 左侧固定边栏 + 瀑布流 — sidebar holds brand/nav/channels; main column holds everything else.
Detail pages keep the player in the main column (never in the sidebar)."""
from .base import Skeleton, E


class Rail(Skeleton):
    NAME = 'rail'
    LABEL = '左侧固定边栏+瀑布流'

    def frame(self, p, main, aside):
        c, s = self.c, self.s
        nav = ''.join('<li><a href="%s">%s</a></li>' % (u, E(n)) for n, u in self.nav_items())
        chans = ''.join('<li><a href="%s">%s<small>%d</small></a></li>' % (s.u_ch(ch['slug']), E(ch['name']), len(ch['items'])) for ch in s.chans)
        rs, email, year = self.footer_facts()
        side = ('<aside class="%s" aria-label="侧栏"><header class="%s"><a class="%s" href="/"><img src="/img/logo.svg" alt="%s" width="40" height="40">'
                '<span>%s</span></a><p>%s</p></header><nav class="%s" aria-label="主导航"><ul>%s</ul></nav>'
                '<div class="%s"><h2>频道</h2><ul>%s</ul></div>%s</aside>'
                % (c('side'), c('id'), c('logo'), E(s.name), E(s.name), E(s.ct.get('theme') or ''), c('mnav'), nav, c('chlist'), chans, aside))
        foot = ('<footer class="%s"><section><h2>相关搜索</h2><ul class="%s">%s</ul></section><section><p>反馈邮箱 <a href="mailto:%s">%s</a> ·'
                ' <a href="/latest/">最近更新</a> · <a href="/sitemap.html">内容索引</a> · <a href="/search/">站内搜索</a> · <a href="/faq/">常见问题</a> · <a href="/about/">关于本站</a></p><p>© %s %s</p></section></footer>'
                % (c('foot'), c('kw'), ''.join('<li><a href="%s">%s</a></li>' % (u, E(n)) for n, u in rs), email, email, year, E(s.name)))
        return '<div class="%s">%s<div class="%s"><main class="%s">%s</main>%s</div></div>' % (c('shell'), side, c('col'), c('main'), main, foot)

    def pin(self, it, lazy=True):
        c = self.c
        return ('<article class="%s"><a href="%s">%s<div class="%s"><h3>%s</h3><p>%s</p><span>%s · %s</span></div></a></article>'
                % (c('pin'), it['href'], self.img('pimg', it['img'], it['title'], it['iw'], it['ih'], lazy), c('pbody'),
                   E(it['title']), E(it['summary'][:42]), E(it['channel']), self.date(it['published'])))

    def wall(self, items, eager=0):
        return '<div class="%s">%s</div>' % (self.c('wall'), ''.join(self.pin(it, i >= eager) for i, it in enumerate(items)))

    def page_home(self, p):
        c, s = self.c, self.s
        hv = p.get('video')
        vid = self.video_tag('vid', hv['src'], hv['poster'], hv['w'], hv['h'], hv['label']) if hv else ''
        top = ('<section class="%s"><article class="%s"><h1>%s</h1><p>%s</p><ul class="%s">%s</ul></article><div class="%s">%s</div></section>'
               % (c('intro'), c('itext'), E(p['h1']), E(s.ct['intro'].split('\n\n')[0]), c('kw'),
                  ''.join('<li><a href="%s">%s</a></li>' % (s.u_tag(g), E(g)) for g in s.genres), c('player'), vid))
        # text rows, not a second wall: every cover already shows once in its channel section below (no repeated picture on the page)
        rows = ''.join('<li><a href="%s">%s</a><span>%s · %s</span></li>' % (it['href'], E(it['title']), E(it['channel']), self.date(it['published']))
                       for it in s.by_date[:9])
        latest = '<section class="%s"><h2>最近更新</h2><ol class="%s">%s</ol><p><a href="/latest/">全部更新</a></p></section>' % (c('blk'), c('upd'), rows)
        chs = ''.join('<section class="%s"><h2><a href="%s">%s</a></h2>%s</section>' % (c('blk'), s.u_ch(ch['slug']), E(ch['name']), self.wall(ch['items'][:6]))
                      for ch in s.chans)
        qa = ''.join('<dt>%s</dt><dd>%s</dd>' % (E(q), E(a)) for q, a in s.faq)
        guide = '<section class="%s"><h2>%s</h2><dl>%s</dl><p><a href="/faq/">常见问题页</a></p></section>' % (c('blk'), E(s.guide_title), qa)
        return top + latest + chs + guide, ''

    def listing(self, p):
        c = self.c
        return ('<section class="%s"><h1>%s</h1><p>%s</p></section><section class="%s">%s</section>'
                % (c('phead'), E(p['h1']), E(p['lead']), c('blk'), self.wall(p['items'], 3))), ''
    page_channel = page_tag = listing

    def page_detail(self, p):
        c, s, it = self.c, self.s, p['item']
        hv = p.get('video')
        media = (self.video_tag('vid', hv['src'], hv['poster'], hv['w'], hv['h'], it['title']) if hv
                 else self.img('cover', it['img'], it['title'], it['iw'], it['ih'], lazy=False))
        tags = ''.join('<li><a href="%s">%s</a></li>' % (s.u_tag(g), E(g)) for g in it['genres'])
        body = ''.join('<p class="%s">%s</p>' % (c('prose'), E(x)) for x in it['body'].split('\n\n') if x.strip())
        notes = ''.join('<section class="%s"><h2>%s</h2>%s</section>' % (c('note'), E(h), ''.join('<p class="%s">%s</p>' % (c('prose'), E(x)) for x in ps))
                        for h, ps in it['notes'])
        subs = ''
        if it['subs']:
            lab = '分集' if s.type == 'drama' else '章节'
            subs = '<nav class="%s" aria-label="%s"><ol>%s</ol></nav>' % (c('eps'), lab, ''.join('<li><a href="%s">%s</a></li>' % (x['url'], E(x['label'])) for x in it['subs']))
        pn = '<nav class="%s" aria-label="上下篇"><a href="%s">上一篇：%s</a><a href="%s">下一篇：%s</a></nav>' % (c('pn'), p['prev'][0], E(p['prev'][1]), p['next'][0], E(p['next'][1]))
        art = ('<article class="%s"><div class="%s">%s</div><h1>%s</h1><dl class="%s"><dt>频道</dt><dd><a href="%s">%s</a></dd><dt>发布</dt><dd>%s</dd>%s</dl>'
               '<ul class="%s">%s</ul><p class="%s">%s</p>%s<h2>%s</h2>%s%s%s</article>'
               % (c('doc'), c('player'), media, E(p['h1']), c('spec'), s.u_ch(it['cslug']), E(it['channel']), self.date(it['published']),
                  '<dt>时长</dt><dd>%s</dd>' % self.mins(it['dur']) if it.get('dur') else '', c('kw'), tags, c('lead'), E(it['dek']),
                  subs, E(it['plot_head']), body, notes, pn))
        rel = '<section class="%s"><h2>相关推荐</h2>%s</section>' % (c('blk'), self.wall(p['related'][:6]))
        return art + rel, ''

    def page_sub(self, p):
        c, s, it, sb = self.c, self.s, p['item'], p['sub']
        if sb.get('media'):
            media = '<div class="%s">%s</div>' % (c('player'), self.video_tag('vid', sb['media'], sb.get('img') or it['img'], sb.get('vw'), sb.get('vh'), sb['label']))
        else:
            media = '<div class="%s">%s</div>' % (c('reader'), ''.join(self.img('page', g['url'], '%s %s 第%d页' % (it['title'], sb['label'], j + 1), g['w'], g['h'], j > 0)
                                                                    for j, g in enumerate(sb['pages'])))
        lab = '分集' if s.type == 'drama' else '章节'
        subs = '<nav class="%s" aria-label="%s"><ol>%s</ol></nav>' % (c('eps'), lab, ''.join(
            '<li><a href="%s"%s>%s</a></li>' % (x['url'], ' aria-current="page"' if x['url'] == sb['url'] else '', E(x['label'])) for x in it['subs']))
        pn = '<nav class="%s" aria-label="%s"><a href="%s">%s</a><a href="%s">%s</a></nav>' % (
            c('pn'), '上下集' if lab == '分集' else '上下章', p['prev'][0], E(p['prev'][1]), p['next'][0], E(p['next'][1]))
        return ('<article class="%s">%s<h1>%s</h1><p class="%s">%s</p>%s%s</article>'
                % (c('doc'), media, E(p['h1']), c('prose'), E(sb['text']), subs, pn)), ''

    def page_faq(self, p):
        c = self.c
        return ('<section class="%s"><h1>%s</h1></section><section class="%s">%s</section>'
                % (c('phead'), E(p['h1']), c('blk'), ''.join('<article class="%s"><h2>%s</h2><p>%s</p></article>' % (c('note'), E(q), E(a)) for q, a in p['faq']))), ''

    def page_index(self, p):
        c, s = self.c, self.s
        secs = ''.join('<section class="%s"><h2><a href="%s">%s</a></h2>%s</section>' % (c('blk'), s.u_ch(ch['slug']), E(ch['name']), self.wall(ch['items'])) for ch in s.chans)
        tags = '<section class="%s"><h2>专题</h2><ul class="%s">%s</ul></section>' % (c('blk'), c('kw'), ''.join('<li><a href="%s">%s</a></li>' % (s.u_tag(t), E(t)) for t in s.tags))
        return '<section class="%s"><h1>%s</h1><p>%s</p></section>%s%s' % (c('phead'), E(p['h1']), E(p['lead']), tags, secs), ''
