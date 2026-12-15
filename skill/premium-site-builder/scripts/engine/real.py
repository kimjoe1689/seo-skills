# -*- coding: utf-8 -*-
"""真实内容模式：把AI写好的内容清单渲染进独立模板，输出整站。"""
import os, re, shutil, json, html as _html
from urllib.parse import quote, unquote
from . import core
from . import macro
from .core import HEADS, MODS, ASIDE, POOL, TYPES_DIR

REAL_CSS = """
~prose~{color:$tx$;font-size:15px;line-height:1.95;margin:12px 0}
~pn~{display:flex;justify-content:space-between;gap:12px;margin:18px 0}
~pn~ a{display:block;flex:1;padding:10px 14px;border:1px solid $ln$;border-radius:$rd$;background:$sf$;font-size:13px}
~pn~ a:hover{border-color:$ac$;color:$ac$}
~pn~ a:last-child{text-align:right}
~player~{display:block;width:100%}
video~player~{background:#000}
~info~ ~tags~{margin:8px 0 12px}
~tabbar~ ul{grid-template-columns:repeat(4,1fr)}
~prose~ + ~prose~{margin-top:8px}
~chnav~ ul{display:flex;flex-wrap:wrap;gap:8px}
~chnav~ a{display:block;padding:8px 14px;border:1px solid $ln$;border-radius:$rd$;background:$sf$;font-size:14px}
~chnav~ a:hover{border-color:$ac$;color:$ac$}
~chnav~ small{display:block;color:$mu$;font-size:12px}
~sdesc~{color:$mu$;font-size:13px;line-height:1.8;margin:-6px 0 12px}
~more~{margin-top:12px;font-size:13px}
~more~ a{color:$ac$}
~contact~{margin-top:16px;font-size:12px;color:$mu$;line-height:1.9}
~contact~ strong{display:block;color:$tx$;font-family:$fd$;font-size:14px;margin-bottom:2px}
~foot~ ~tags~{margin-top:14px}
~foot~ ~tags~ strong{display:block;font-size:13px;margin-bottom:6px}
~foot~ ~tags~ a{background:transparent;border:1px solid currentColor;opacity:.8;color:inherit}
~txt~ h3{color:$tx$;font-size:14px;margin:12px 0 4px}
"""


def _baidu_tongji_id():
    env = os.environ.get('BAIDU_TONGJI_ID')
    if env:
        return env.strip()
    cfg = os.environ.get('SEO_CONFIG') or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'config.json')
    cfg = os.path.abspath(cfg)
    if os.path.isfile(cfg):
        try:
            return (json.load(open(cfg, encoding='utf-8')).get('baidu_tongji_id') or '').strip()
        except Exception:
            return ''
    return ''


TONGJI_ID = _baidu_tongji_id()
TONGJI = ('<script>' + chr(10) + 'var _hmt = _hmt || [];' + chr(10) + '(function() {' + chr(10) + '  var hm = document.createElement("script");' + chr(10)
          + '  hm.src = "https://hm.baidu.com/hm.js?%s";' % TONGJI_ID + chr(10) + '  var s = document.getElementsByTagName("script")[0]; ' + chr(10)
          + '  s.parentNode.insertBefore(hm, s);' + chr(10) + '})();' + chr(10) + '</script>') if TONGJI_ID else ''


def E(s):
    return _html.escape(str(s), quote=True)


def u_item(tp, iid): return '/%s/%s/' % (tp, iid)
def u_ch(slug): return '/channel/%s/' % slug
def u_tag(t): return '/tag/%s/' % quote(t, safe='')
def fpath(url):
    p = unquote(url).lstrip('/')
    return p + 'index.html' if (p == '' or p.endswith('/')) else p


def han(s):
    return len(re.findall(r'[一-鿿]', s or ''))


def load_and_validate(content, assets, tp, strict=True, min_channels=4, min_items=4, min_body=380, min_intro=150):
    errs = []
    need = lambda k: content.get(k) or errs.append('缺少字段 ' + k)
    for k in ('line', 'name', 'domain', 'desc', 'intro', 'theme', 'channels'): need(k)
    if errs: return None, errs
    line = content['line']
    if not content['desc'].startswith(line): errs.append('desc 必须以完整原行开头')
    if han(content['intro']) < min_intro: errs.append('intro 汉字 %d < %d' % (han(content['intro']), min_intro))
    chans = content['channels']
    if len(chans) < min_channels: errs.append('频道数 %d < %d' % (len(chans), min_channels))
    ids = set(); titles = set(); slugs = set(); total = 0
    for ch in chans:
        for k in ('name', 'slug', 'items'):
            if not ch.get(k): errs.append('频道缺少 ' + k)
        if not re.fullmatch(r'[a-z0-9-]+', ch.get('slug', '')): errs.append('频道 slug 需为小写字母数字横线: %s' % ch.get('slug'))
        if ch.get('slug') in slugs: errs.append('频道 slug 重复 ' + ch.get('slug'))
        slugs.add(ch.get('slug'))
        its = ch.get('items') or []
        if len(its) < min_items: errs.append('频道「%s」仅 %d 条 < %d' % (ch.get('name'), len(its), min_items))
        total += len(its)
        for it in its:
            t = it.get('title', '?')
            for k in ('id', 'title', 'cover', 'summary', 'body', 'tags', 'date'):
                if not it.get(k): errs.append('「%s」缺少 %s' % (t, k))
            if not re.fullmatch(r'[a-z0-9-]+', it.get('id', '')): errs.append('「%s」id 需为小写字母数字横线' % t)
            if it.get('id') in ids: errs.append('id 重复 ' + it.get('id'))
            ids.add(it.get('id'))
            if t in titles: errs.append('标题重复 ' + t)
            titles.add(t)
            if han(it.get('body')) < min_body: errs.append('「%s」正文汉字 %d < %d' % (t, han(it.get('body')), min_body))
            if len(it.get('tags') or []) < 2: errs.append('「%s」标签 < 2' % t)
            if it.get('cover') and not os.path.exists(os.path.join(assets, it['cover'])): errs.append('封面不存在 ' + it['cover'])
            if tp == 'drama':
                eps = it.get('episodes') or []
                if len(eps) < 4: errs.append('「%s」分集 %d < 4' % (t, len(eps)))
                for e in eps:
                    if not e.get('media') or not os.path.exists(os.path.join(assets, e['media'])): errs.append('「%s」分集媒体不存在 %s' % (t, e.get('media')))
            if tp == 'comic':
                chs = it.get('chapters') or []
                if len(chs) < 4: errs.append('「%s」章节 %d < 4' % (t, len(chs)))
                for c_ in chs:
                    if not c_.get('pages'): errs.append('「%s」章节无页面' % t)
                    for pg in c_.get('pages') or []:
                        if not os.path.exists(os.path.join(assets, pg)): errs.append('页面图片不存在 ' + pg)
            if tp == 'video' and it.get('media') and not os.path.exists(os.path.join(assets, it['media'])): errs.append('视频不存在 ' + it['media'])
    if total < 16: errs.append('全站内容 %d < 16' % total)
    kws = []
    for f in re.split(r'[|,，]\s*', line):
        f = f.strip()
        if f and f not in kws: kws.append(f)
    cnt = {k: 0 for k in kws}
    for ch in chans:
        for it in ch.get('items') or []:
            for t in it.get('tags') or []:
                if t in cnt: cnt[t] += 1
    for k, n in cnt.items():
        if n < 4: errs.append('关键词「%s」只在 %d 条内容的 tags 中出现 (<4，无法生成标签页)' % (k, n))
    return content, errs



# ---------------------------------------------------------------- 标记方言: 同一视觉下换不同HTML写法, 降低300套模板的结构重复
WKL = ['', 'span', 'div', 'bdi', 'data', 'section', 'article']
DIM = [('co', ['article', 'li', 'div', 'section']), ('cf', ['figure', 'div']), ('b1', ['span', 'b', 'i', 'em', 'mark', 'small', 'u']),
       ('b2', ['span', 'b', 'i', 'em', 'mark', 'small', 'u']), ('mt', ['p', 'div']), ('wpg', WKL), ('wtg', WKL), ('wvd', WKL), ('gc', ['section', 'div']),
       ('sh', ['', 'span', 'div', 'bdi', 'data', 'section', 'article'] + ['header']), ('sb', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('fw', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('nb', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']),
       ('ci', [0, 1]), ('mi', [0, 1, 2]), ('pi', [0, 1]), ('rn', ['span', 'b', 'i', 'em', 'small']), ('tw', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']),
       ('hd', list(range(60))), ('bt', ['p', 'div']), ('bs', ['span', 'b', 'i']), ('fb', ['br', 'span', 'div', 'data']),
       ('wnl', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('wtl', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('wcl', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('wcn', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('wfl', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('wqa', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('wtp', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']),
       ('wrr', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('whg', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('wmn', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('whd', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('wnt', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('wft', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']), ('wtx', ['', 'span', 'div', 'bdi', 'data', 'section', 'article']),
       ('wbr', ['', 'span', 'bdi', 'data']), ('hx', list(range(256)))]
CARD_DIMS = ('co', 'cf', 'b1', 'b2', 'mt', 'wpg', 'wtg', 'ci', 'mi', 'pi')
_DT = None


def dialect_table():
    global _DT
    if _DT is None:
        import json as _jj
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dialect_table.json')
        if os.path.exists(path):
            raw = _jj.load(open(path, encoding='utf-8'))
            _DT = {(k.split('|')[0], int(k.split('|')[1])): v for k, v in raw.items()}
            return _DT
        import numpy as _np
        rng = _np.random.RandomState(20261112)
        keys = [(t, i) for t in ('video', 'comic', 'drama') for i in range(1, 101)]
        sizes = _np.array([len(o) for _, o in DIM])
        wts = _np.array([3.0 if n in CARD_DIMS else 1.0 for n, _ in DIM])
        got = {}
        chosen = _np.zeros((0, len(DIM)), dtype=int)
        for key in keys:
            cand = (rng.rand(3000, len(DIM)) * sizes).astype(int)
            if len(chosen):
                dist = ((cand[:, None, :] != chosen[None, :, :]) * wts).sum(axis=2)
                score = dist.min(axis=1) + 0.01 * dist.mean(axis=1)
            else:
                score = _np.zeros(len(cand))
            v = cand[int(score.argmax())]
            chosen = _np.vstack([chosen, v])
            got[key] = tuple(int(x) for x in v)
        _DT = {k: {n: DIM[j][1][v[j]] for j, (n, _) in enumerate(DIM)} for k, v in got.items()}
        _jj.dump({'%s|%d' % k: v for k, v in _DT.items()}, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
    return _DT


def dialect_for(tp, idx):
    if idx >= 1001:
        _p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dialect_rich.json')
        if os.path.exists(_p):
            import json as _jr
            _d = _jr.load(open(_p, encoding='utf-8')).get('%s|%d' % (tp, idx))
            if _d: return _d
        import random as _r
        r = _r.Random('rich-%s-%d' % (tp, idx))
        return {n: r.choice(o) for n, o in DIM}
    return dialect_table()[(tp, idx)]


MACRO_ON = os.environ.get('MACRO_OFF') != '1'



def guide_title(tp, line):
    """Home guide heading by category (never the shared 阅读与观看说明)."""
    if tp == 'comic':
        return '漫画阅读说明'
    if tp == 'drama' or '短剧' in line:
        return '短剧观看说明'
    if '动漫' in line or '番' in line:
        return '追番与观看说明'
    return '观看说明'

class Builder:
    def __init__(self, tp, idx, content, assets, out):
        self.tp, self.idx, self.ct, self.assets, self.out = tp, idx, content, assets, out
        specs = core.get_specs(tp) if idx < 1001 else core.get_rich_specs(tp)
        self.spec = dict(specs[idx - 1 if idx < 1001 else idx - 1001])
        self.M = macro.macro_for(tp, idx) if MACRO_ON else None
        self.mused = set(); self.mforms = set()
        if self.M and self.M.get('rich'):
            self.spec['inter'] = set(x for x in self.spec['inter'] if x != 'ticker')
        if self.M:
            self.spec['nav'] = 'n1'
            self.spec['inter'] = set(x for x in self.spec['inter'] if x not in ('slider', 'drawer', 'reveal', 'tilt', 'spot'))
        self.S = core.make_site(tp, idx, self.spec, self.spec['seed'], build=False)
        self.c = self.S.c
        self.D = dialect_for(tp, idx)
        self.P = POOL[tp]
        H = dict(HEADS[self.spec['head']])
        if H['brand'] != 'p': H['brand'] = 'p'
        H['hero'] = 'h1'
        self.H = H
        self.line = content['line']
        self.main = content['name']
        self.sdesc = content['desc'][len(content['line']):].lstrip('，, ') or content['name']
        self.domain = content['domain']
        self.items = []
        self.chans = []
        for ch in content['channels']:
            lst = []
            for it in ch['items']:
                ext = os.path.splitext(it['cover'])[1].lower() or '.jpg'
                d = dict(it); d['channel'] = ch['name']; d['cslug'] = ch['slug']; d['img'] = it['id'] + ext
                d['href'] = u_item(tp, it['id'])
                lst.append(d); self.items.append(d)
            self.chans.append(dict(name=ch['name'], slug=ch['slug'], desc=ch.get('desc', ''), items=lst))
        self.by_date = sorted(self.items, key=lambda x: x['date'], reverse=True)
        chnames = {x['name'] for x in self.chans}
        tagmap = {}
        for it in self.items:
            for t in it['tags']: tagmap.setdefault(t, []).append(it)
        self.tagcount = {t: len(v) for t, v in tagmap.items()}
        # 与频道同名的标签不单独建标签页（直接指向频道页）
        self.tags = {t: v for t, v in tagmap.items() if len(v) >= 4 and t not in chnames and '/' not in t}
        num, den = [int(x) for x in self.spec['ratio'].split('/')]
        self.S.W = 600; self.S.H = int(round(600 * den / num))
        self.pages = {}
        self.lastmod = {}

    # ---------- 基础
    @property
    def fields(self):
        out = []
        for f in re.split(r'[|,，]\s*', self.line):
            f = f.strip()
            if f and f not in out: out.append(f)
        return out

    def taglink(self, t):
        for ch in self.chans:
            if ch['name'] == t: return u_ch(ch['slug'])
        if t in self.tags: return u_tag(t)
        return None

    def kwlist(self):
        """相关搜索 = 原行字段 + 频道名 + 画面话题词（与参考站一致）"""
        out = []; seen = set()
        for f in self.fields:
            if f in self.tags and f not in seen: out.append((f, u_tag(f))); seen.add(f)
        for ch in self.chans:
            if ch['name'] not in seen: out.append((ch['name'], u_ch(ch['slug']))); seen.add(ch['name'])
        for t in sorted(self.tags, key=lambda x: (-len(self.tags[x]), x)):
            if t not in seen: out.append((t, u_tag(t))); seen.add(t)
        return out

    def title_of(self, x):
        ht = self.ct.get('home_title')
        if ht and x == self.ct.get('theme'): return ht
        return '%s-%s' % (self.line, x)
    def desc(self, extra=''): return self.line + '，' + (extra or self.sdesc)
    def img(self, it): return '/img/' + it['img']

    def card(self, it, mode=None, num=None, ctx='list'):
        c = self.c; v = mode or self.spec['card']; H = self.H; D = self.D
        t = it['title']
        im = '<img src="%s" alt="%s" width="%d" height="%d" loading="lazy">' % (self.img(it), E(t), self.S.W, self.S.H)
        if D['pi']: im = '<picture>%s</picture>' % im
        tagh = '<%s class="%s">%s</%s>' % (D['b1'], c('tag'), E(it['channel']), D['b1'])
        badge = it.get('badge') or (('%d集' % len(it['episodes'])) if it.get('episodes') else (('%d章' % len(it['chapters'])) if it.get('chapters') else ''))
        durh = '<%s class="%s">%s</%s>' % (D['b2'], c('dur'), E(badge), D['b2']) if badge else ''
        cap = '<%s class="%s">%s</%s>' % (H['card'], c('cap'), ('<span>%s</span>' % E(t)) if D['ci'] else E(t), H['card'])
        mtx = ['%s · %s' % (E(it['channel']), it['date']), '<span>%s</span> · <span>%s</span>' % (E(it['channel']), it['date']),
               '%s · <em>%s</em>' % (E(it['channel']), it['date'])][D['mi']]
        meta = '<%s class="%s">%s</%s>' % (D['mt'], c('meta'), mtx, D['mt'])
        numh = '<span class="%s">%02d</span>' % (c('num'), num) if (v == 'frm' and num) else ''
        a = '<a href="%s" title="%s">' % (it['href'], E(t))
        F = D['cf']
        fg = lambda body: '<%s class="%s">%s</%s>' % (F, c('fig'), body, F)
        pic = self.iw('wpg', im + tagh + durh + numh)
        if v == 'ovl':
            inner = fg(self.iw('wpg', im + tagh + durh) + self.iw('wtg', cap + meta))
        elif v == 'tlt':
            inner = self.iw('wtg', cap) + fg(pic) + self.iw('wtg', meta)
        elif v == 'sid':
            hg = '<hgroup>%s</hgroup>' % self.iw('wtg', cap + meta)
            inner = fg(pic) + hg
        else:
            inner = fg(pic) + self.iw('wtg', cap + meta)
        o = D['co'] if ctx == 'list' else 'article'
        return '<%s class="%s" data-cat="%s" data-t="%s">%s%s</a></%s>' % (o, c('card'), E(it['channel']), E(t), a, inner, o)

    def cards(self, lst, **kw): return ''.join(self.card(it, num=i + 1, **kw) for i, it in enumerate(lst))
    def iw(self, key, html):
        t = self.D.get(key, '')
        return '<%s data-w>%s</%s>' % (t, html, t) if t and html else html

    def box(self, role, inner):
        t = 'ul' if self.D['co'] == 'li' else self.D['gc']
        h = '<%s class="%s">%s</%s>' % (t, self.c(role), inner, t)
        return h if self.D['co'] == 'article' else '<article data-w>%s</article>' % h

    def grid(self, lst): return self.box('grid', self.cards(lst))
    def rail(self, lst): return self.box('rail', self.cards(lst))

    def sech(self, title, more=None, sid=None):
        idh = ' id="%s"' % sid if sid else ''
        mh = '<a href="%s">更多 ›</a>' % more if more else ''
        if title in ('精选榜单', '频道导览', '相关搜索', '编辑精选', '精选专题', '为你推荐', '更新时间线', '今日焦点') and self.line not in title: title = self.line + title
        h = '<%s class="%s"%s>%s%s</%s>' % (self.H['sec'], self.c('sech'), idh, E(title), mh, self.H['sec'])
        return self.iw('sh', h)

    def sec(self, title, body, sid=None, more=None):
        body = self.iw('sb', body)
        return '<section class="%s %s">%s%s</section>' % (self.c('sec'), self.c('wrap'), self.sech(title, more, sid), body)

    def chips(self, stick=False):
        c = self.c
        cats = ['全部'] + [x['name'] for x in self.chans]
        li = ''.join('<li>%s</li>' % self.iw('wcl', '<button type="button" class="%s%s" data-f="%s">%s</button>' % (c('chip'), ' ' + c('on') if i == 0 else '', E(x), E(x))) for i, x in enumerate(cats))
        ul = '<ul>%s</ul>' % li
        ul = self.iw('tw', ul)
        return '<nav class="%s%s" aria-label="频道筛选">%s</nav>' % (c('chips'), ' ' + c('stick') if stick else '', ul)

    def tagsm(self, label='相关搜索', strong=False):
        li = ''.join('<li>%s</li>' % self.iw('wtl', '<a href="%s">%s</a>' % (u, E(t))) for t, u in self.kwlist())
        head = '<strong>%s</strong>' % label if strong else ''
        ul = '<ul>%s</ul>' % li
        ul = self.iw('tw', ul)
        return '<nav class="%s" aria-label="%s">%s%s</nav>' % (self.c('tags'), label, head, ul)

    def chnav(self):
        li = ''.join('<li>%s</li>' % self.iw('wcn', '<a href="%s">%s<small>%d 部作品</small></a>' % (u_ch(ch['slug']), E(ch['name']), len(ch['items']))) for ch in self.chans)
        ul = '<ul>%s</ul>' % li
        ul = self.iw('tw', ul)
        return '<nav class="%s" aria-label="频道导览">%s</nav>' % (self.c('chnav'), ul)

    def rank(self, lst):
        c = self.c; H = self.H
        rows = ''
        for i, it in enumerate(lst):
            rows += ('<li class="%s" data-cat="%s" data-t="%s"><a href="%s"><%s class="%s">%d</%s><figure class="%s"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy"></figure><hgroup><%s class="%s">%s</%s><p class="%s">%s · %s</p></hgroup></a></li>'
                     % (c('rankrow'), E(it['channel']), E(it['title']), it['href'], self.D['rn'], c('num'), i + 1, self.D['rn'], c('fig'), self.img(it), E(it['title']), self.S.W, self.S.H, H['card'], c('cap'), E(it['title']), H['card'], c('meta'), E(it['channel']), it['date']))
        if self.D['wrr']:
            t_ = self.D['wrr']
            rows = rows.replace('"><a href="', '"><%s data-w><a href="' % t_).replace('</a></li>', '</a></%s></li>' % t_)
        return '<ol class="%s">%s</ol>' % (c('rank'), rows)

    def topics(self):
        c = self.c; H = self.H; out = ''
        tps = self.ct.get('topics')
        srcs = []
        if tps:
            byid = {i['id']: i for i in self.items}
            for tp_ in tps: srcs.append((tp_['name'], tp_.get('desc', ''), [byid[x] for x in tp_['item_ids'] if x in byid], '/sitemap.html'))
        else:
            for ch in self.chans[:3]: srcs.append((ch['name'] + '专题', ch['desc'] or ch['items'][0]['summary'], ch['items'], u_ch(ch['slug'])))
        for name, d, its, href in srcs:
            lis = ''.join('<li><a href="%s"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy"><span>%s</span></a></li>' % (x['href'], self.img(x), E(x['title']), self.S.W, self.S.H, E(x['title'])) for x in its)
            out += ('<article><a href="%s"><figure class="%s"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy"></figure></a><header><%s>%s</%s><p>%s</p></header><ul>%s</ul></article>'
                    % (href, c('fig'), self.img(its[0]), E(name), self.S.W, self.S.H, H['card'], E(name), H['card'], E(d), lis))
        return '<section class="%s">%s</section>' % (c('topic'), out)

    def portal(self):
        c = self.c; H = self.H; out = ''
        for ch in self.chans[:8]:
            its = ch['items']
            lis = ''.join('<li><a href="%s">%s</a></li>' % (x['href'], E(x['title'])) for x in its[1:7])
            out += ('<article><%s>%s<a href="%s">更多</a></%s><a href="%s"><figure class="%s"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy"></figure></a><ul>%s</ul></article>'
                    % (H['card'], E(ch['name']), u_ch(ch['slug']), H['card'], its[0]['href'], c('fig'), self.img(its[0]), E(its[0]['title']), self.S.W, self.S.H, lis))
        return '<section class="%s">%s</section>' % (c('portal'), out)

    def tiles(self):
        out = ''.join('<a href="%s"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy"><strong>%s</strong><small>共 %d 条</small></a>' % (u_ch(ch['slug']), self.img(ch['items'][0]), E(ch['name']), self.S.W, self.S.H, E(ch['name']), len(ch['items'])) for ch in self.chans)
        return '<nav class="%s" aria-label="频道导航">%s</nav>' % (self.c('tiles'), out)

    def timeline(self):
        lis = ''.join('<li><time datetime="%s">%s</time>%s</li>' % (it['date'], it['date'], self.card(it, mode='sid', ctx='x')) for it in self.by_date[:8])
        return '<ol class="%s">%s</ol>' % (self.c('tl'), lis)

    def mag(self):
        c = self.c; H = self.H; f = self.by_date[0]
        feat = ('<article class="%s"><a href="%s"><figure class="%s"><img src="%s" alt="%s" width="%d" height="%d"></figure><%s>%s</%s><p>%s</p></a></article>'
                % (c('card'), f['href'], c('fig'), self.img(f), E(f['title']), self.S.W, self.S.H, H['card'], E(f['title']), H['card'], E(f['summary'])))
        lis = ''.join('<li><a href="%s"><span class="%s">%s · %s</span><br>%s</a></li>' % (x['href'], c('meta'), E(x['channel']), x['date'], E(x['title'])) for x in self.by_date[1:6])
        return '<section class="%s">%s<ul>%s</ul></section>' % (c('mag'), feat, lis)

    def duo(self):
        c = self.c
        eds = '<section class="%s">%s%s</section>' % (c('ed'), self.card(self.by_date[5], mode='blw', ctx='x'), ''.join(self.card(x, mode='sid', ctx='x') for x in self.by_date[6:10]))
        return ('<section class="%s %s"><section class="%s"><section>%s%s</section><section>%s%s</section></section></section>'
                % (c('sec'), c('wrap'), c('duo'), self.sech('精选榜单', None, 'rank'), self.rank(self.by_date[:5]), self.sech('编辑精选', None, 'topic'), eds))

    def wallgrid(self): return self.box('wallgrid', ''.join(self.card(it, mode='ovl') for it in self.by_date[:20]))
    def feed(self): return self.box('feed', ''.join(self.card(it, mode='sid') for it in self.by_date[:10]))

    def faq_qa(self):
        n = len(self.chans); per = min(len(c_['items']) for c_ in self.chans); L = self.line
        names = '、'.join(ch['name'] for ch in self.chans[:5])
        if self.tp == 'comic':
            qa = [('作品以什么形式呈现？', '每部作品四章、每章三页插画，配本站新写的逐章文字说明。故事为AI辅助创作的虚构内容，画面为AI生成的插画，不是既有漫画原章。'),
                  ('如何继续找到相近作品？', '%d 个频道各自至少列出 %d 部作品，详情页标签与页脚相关搜索都指向本站实际内容。浏览器允许本机存储时可记住阅读位置。' % (n, per))]
        elif self.tp == 'drama':
            qa = [('短剧以什么形式呈现？', '每部剧四集，每集由一幅AI生成画面制作十秒无声动效，配本站新写的分集剧情说明。画面缓慢推近用于观看细节，剧情和人物均为虚构。'),
                  ('如何继续找到相近作品？', '%d 个频道各自至少列出 %d 部作品，详情页标签与页脚相关搜索都指向本站实际内容。' % (n, per))]
        else:
            qa = [('短片以什么形式呈现？', '每部由一幅本地图像制作十秒无声动效，配本站新写的中文说明和画面片笺。图片的缓慢推近用于观看细节，不代表画面中人物正在进行连续拍摄的动作。'),
                  ('如何继续找到相近作品？', '%d 个频道各自至少列出 %d 部作品，详情页标签与页脚相关搜索都指向本站实际内容。' % (n, per))]
        qa.insert(0, ('%s是什么？' % L, '%s官网（%s）是一处按频道整理的内容聚合站，目前设有%s共 %d 个频道，每个频道至少 %d 部作品，均配有本站原创的文字说明。' % (L, self.domain, names, n, per)))
        qa.append(('在%s可以看到哪些内容？' % L, '%s按频道整理内容，可从首页的频道导览进入%s，也可在内容索引或相关搜索里按标签查找。' % (L, names)))
        return qa

    def faq(self):
        return '<h2>%s%s</h2>' % (E(self.line), guide_title(self.tp, self.line)) + ''.join(self.iw('wqa', '<h3>%s</h3><p>%s</p>' % (E(q), E(a))) for q, a in self.faq_qa())

    def textm(self):
        paras = ''.join(self.iw('wtp', '<p>%s</p>' % E(p)) for p in self.ct['intro'].split('\n\n') if p.strip())
        return ('<section class="%s %s">%s</section>'
                % (self.c('sec'), self.c('wrap'), self.iw('wtx', '<article class="%s"><h2>关于%s</h2>%s</article><article class="%s">%s</article>'
                                                      % (self.c('txt'), E(self.ct['name']), paras, self.c('txt'), self.faq()))))

    # ---------- Hero
    def hvid(self, it):
        """首屏可点击播放的视频(opt-in: content.json 里 hero_video=true)。视频站用 media, 短剧用第1集。"""
        if not self.ct.get('hero_video'): return ''
        m = it.get('media') if self.tp == 'video' else ((it.get('episodes') or [{}])[0].get('media') if self.tp == 'drama' else None)
        if not m: return ''
        return ('<figure class="%s" id="hero-video">%s</figure>'
                % (self.c('fig'), self.iw('wvd', '<video controls playsinline preload="metadata" poster="%s" aria-label="%s"><source src="/media/%s" type="video/mp4"></video>' % (self.img(it), E(it['title']), os.path.basename(m)))))

    def hero(self):
        c = self.c; sp = self.spec; v = sp['hero']; T = self.H['hero']
        kick = '<span class="%s">%s</span>' % (c('kicker'), E(self.ct['kicker'])) if self.ct.get('kicker') else ''
        title = '<%s>%s</%s>' % (T, E(self.title_of(self.ct['theme'])), T)
        sub = '<p>%s</p>' % E(self.sdesc)
        btns = '<a class="%s" href="/sitemap.html">浏览全部</a><a class="%s" href="%s">%s</a>' % (c('btn'), c('btn2'), u_ch(self.chans[0]['slug']), E(self.chans[0]['name']))
        top = self.by_date[0]
        himg = '<figure class="%s"><img src="%s" alt="%s" width="%d" height="%d"></figure>' % (c('fig'), self.img(top), E(top['title']), self.S.W, self.S.H)
        hv = self.hvid(top)
        if hv:
            himg = hv
            btns += '<a class="%s" href="#hero-video" onclick="var v=document.querySelector(&#39;#hero-video video&#39;);if(v){v.play();}">▶ 立即播放</a>' % c('btn2')
        if v == 'split': return '<section class="%s"><div class="%s"><article class="%s">%s%s%s%s</article>%s</div></section>' % (c('hero'), c('wrap'), c('herotxt'), kick, title, sub, btns, himg)
        if v == 'full': return '<section class="%s">%s<div class="%s"><article class="%s">%s%s%s%s</article></div></section>' % (c('hero'), himg, c('wrap'), c('herotxt'), kick, title, sub, btns)
        if v == 'slider':
            sl = ''
            for i, it in enumerate(self.by_date[:3]):
                tt = title if i == 0 else '<strong>%s</strong>' % E(it['title'])
                fig = (self.hvid(it) if i == 0 else '') or '<figure class="%s"><img src="%s" alt="%s" width="%d" height="%d"></figure>' % (c('fig'), self.img(it), E(it['title']), self.S.W, self.S.H)
                sl += ('<article class="%s%s">%s<div class="%s">%s%s<p>%s</p><a class="%s" href="%s">查看详情</a></div></article>'
                       % (c('slide'), ' ' + c('on') if i == 0 else '', fig, c('herotxt'), kick if i == 0 else '', tt, E(it['summary']) if i else E(self.sdesc), c('btn'), it['href']))
            dots = '<nav class="%s" aria-label="轮播">%s</nav>' % (c('dots'), ''.join('<button type="button" aria-label="第%d张"%s></button>' % (i + 1, ' class="%s"' % c('on') if i == 0 else '') for i in range(3)))
            return '<section class="%s">%s%s</section>' % (c('hero'), sl, dots)
        sform = '<form class="%s" action="/sitemap.html" role="search"><input type="search" name="q" placeholder="搜索站内内容" aria-label="搜索"><button type="submit">搜索</button></form>' % c('search')
        if v == 'searchc': return '<section class="%s"><div class="%s">%s%s%s%s</div></section>' % (c('hero'), c('wrap'), self.iw('whg', title + sub), sform, self.tagsm(), hv)
        if v == 'searchl': return '<section class="%s"><div class="%s"><article>%s%s%s%s</article>%s</div></section>' % (c('hero'), c('wrap'), title, sub, sform, self.tagsm(), himg)
        if v in ('wallg', 'wallr'):
            n = 12 if v == 'wallg' else 8
            w = ''.join('<figure class="%s"><img src="%s" alt="%s" width="%d" height="%d"></figure>' % (c('fig'), self.img(self.items[(i * 3) % len(self.items)]), E(self.items[(i * 3) % len(self.items)]['title']), self.S.W, self.S.H) for i in range(n))
            if hv:
                w = hv + w.split('</figure>', 1)[1]
            return '<section class="%s"><div class="%s">%s</div><div class="%s">%s%s%s</div></section>' % (c('hero'), c('wall'), w, c('herotxt'), title, sub, btns if v == 'wallg' else '')
        return '<section class="%s"><div class="%s">%s%s</div></section>' % (c('hero'), c('wrap'), self.iw('whg', title + sub), hv)

    # ---------- 外壳
    def navlist(self):
        return self.kwlist()[:4]

    def header(self, cur):
        c = self.c; nv = self.spec['nav']
        li = ''.join('<li>%s</li>' % self.iw('wnl', '<a href="%s"%s>%s</a>' % (u, ' class="%s"' % c('on') if u == cur else '', E(n))) for n, u in self.navlist())
        brand = '<%s class="%s"><a class="%s" href="/">%s</a></%s>' % (self.D['bt'], c('bt'), c('brand'), self.iw('wbr', '<img src="/img/logo.svg" alt="%s" width="32" height="32"><%s>%s</%s>' % (E(self.ct['name']), self.D['bs'], E(self.ct['name']), self.D['bs'])), self.D['bt'])
        if nv == 'n3':
            return ('<header class="%s">%s</header>'
                    % (c('hdr'), self.iw('whd', '<div class="%s %s">%s<button type="button" class="%s" aria-label="菜单"><i></i><i></i><i></i></button></div><nav class="%s" aria-label="主导航"><ul>%s</ul></nav><p class="%s"></p>'
                       % (c('wrap'), c('hdrin'), brand, c('burger'), c('nav'), li, c('mask')))))
        navh = '<nav class="%s" aria-label="主导航"><ul>%s</ul></nav>' % (c('nav'), li)
        navh = self.iw('nb', navh)
        return '<header class="%s">%s</header>' % (c('hdr'), self.iw('whd', '<div class="%s %s">%s%s</div>' % (c('wrap'), c('hdrin'), brand, navh)))

    def tabbar(self, cur):
        if self.spec['nav'] != 'n4': return ''
        c = self.c; GLY = ['⌂', '▦', '★', '◈', '☰']
        li = ''.join('<li><a href="%s"%s><b>%s</b>%s</a></li>' % (u, ' class="%s"' % c('on') if u == cur else '', GLY[i], E(n[:4])) for i, (n, u) in enumerate(self.navlist()))
        return '<nav class="%s" aria-label="底部导航"><ul>%s</ul></nav>' % (c('tabbar'), li)

    def foot_extra(self):
        c = self.c; name = E(self.ct['name'])
        contact = ('<section class="%s"><strong>联系</strong>%s内容反馈 · contact@%s<br>内容反馈邮箱待运营者替换<br><a href="/sitemap.xml">XML Sitemap</a> · <a href="/sitemap.html">内容索引</a></section>'
                   % (c('contact'), name, E(self.domain)))
        if self.D['fb'] != 'br': contact = contact.replace('<br>', '<%s data-br></%s>' % (self.D['fb'], self.D['fb']))
        return self.tagsm('相关搜索', strong=True) + contact

    def footer(self):
        r = self._footer()
        t = self.D.get('wft', '')
        if t:
            m = re.match(r'^(<footer[^>]*>)(.*)(</footer>)$', r, re.S)
            if m: r = '%s<%s data-w>%s</%s>%s' % (m.group(1), t, m.group(2), t, m.group(3))
        return r

    def _footer(self):
        c = self.c; f = self.spec['foot']; FH = self.H['foot']
        links = ''.join('<li>%s</li>' % self.iw('wfl', '<a href="%s">%s</a>' % (u, E(n))) for n, u in [('首页', '/'), ('内容索引', '/sitemap.html')] + [(ch['name'], u_ch(ch['slug'])) for ch in self.chans[:3]])
        cats = ''.join('<li>%s</li>' % self.iw('wfl', '<a href="%s">%s</a>' % (u_ch(ch['slug']), E(ch['name']))) for ch in self.chans)
        ex = self.foot_extra()
        copy = ex + '<small>© %s %s · %s</small>' % (self.ct.get('year', '2026'), E(self.ct['name']), E(self.domain))
        copy = self.iw('fw', copy)
        name = E(self.ct['name'])
        if f == 'f1': return '<footer class="%s"><div class="%s"><p>© %s %s · %s</p>%s</div></footer>' % (c('foot'), c('wrap'), self.ct.get('year', '2026'), name, E(self.domain), ex)
        if f == 'f2':
            return ('<footer class="%s"><div class="%s"><div class="%s"><section><%s>%s</%s><p class="%s">%s</p></section><section><%s>快速导航</%s><ul>%s</ul></section><section><%s>频道</%s><ul>%s</ul></section><section><%s>关于</%s><ul><li><a href="/sitemap.html">内容索引</a></li><li><a href="/sitemap.xml">XML Sitemap</a></li></ul></section></div>%s</div></footer>'
                    % (c('foot'), c('wrap'), c('footgrid'), FH, name, FH, c('meta'), E(self.sdesc), FH, FH, links, FH, FH, cats, FH, FH, copy))
        if f == 'f3': return '<footer class="%s"><div class="%s"><div class="%s"><%s>%s</%s><ul>%s%s</ul></div>%s</div></footer>' % (c('foot'), c('wrap'), c('footgrid'), FH, name, FH, links, cats, copy)
        if f == 'f4': return '<footer class="%s"><div class="%s"><ul>%s</ul>%s</div></footer>' % (c('foot'), c('wrap'), links + cats, copy)
        if f == 'f5': return '<footer class="%s"><div class="%s"><%s>%s</%s><p>%s</p><ul>%s</ul>%s</div></footer>' % (c('foot'), c('wrap'), FH, name, FH, E(self.sdesc), links, copy)
        return ('<footer class="%s"><div class="%s"><div class="%s"><section><%s>%s</%s><p>%s</p></section><section><%s>站点导航</%s><ul>%s</ul></section></div>%s</div></footer>'
                % (c('foot'), c('wrap'), c('footgrid'), FH, name, FH, E(self.sdesc), FH, FH, links + cats, copy))

    def shell(self, cur, url, title, desc, main, image=None):
        c = self.c; sp = self.spec
        full = 'https://%s%s' % (self.domain, url)
        back = '<button type="button" class="%s" aria-label="返回顶部">↑</button>' % c('back') if 'backtop' in sp['inter'] else ''
        ticker = ('<aside class="%s" aria-label="公告">%s</aside>' % (c('tick'), self.iw('wnt', '<p>%s · %s</p>' % (E(self.ct['name']), E(self.domain))))) if 'ticker' in sp['inter'] else ''
        notice = '' if ticker else '<aside class="%s" aria-label="站点说明">%s</aside>' % (c('notice'), self.iw('wnt', '<p>%s</p>' % E(self.domain)))
        og = ('<meta property="og:type" content="website"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">%s'
              % (E(title), E(desc), full, '<meta property="og:image" content="https://%s%s">' % (self.domain, image) if image else ''))
        bg = self.S.pal['bg'] if self.S.pal['bg'].startswith('#') else '#111111'
        L_ = self.line; kws = []
        for k_ in list(self.fields) + [L_ + '官网', L_ + '高清', L_ + '在线观看'] + [ch['name'] for ch in self.chans[:4]]:
            if k_ and k_ not in kws: kws.append(k_)
        import json as _j
        ld = [{'@context': 'https://schema.org', '@type': 'WebSite', 'name': L_, 'url': 'https://%s/' % self.domain, 'inLanguage': 'zh-CN', 'description': desc},
              {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': full, 'description': desc, 'inLanguage': 'zh-CN', 'isPartOf': {'@type': 'WebSite', 'name': L_, 'url': 'https://%s/' % self.domain}}]
        if url == '/': ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in self.faq_qa()]})
        else: ld.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': L_, 'item': 'https://%s/' % self.domain}, {'@type': 'ListItem', 'position': 2, 'name': title, 'item': full}]})
        ldh = ''.join('<script type="application/ld+json">%s</script>' % _j.dumps(o, ensure_ascii=False).replace('</', '<\\/').replace('}}', '} }').replace('{{', '{ {') for o in ld)
        hp = {'title': '<title>%s</title>' % E(title), 'desc': '<meta name="description" content="%s">' % E(desc), 'kw': '<meta name="keywords" content="%s">' % E(','.join(kws)),
              'og': og, 'theme': '<meta name="theme-color" content="%s">' % bg, 'canon': '<link rel="canonical" href="%s">' % full,
              'icon': '<link rel="icon" href="/img/logo.svg" type="image/svg+xml">', 'css': '<link rel="stylesheet" href="/style.css">', 'ld': ldh}
        ogs = re.findall(r'<meta [^>]+>', og)
        parts = [hp['title'], hp['desc'], hp['kw'], hp['theme'], hp['canon'], hp['icon'], hp['css'], hp['ld']] + ogs
        hx = self.D['hx']
        if hx & 1: parts.append('<meta name="robots" content="index,follow,max-image-preview:large">')
        if hx & 2: parts.append('<meta name="applicable-device" content="pc,mobile">')
        if hx & 4: parts.append('<link rel="dns-prefetch" href="//hm.baidu.com">')
        if hx & 8: parts.append('<link rel="alternate" hreflang="zh-CN" href="%s">' % full)
        if hx & 16: parts.append('<meta name="renderer" content="webkit">')
        if hx & 32: parts.append('<meta name="format-detection" content="telephone=no">')
        if hx & 64: parts.append('<meta name="author" content="%s">' % E(self.ct['name']))
        if hx & 128: parts.append('<link rel="preconnect" href="https://hm.baidu.com">')
        import random as _rr
        _rr.Random(7000 + self.D['hd']).shuffle(parts)
        headh = ''.join(parts)
        return ('<!DOCTYPE html>\n<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
                '%s<!--TJ--></head>\n'
                '<body class="%s">\n%s%s\n<main>%s</main>\n%s\n%s%s%s<script src="/app.js" defer></script></body></html>'
                % (headh, c('root'), ticker, self.header(cur), self.iw('wmn', main), notice, self.footer(), self.tabbar(cur), back)).replace('<!--TJ-->', ('' if self.ct.get('hm_only') else TONGJI) + (('<script>var _hmt=_hmt||[];(function(){var hm=document.createElement("script");hm.src="https://hm.baidu.com/hm.js?%s";var s=document.getElementsByTagName("script")[0];s.parentNode.insertBefore(hm,s);})();</script>' % self.ct['hm_extra']) if self.ct.get('hm_extra') else ''))

    def cat_aside(self):
        lis = ''.join('<li><a href="%s">%s</a></li>' % (u_ch(ch['slug']), E(ch['name'])) for ch in self.chans)
        return '<aside class="%s"><strong>频道分类</strong><ul>%s</ul></aside>' % (self.c('catside'), lis)

    def rank_aside(self):
        c = self.c
        return '<aside class="%s %s"><%s class="%s">精选榜单</%s>%s</aside>' % (c('side'), c('rkside'), self.H['sec'], c('sech'), self.H['sec'], self.rank(self.by_date[:6]))

    def wrap_lay(self, col, aside):
        c = self.c
        return '<div class="%s %s %s">%s<div class="%s">%s</div></div>' % (c('wrap'), c('lay'), c('hasside'), aside, c('col'), col)

    def with_aside(self, col):
        kind = ASIDE.get(self.spec['layout'])
        if kind == 'cats': return self.wrap_lay(col, self.cat_aside())
        if kind == 'rank': return self.wrap_lay(col, self.rank_aside())
        return col

    def add(self, url, html, lastmod=None):
        self.pages[url] = html
        if lastmod: self.lastmod[url] = lastmod

    # ---------- 页面
    def index(self):
        if self.M:
            return macro.index_home(self)
        L = self.spec['layout']; parts = []
        c = self.c
        def chan_sec(ch, kind):
            cards = {'mas': lambda: self.box('mas', self.cards(ch['items'])), 'grid': lambda: self.grid(ch['items']), 'rail': lambda: self.rail(ch['items'])}[kind]()
            desc = '<p class="%s">%s</p>' % (c('sdesc'), E(ch['desc'])) if ch['desc'] else ''
            more = '<p class="%s"><a href="%s">浏览全部 %d 部作品</a></p>' % (c('more'), u_ch(ch['slug']), len(ch['items']))
            return self.sec(ch['name'], desc + cards + more, ch['slug'])
        parts.append(self.sec('频道导览', self.chnav(), 'channels'))
        cursor = [0]
        def nxt():
            ch = self.chans[cursor[0]] if cursor[0] < len(self.chans) else None
            cursor[0] += 1
            return ch
        for m in self.spec['order']:
            if m in ('mas_new', 'grid_new', 'grid_hot', 'grid_rec', 'rail_hot', 'rail_a', 'rail_b', 'rail_c', 'rail_d', 'chips_grid'):
                ch = nxt()
                if ch is None: continue
                kind = 'mas' if m == 'mas_new' else ('rail' if m.startswith('rail') else 'grid')
                if m == 'chips_grid':
                    parts.append(self.sec(ch['name'], self.chips() + self.grid(ch['items']) + '<p class="%s"><a href="%s">浏览全部 %d 部作品</a></p>' % (c('more'), u_ch(ch['slug']), len(ch['items'])), ch['slug']))
                else:
                    parts.append(chan_sec(ch, kind))
            elif m == 'rank': parts.append(self.sec('精选榜单', self.rank(self.by_date[:10]), 'rank'))
            elif m == 'topics': parts.append(self.sec('精选专题', self.topics(), 'topic'))
            elif m == 'tags': parts.append(self.sec('相关搜索', self.tagsm(), 'tags'))
            elif m == 'mag': parts.append(self.sec('今日焦点', self.mag(), 'topic'))
            elif m == 'timeline': parts.append(self.sec('更新时间线', self.timeline(), 'new'))
            elif m == 'portal': parts.append(self.sec('频道总览', self.portal(), 'topic'))
            elif m == 'tiles': parts.append(self.sec('频道导航', self.tiles(), 'topic'))
            elif m == 'wallgrid': parts.append(self.sec('封面墙', self.wallgrid(), 'new'))
            elif m == 'feed': parts.append(self.sec('为你推荐', self.chips(stick=True) + self.feed(), 'new'))
            elif m == 'duo': parts.append(self.duo())
        kind = 'rail' if L in ('E', 'N', 'L', 'C') else ('mas' if L == 'A' else 'grid')
        while cursor[0] < len(self.chans):
            ch = nxt(); parts.append(chan_sec(ch, kind))
        if not any('相关搜索' in p[:400] for p in parts): parts.append(self.sec('相关搜索', self.tagsm(), 'tags'))
        parts.append(self.textm())
        body = self.hero() + self.with_aside(''.join(parts))
        hd = '%s官网，%s。%s按 %d 个频道整理全部内容，打开%s即可在线浏览片单与作品详情。' % (self.line, self.sdesc.rstrip('。'), self.line, len(self.chans), self.line)
        self.add('/', self.shell('/', '/', self.title_of(self.ct['theme']), hd, body, self.img(self.by_date[0])))

    def listing(self, url, title, h1, items, desc_extra, sub, lastmod=None):
        c = self.c; L = self.spec['layout']
        if L == 'A': lg = self.box('mas', self.cards(items))
        elif L == 'J': lg = self.box('wallgrid', ''.join(self.card(it, mode='ovl') for it in items))
        else: lg = self.grid(items)
        ph = '<header class="%s %s"><h1>%s</h1><p>%s</p></header>' % (c('pagehead'), c('wrap'), E(h1), E(sub))
        col = '<section class="%s %s">%s</section><section class="%s %s">%s</section>' % (c('sec'), c('wrap'), self.chips(), c('sec'), c('wrap'), lg)
        self.add(url, self.shell(url, url, title, self.desc(desc_extra), ph + self.with_aside(col), self.img(items[0])), lastmod)

    def sitemap_page(self):
        c = self.c; url = '/sitemap.html'
        ph = '<header class="%s %s"><h1>%s</h1><p>浏览%s的频道、专题标签与内容详情入口，共收录 %d 部作品。</p></header>' % (c('pagehead'), c('wrap'), E(self.title_of('网站地图')), E(self.ct['name']), len(self.items))
        secs = ''.join(self.sec(ch['name'], self.grid(ch['items'])) for ch in self.chans)
        col = secs + self.sec('专题标签', self.tagsm('专题标签'))
        self.add(url, self.shell(url, url, '%s｜%s' % (self.title_of('网站地图'), self.main), self.desc('浏览%s的栏目、专题标签与内容详情入口。' % self.ct['name']), ph + self.with_aside(col), self.img(self.by_date[0])))

    def detail_pages(self):
        c = self.c; H = self.H; tp = self.tp
        for it in self.items:
            ch = next(x for x in self.chans if x['slug'] == it['cslug'])
            idx = self.items.index(it)
            others = [x for x in ch['items'] if x is not it] + [x for x in self.items if x['cslug'] != it['cslug']]
            rel = others[:4]
            prev = self.items[idx - 1] if idx > 0 else None
            nxt = self.items[idx + 1] if idx + 1 < len(self.items) else None
            tt = self.title_of(it['title'])
            if tp == 'video' and it.get('media'):
                media = '<video class="%s" controls playsinline preload="metadata" poster="%s"><source src="/media/%s"></video>' % (c('player'), self.img(it), os.path.basename(it['media']))
            else:
                media = '<figure class="%s"><img src="%s" alt="%s" width="%d" height="%d"></figure>' % (c('player'), self.img(it), E(it['title']), self.S.W, self.S.H)
            tg = ''.join('<li><a href="%s">%s</a></li>' % (self.taglink(t) or u_ch(it['cslug']), E(t)) for t in it['tags'])
            body = ''.join('<p class="%s">%s</p>' % (c('prose'), E(p)) for p in it['body'].split('\n\n') if p.strip())
            info = ('<article class="%s"><h1>%s</h1><p>%s · %s</p><nav class="%s" aria-label="标签"><ul>%s</ul></nav><p>%s</p>%s</article>'
                    % (c('info'), E(tt), E(it['channel']), it['date'], c('tags'), tg, E(it['summary']), body))
            eps = ''
            if tp == 'drama':
                eps = '<nav class="%s" aria-label="分集"><ul>%s</ul></nav>' % (c('eps'), ''.join('<li><a href="%s">%s</a></li>' % (self.ep_url(it, i), E(e.get('label') or '第%d集' % (i + 1))) for i, e in enumerate(it['episodes'])))
            if tp == 'comic':
                eps = '<nav class="%s" aria-label="章节"><ul>%s</ul></nav>' % (c('eps'), ''.join('<li><a href="%s">%s</a></li>' % (self.ep_url(it, i), E(e.get('label') or '第%d话' % (i + 1))) for i, e in enumerate(it['chapters'])))
            pn = '<nav class="%s" aria-label="上下篇">%s%s</nav>' % (c('pn'), '<a href="%s">‹ %s</a>' % (prev['href'], E(prev['title'])) if prev else '<a href="/">‹ 首页</a>', '<a href="%s">%s ›</a>' % (nxt['href'], E(nxt['title'])) if nxt else '<a href="/sitemap.html">内容索引 ›</a>')
            relh = self.sech('相关推荐') + self.grid(rel)
            col = '<section class="%s %s">%s%s%s%s</section><section class="%s %s">%s</section>' % (c('sec'), c('wrap'), media, info, eps, pn, c('sec'), c('wrap'), relh)
            self.add(it['href'], self.shell(it['href'], it['href'], tt, self.desc(it['summary']), self.with_aside(col), self.img(it)), it['date'])
            if tp == 'drama':
                for i, e in enumerate(it['episodes']):
                    url = self.ep_url(it, i)
                    label = e.get('label') or '第%d集' % (i + 1)
                    et = '%s｜%s' % (self.title_of(it['title']), label)
                    vid = '<video class="%s" controls playsinline preload="metadata" poster="%s"><source src="/media/%s"></video>' % (c('player'), self.img(it), os.path.basename(e['media']))
                    pn2 = '<nav class="%s" aria-label="上下集">%s%s</nav>' % (c('pn'), '<a href="%s">‹ 上一集</a>' % self.ep_url(it, i - 1) if i > 0 else '<a href="%s">‹ 返回作品</a>' % it['href'], '<a href="%s">下一集 ›</a>' % self.ep_url(it, i + 1) if i + 1 < len(it['episodes']) else '<a href="%s">返回作品 ›</a>' % it['href'])
                    inf = '<article class="%s"><h1>%s</h1><p>%s</p></article>' % (c('info'), E(et), E(e.get('text') or it['summary']))
                    m2 = '<section class="%s %s">%s%s%s%s</section>' % (c('sec'), c('wrap'), vid, inf, eps, pn2)
                    self.add(url, self.shell(url, url, et, self.desc(e.get('text') or it['summary']), self.with_aside(m2), self.img(it)), it['date'])
            if tp == 'comic':
                for i, e in enumerate(it['chapters']):
                    url = self.ep_url(it, i)
                    label = e.get('label') or '第%d话' % (i + 1)
                    et = '%s｜%s' % (self.title_of(it['title']), label)
                    figs = ''.join('<figure class="%s"><img src="/img/%s-%d-%d%s" alt="%s 第%d页" width="600" height="800" loading="lazy"></figure>' % (c('fig'), it['id'], i + 1, j + 1, os.path.splitext(p)[1].lower(), E(it['title']), j + 1) for j, p in enumerate(e['pages']))
                    rd = '<section class="%s">%s</section>' % (c('reader'), figs)
                    pn2 = '<nav class="%s" aria-label="上下章">%s%s</nav>' % (c('pn'), '<a href="%s">‹ 上一章</a>' % self.ep_url(it, i - 1) if i > 0 else '<a href="%s">‹ 返回作品</a>' % it['href'], '<a href="%s">下一章 ›</a>' % self.ep_url(it, i + 1) if i + 1 < len(it['chapters']) else '<a href="%s">返回作品 ›</a>' % it['href'])
                    inf = '<article class="%s"><h1>%s</h1><p>%s</p></article>' % (c('info'), E(et), E(e.get('text') or it['summary']))
                    m2 = '<section class="%s %s">%s%s%s%s</section>' % (c('sec'), c('wrap'), inf, rd, eps, pn2)
                    self.add(url, self.shell(url, url, et, self.desc(e.get('text') or it['summary']), self.with_aside(m2), self.img(it)), it['date'])

    def ep_url(self, it, i):
        if self.tp == 'drama': return '/drama/%s/episode/chapter-%02d/' % (it['id'], i + 1)
        return '/comic/%s/chapter/chapter-%d/' % (it['id'], i + 1)

    def build_all(self):
        self.index()
        self.sitemap_page()
        for ch in self.chans:
            url = u_ch(ch['slug'])
            self.listing(url, '%s｜%s' % (self.title_of(ch['name']), self.main), self.title_of(ch['name']), ch['items'], ch['name'] + '频道，' + (ch['desc'] or ch['items'][0]['summary']), ch['desc'] or '共 %d 部作品' % len(ch['items']))
        for t in sorted(self.tags):
            url = u_tag(t)
            self.listing(url, '%s｜%s' % (self.title_of('专题'), t), '%s｜%s' % (self.title_of('专题'), t), self.tags[t], '聚合%s中与“%s”相关的内容、栏目与编辑线索。' % (self.ct['name'], t), '标签「%s」共 %d 部作品' % (t, len(self.tags[t])))
        self.detail_pages()

    # ---------- 输出
    def write(self):
        S = self.S; out = self.out
        if os.path.exists(out) and os.listdir(out): raise SystemExit('输出目录非空，拒绝覆盖: ' + out)
        os.makedirs(os.path.join(out, 'img'), exist_ok=True)
        reset = ('[data-w],picture{display:contents}\n[data-br]{display:block}\n~meta~ em{font-style:normal}\n~brand~ b,~brand~ i{font-style:normal;font-weight:inherit}\n~tag~,~dur~,~num~,~meta~{font-style:normal;font-weight:inherit;text-decoration:none;background:none;color:inherit;font-size:inherit;margin:0}\n'
                 '~grid~,~rail~,~mas~,~wallgrid~,~feed~{list-style:none;margin:0;padding:0}\n')
        css = core.process(reset, S) + core.build_css(S) + '\n' + core.process(REAL_CSS, S)
        if self.M:
            css += '\n' + core.process(macro.macro_css(self), S)
            seen = set(re.findall(r'\.([A-Za-z_][\w-]*)', css))
            miss = [v for v in S.cls.values() if v not in seen]
            if miss: css += '\n' + ''.join('.%s{}' % v for v in miss)
        if self.ct.get('hero_video') and not self.M:
            css += ('\n#hero-video{aspect-ratio:16/9!important;max-height:56vh;width:100%%;margin-left:auto;margin-right:auto}#hero-video video{display:block;width:100%%;height:100%%;max-height:56vh;object-fit:cover;background:#000}'
                    '\n.%s .%s{pointer-events:none}\n.%s .%s a,.%s #hero-video video{pointer-events:auto}\n' % (S.c('hero'), S.c('herotxt'), S.c('hero'), S.c('herotxt'), S.c('hero')))
        js = core.build_js(S)
        import hashlib
        cn = 'style.%s.css' % hashlib.md5(css.encode('utf-8')).hexdigest()[:8]
        jn = 'app.%s.js' % hashlib.md5(js.encode('utf-8')).hexdigest()[:8]
        for url, h in self.pages.items():
            h = h.replace('href="/style.css"', 'href="/%s"' % cn).replace('src="/app.js"', 'src="/%s"' % jn)
            fp = os.path.join(out, fpath(url)); os.makedirs(os.path.dirname(fp), exist_ok=True)
            open(fp, 'w', encoding='utf-8', newline='\n').write(h)
        open(os.path.join(out, cn), 'w', encoding='utf-8', newline='\n').write(css)
        open(os.path.join(out, jn), 'w', encoding='utf-8', newline='\n').write(js)
        open(os.path.join(out, 'img', 'logo.svg'), 'w', encoding='utf-8').write(core.svg_logo(self.tp, S.pal['ac'], S.pal['ac2'], S.rng))
        for it in self.items: shutil.copy(os.path.join(self.assets, it['cover']), os.path.join(out, 'img', it['img']))
        if self.tp == 'video':
            for it in self.items:
                if it.get('media'):
                    os.makedirs(os.path.join(out, 'media'), exist_ok=True); shutil.copy(os.path.join(self.assets, it['media']), os.path.join(out, 'media', os.path.basename(it['media'])))
        if self.tp == 'drama':
            for it in self.items:
                for e in it['episodes']:
                    os.makedirs(os.path.join(out, 'media'), exist_ok=True); shutil.copy(os.path.join(self.assets, e['media']), os.path.join(out, 'media', os.path.basename(e['media'])))
        if self.tp == 'comic':
            for it in self.items:
                for i, e in enumerate(it['chapters']):
                    for j, p in enumerate(e['pages']):
                        shutil.copy(os.path.join(self.assets, p), os.path.join(out, 'img', '%s-%d-%d%s' % (it['id'], i + 1, j + 1, os.path.splitext(p)[1].lower())))
        urls = ''.join('<url><loc>https://%s%s</loc>%s</url>' % (self.domain, u, '<lastmod>%s</lastmod>' % self.lastmod.get(u, __import__('datetime').date.today().isoformat())) for u in self.pages)
        open(os.path.join(out, 'sitemap.xml'), 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>' % urls)
        bots = ['GPTBot', 'ClaudeBot', 'CCBot', 'PerplexityBot', 'Google-Extended', 'Applebot-Extended']
        open(os.path.join(out, 'robots.txt'), 'w', encoding='utf-8').write('User-agent: *\nAllow: /\n\n' + '\n'.join('User-agent: %s\nDisallow: /\n' % b for b in bots) + '\nSitemap: https://%s/sitemap.xml\n' % self.domain)
        return len(self.pages)
