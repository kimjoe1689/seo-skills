# -*- coding: utf-8 -*-
"""Content-type single-page landing site generator (单页落地站, SKILL.md §13) — one domain, one index.html.

  python onepage_build.py --config site.json [--out 建站批量/onepage_out] [--stage bare|full]

site.json (UTF-8):
  {
    "host": "av.example.com",                  # served host; www.<root> for normal batches
    "keyword": "某某短剧",                      # brand keyword (title starts with it)
    "type": "短剧",                             # optional; default onepage.classify(keyword)
    "tail": "爆款微短剧全集在线看都市甜宠合集",     # optional title long-tail; default built from genres
    "desc": "…",                               # optional meta description (60~100 字, 两句); default built
    "content": "建站批量/batch_NN/content/av.example.com.json",   # prep45 / render_site content.json
    "pool": "D:/素材池/batchNN/items/av.example.com",              # images: <id>.jpg + <id>-*.jpg per work (or a list of dirs)
    "images": {"v01": ["a.jpg", "b.jpg"]},     # optional explicit images per work (overrides pool)
    "feature": "v16",                          # optional work for the hero player poster
    "favicon": "auto",                         # "auto"（默认）= 品牌首字 + 主色圆角方块（需 Pillow + 中文粗体字体）；或给 .ico 路径
    "favicon_char": "黄",                       # optional; default the first character of the brand
    "font": "C:/Windows/Fonts/msyhbd.ttc",     # optional; bold CJK font for the favicon
    "tongji": "32-hex baidu id"                # optional; only written with --stage full
    "robots": true                             # optional; with --stage full write robots.txt + one-URL sitemap.xml (default true)
    "slot": 0                                  # optional; fixes the rotation (0 = 米色调色板、页尾左介绍右三列、首屏图在右)
  }
content.json: channels[{name, desc, items[{id, title, genres[], summary, hl[], tip, episodes[{label, text}]}]}] —
the hand-written per-work copy (synopsis_check 0 问题). Needs ≥ 12 works with ≥ 3 images each (cover + stills).

Every picture is used once on the page (40~48 图卡). Palette (5), hero side (2) and footer arrangement (3) rotate
within one run, so sites built together never share them consecutively; section-lead wording is seeded by host; content facts (dates, years, counts) are always real.
Run onepage.py gate on the output; this script also runs the title/description checks itself and exits 1 on error.
"""
import argparse
import datetime as dt
import hashlib
import html
import json
import os
import random
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import onepage as O  # noqa: E402  (also sets utf-8 stdout via _common)

E = lambda s: html.escape(str(s), quote=True)
IMG_EXT = ('.jpg', '.jpeg', '.png', '.webp')

NOUN = {'短剧': '微短剧', '视频': '影片', '动漫': '动画', '漫画': '漫画', 'vlog': 'Vlog', '博主': '作品', '图库': '图集'}
UNIT = {'短剧': '集', '视频': '集', '动漫': '集', '漫画': '话', 'vlog': '期', '博主': '期', '图库': '组'}
FORM = {'短剧': ['竖屏', '全集', '完结'], '视频': ['高清', '完整版', '完结'], '动漫': ['日漫', '国漫', '完结'],
        '漫画': ['条漫', '全彩', '下拉式'], 'vlog': ['旅拍', '日常', '合集'], '博主': ['最新作品', '经典回顾', '高清原版'],
        '图库': ['高清', '图集', '合集']}
PALETTES = [  # bg, surface, fg, muted, accent, accent2, line, dark
    ('#fbf6ec', '#fffdf8', '#2a2118', '#75685a', '#c2410c', '#f59e0b', '#eadfcd', '#2a2118'),
    ('#f4f7fb', '#ffffff', '#16202e', '#5b6878', '#1d4ed8', '#0ea5e9', '#dde5ef', '#16202e'),
    ('#f6f8f4', '#ffffff', '#1d2a22', '#5d6d62', '#15803d', '#ca8a04', '#dfe7de', '#1d2a22'),
    ('#fbf5f6', '#fffdfd', '#2b1a20', '#76606a', '#be123c', '#f97316', '#efdde2', '#2b1a20'),
    ('#f7f5fb', '#ffffff', '#221c30', '#69627a', '#6d28d9', '#db2777', '#e5e0ef', '#221c30'),
]
LEADS = {
    'ku': ['从几类题材里各挑两部，先认识这一页的主角们。', '本周编辑先挑出的几部，题材各不相同。', '不知道从哪部开始，就先看这几部。'],
    'rank': ['按编辑的观看笔记排序，不是播放量排名，理由写在每一条下面。', '每一条都写了推荐理由，排序只代表编辑的偏好。'],
    'rv': ['每条点评只说一部最打动人的那一场。', '编辑看完写下的一两句话，不打分。'],
    'cj': ['同一个频道里的几部，气氛一脉相承。', '按场景频道找，口味更稳定。'],
    'tags': ['按形式、状态和题材找。', '常用的几个筛选维度。'],
}


# school / student cues (template 十.2 + 十一.3): such works are left off the page; 校园 genres are renamed
SCHOOL = re.compile(r'校园|学生|晚自习|操场|同桌|社团|班主任|学长|学姐|学妹|学弟|高[一二三中]|初[一二三中]|中学|小学|课堂|课间|校服|教室')
GENRE_FIX = [(re.compile(r'青春校园|校园青春|校园'), '青春成长')]

# boilerplate phrasings: each site draws its own (seeded by host + key) so fixed sentences differ between sites
TXT = {
    'h_ku': ['本周片库', '这周先看', '编辑精选', '本期片单', '开场推荐'],
    'h_new': ['刚刚上新', '最新上线', '新作速递', '近期上新'],
    'h_rank': ['编辑推荐榜', '编辑口碑榜', '值得先看榜', '编辑排行'],
    'h_rv': ['编辑点评', '编辑短评', '编辑手记', '看完说两句'],
    'h_cj': ['按频道找', '频道一览', '分频道看', '场景频道'],
    'h_tags': ['热门标签', '标签墙', '常用标签', '按标签找'],
    'h_guide': ['分类导航与新手指南', '找片指南', '第一次来先看这里', '怎么在这一页找'],
    'h_upd': ['更新动态', '更新记录', '本站动态'],
    'l_ku': ['从{g0}、{g1}、{g2}里各挑两部，先认识这一页的主角们。', '编辑先挑出的六部，{g0}和{g2}都有。', '不知道从哪部开始，就先看{w0}这几部。',
             '六部风格各不相同，{w0}打头。', '先在这六部里找一部合眼缘的，{g1}的两部放在中间。'],
    'l_rank': ['按编辑的观看笔记排序，不是播放量排名，理由写在每一条下面。', '每一条都写了推荐理由，排序只代表编辑的偏好。',
               '{w0}排第一，原因写在条目里；榜单不看播放量。', '十部按编辑的偏好排下来，每条附一句为什么。'],
    'l_rv': ['每条点评只说一部最打动人的那一场。', '编辑看完写下的一两句话，不打分。', '只挑细节说，{w0}那条最短。', '短评六条，各说一个看点。'],
    'l_cj': ['同一个频道里的几部，气氛一脉相承。', '按场景频道找，口味更稳定。', '{ch0}、{ch1}等{nch}个频道，各有各的光线。', '喜欢某种场景，就顺着频道往下看。'],
    'l_tags': ['按形式、状态和题材找。', '常用的几个筛选维度。', '点一个标签，直接跳到对应版块。', '标签按{g0}、{g1}等题材和形式整理。'],
    'l_g0': ['{g}题材的{n}部，挑一部从头看。', '{n}部{g}，{w0}放在最前面。', '{g}这一组共{n}部，左边大图是编辑最想推的一部。', '想看{g}，从这{n}部里挑。'],
    'l_g1': ['{g}题材，一来一回的小细节最耐看。', '{g}的{n}部，{w0}领头。', '这一组是{g}，六张海报按上线顺序排。', '{g}题材共{n}部，节奏都不赶。'],
    'l_g2': ['{g}题材的{n}部。', '{g}这一组，{w0}放在左边。', '{n}部{g}，看完会想回头再找一遍细节。', '{g}题材，左边大图、右边四条。'],
    'l_new': ['{d}上线，按上线顺序排列。', '最近上线的四部，日期是{d}。', '{d}新加进片单的四部。', '新上线的四部，从{w0}开始。'],
    'guide_sub': ['三步找到想看的。', '先选题材，再看简介。', '按下面三步走，不容易挑花眼。'],
    'steps': [['先在{h_ku}里挑一部顺眼的海报。', '读简介和{bw}，确认题材合口味。', '想换口味，从推荐榜或频道接着挑。'],
              ['先定题材：{g0}、{g1}还是{g2}。', '在对应版块里看海报和一句话简介。', '拿不准时看编辑点评，再决定先看哪部。'],
              ['从{h_rank}第一名{w0}开始最省事。', '看完一部，顺着同频道的作品往下找。', '想找新的，就去{h_new}。']],
    'hero_p': ['{B}把{n}部原创{noun}排成一页：先看{h_ku}，再按{g0}、{g1}、{g2}挑，每部都有简介、{bw}和编辑点评。',
               '{n}部原创{noun}都在这一页，按{g0}、{g1}、{g2}分好了组，{bw}和编辑点评也一起整理好了。',
               '这一页收着{n}部原创{noun}，{ch0}、{ch1}这些频道各有几部，先从{w0}看起也行。',
               '{B}按题材整理了{n}部原创{noun}：{g0}{n0}部，{g1}{n1}部，{g2}{n2}部，每部附一段简介。'],
    'stat_n': ['部原创{noun}', '部{noun}', '部作品'],
    'upd': ['{B}改为单页片单，收录{n}部原创{noun}，{k}条{bw}，分为{nch}个频道。', '页面改版为一页，{n}部{noun}按{g0}、{g1}等题材重新分组。',
            '{n}部原创{noun}整理成单页，新增编辑推荐榜和编辑点评。'],
    'faq_sub': ['关于内容、分区和更新的说明。', '几个常被问到的问题。', '有疑问先看这里。'],
    'cta_h': ['今天先看哪一部？', '还没想好看什么？', '从哪一部开始？', '挑好了吗？'],
    'cta_p': ['从{h_rank}第一名开始，或者直接按题材挑。', '{w0}是编辑最推荐的一部，也可以按{g0}、{g1}挑。', '回到{h_ku}看看，或者按频道找。'],
    'cta_b1': ['看推荐榜', '去看榜单', '编辑推荐'], 'cta_b2': ['按分类找', '按题材挑', '看分类'],
    'hero_b1': ['看{h_ku}', '先看片单', '开始挑'], 
    'foot_intro': ['{B}把原创{noun}整理成一页片单，按题材和频道找更省事。', '{B}：{n}部原创{noun}，一页看完分类、榜单和点评。',
                   '按{g0}、{g1}等题材整理的{noun}片单。', '{B}收着{ch0}、{ch1}等频道的原创{noun}。'],
    'help': [['常见问题', '新手指南', '编辑点评', '回到顶部'], ['问题解答', '找片指南', '编辑短评', '返回顶部'], ['常见问题', '使用说明', '看点点评', '回到页首']],
    'foot_h': [['频道导航', '热门推荐', '帮助中心', '热门标签'], ['版块导航', '编辑推荐', '帮助', '标签'], ['分类', '推荐', '帮助中心', '常用标签']],
    'cp': ['页面更新于 {d} · © {y} {S} 版权所有', '© {y} {S} 版权所有 · 更新于 {d}', '更新日期 {d}｜© {y} {S} 版权所有'],
}
FAQ = [  # (question variants, answer variants); 6 chosen per site
    (['{B}收录的是什么样的{noun}？', '{B}里的{noun}是什么内容？', '这里的{noun}都是哪来的？'],
     ['{B}收录的是原创剧情{noun}，本页整理了简介、{bw}和编辑点评，人物与情节都是原创故事。', '都是原创故事，人物和情节由编辑整理成简介和{bw}，没有搬运内容。',
      '原创剧情{noun}，共{n}部，每部配简介、{bw}和一句编辑点评。']),
    (['在{B}怎么找想看的题材？', '怎么按题材挑{noun}？', '想看{g0}该去哪个版块？'],
     ['页面按{g0}、{g1}、{g2}分区，也可以从频道版块里按{chs}挑。', '页头的标签直接跳到{g0}、{g1}、{g2}这几个版块；按场景找就看{ch0}这些频道。',
      '{g0}有{n0}部，在页面靠前的位置；其余题材往下翻就能看到。']),
    (['手机上打开{B}排版会乱吗？', '手机能正常浏览吗？', '{B}在手机上怎么看？'],
     ['不会。页面按屏幕宽度自动排版，手机上卡片两列显示，海报保持原比例。', '可以，手机上版块会自动变成两列，标签栏换行显示。', '直接用手机浏览器打开就行，版面会按屏幕宽度调整。']),
    (['推荐榜是按播放量排的吗？', '{h_rank}怎么排的？', '榜单的排序依据是什么？'],
     ['不是。推荐榜按编辑的观看笔记排序，每一条都写了推荐理由，没有播放量或评分。', '按编辑的偏好排，{w0}排第一；每条都写了理由，不看播放数据。',
      '只看编辑的观看笔记，不做评分，也不按点击量排。']),
    (['{B}多久更新一次？', '新{noun}什么时候上？', '怎么知道有没有更新？'],
     ['新作品上线后先出现在{h_new}，更新动态写明真实日期，不补写过去的日期。', '有新作品时会放进{h_new}，并在{h_upd}里写上当天日期。',
      '看{h_upd}：每次更新都记了真实日期。']),
    (['发现片单有错怎么反馈？', '内容有误找谁？', '怎么联系{B}？'],
     ['写信到 hello@{root}，附上名称和问题，编辑核实后会尽快改正。', '发邮件到 hello@{root}，写清是哪一部、哪里不对。', '联系邮箱是 hello@{root}，收到后会尽快回复。']),
    (['{w0}讲的是什么？', '为什么推荐{w0}？'],
     ['{s0}', '{s0}编辑把它排在推荐榜第一。']),
    (['一共有多少部{noun}？', '{B}现在有几部{noun}？'],
     ['目前{n}部，分在{nch}个频道里：{chs}。', '{n}部，{g0}{n0}部、{g1}{n1}部、{g2}{n2}部，其余是别的题材。']),
]


class Page:
    def __init__(self, cfg, out_root, stage, slot=0, base=0):
        self.cfg = cfg
        self.slot = base + slot  # batch rotation: consecutive sites differ in palette / footer / hero side
        self.host = cfg['host']
        self.root = self.host[4:] if self.host.startswith('www.') else self.host
        self.kw = cfg['keyword']
        self.brand = O.brand_of(self.kw)
        self.short = O.short_brand(self.kw)
        self.typ = cfg.get('type') or O.classify(self.kw)
        self.noun, self.unit = NOUN.get(self.typ, '作品'), UNIT.get(self.typ, '集')
        self.stage = stage
        self.rnd = random.Random(int(hashlib.sha1(self.host.encode()).hexdigest()[:12], 16))
        self.out = Path(out_root) / self.host
        self.today = dt.date.today().isoformat()
        self.year = dt.date.today().year
        ct = json.loads(Path(cfg['content']).read_text(encoding='utf-8'))
        self.channels = ct['channels']
        self.works = []
        for ch in self.channels:
            for it in ch['items']:
                w = dict(it, channel=ch['name'], genre=(it.get('genres') or [ch['name']])[0])
                w['eps'] = it.get('episodes') or it.get('chapters') or []
                w['beats'] = [e['text'] for e in w['eps']]
                self.works.append(w)
        if len(self.works) < 9:
            sys.exit('作品 %d 部，单页至少要 9 部' % len(self.works))
        drop = [w for w in self.works if self.bad(w['title'] + w['summary'] + w['channel'])]
        if drop:
            print('  · %s 略去 %d 部（学生/校园感或禁用词）：%s' % (self.host, len(drop), '、'.join(w['title'] for w in drop)))
        self.works = [w for w in self.works if w not in drop]
        for w in self.works:
            for rx, to in GENRE_FIX:
                w['genre'] = rx.sub(to, w['genre'])
        if len(self.works) < 9:
            sys.exit('%s 可用作品 %d 部，单页至少要 9 部' % (self.host, len(self.works)))
        self.W = {w['id']: w for w in self.works}
        self.pics, seen = {}, set()
        for w in self.works:  # same bytes under two names count once (old pools reused a picture now and then)
            self.pics[w['id']] = []
            for f in self._images(w['id']):
                h = hashlib.sha256(f.read_bytes()).hexdigest()
                if h not in seen:
                    seen.add(h)
                    self.pics[w['id']].append(f)
        if self.cfg.get('spare_from_dropped', True) and drop:  # covers of works left off the page (the pictures are fine)
            for i, f in enumerate(f for w in drop for f in self._images(w['id'])):
                h = hashlib.sha256(f.read_bytes()).hexdigest()
                if h not in seen:
                    seen.add(h)
                    self.pics[self.works[i % len(self.works)]['id']].append(f)
        self.n_img = sum(len(v) for v in self.pics.values())
        if self.n_img < 13:  # + header and footer logo = the gate's 15
            sys.exit('%s 图片一共 %d 张，单页至少要 13 张内容图（每张只用一次）' % (self.host, self.n_img))
        # rich: enough pictures for thumbnails in the ranking and side lists (~41); otherwise those rows are text-only
        self.rich = self.n_img >= 41
        self.has_beats = any(w['beats'] for w in self.works)
        self.bw = ('分%s梗概' % (self.unit if self.unit else '集')) if self.has_beats else '看点'
        self.used = set()
        g = Counter(w['genre'] for w in self.works)
        self.genres = [x for x, _ in g.most_common()]
        if len(self.genres) < 3:
            sys.exit('题材少于 3 类，版块不够分：%s' % self.genres)
        self.G = {x: [w for w in self.works if w['genre'] == x] for x in self.genres}

    def bad(self, text):
        t = text.replace(self.brand, '')
        return bool(O.WORD_RE.search(t) or SCHOOL.search(t) or any(x in t for x in O.CROSS.get(self.typ, [])))

    def ok(self, *cands):
        """first candidate snippet without banned / school / cross-type words"""
        for c in cands:
            if c and not self.bad(c):
                return c
        return ''

    def t(self, key, **kw):
        """site's own phrasing for a boilerplate slot (stable per host + key)"""
        v = random.Random(self.host + '|' + key).choice(TXT[key])
        return v.format(**dict(self.ctx, **kw)) if isinstance(v, str) else v

    # -------------------------------------------------------------- images
    def _images(self, wid):
        if self.cfg.get('images', {}).get(wid):
            return [Path(p) for p in self.cfg['images'][wid]]
        pools = self.cfg['pool'] if isinstance(self.cfg['pool'], list) else [self.cfg['pool']]  # extra dirs top up a short pool
        first, rest = [], []
        for pool in map(Path, pools):
            first += [p for p in pool.glob(wid + '.*') if p.suffix.lower() in IMG_EXT]
            rest += sorted(p for p in pool.glob(wid + '-*') if p.suffix.lower() in IMG_EXT)
        return first + rest

    def pic(self, wid, size='card'):
        """Next unused image of this work → webp in img/; falls back to another work's spare image."""
        order = [wid] + sorted(self.pics, key=lambda k: -len([p for p in self.pics[k] if p not in self.used]))
        for k in order:
            free = [p for p in self.pics[k] if p not in self.used]
            if free:
                src = free[0]
                break
        else:
            return None  # out of pictures: callers render text-only
        self.used.add(src)
        w, h = {'card': (480, 640), 'big': (720, 960), 'thumb': (150, 200), 'tall': (540, 960), 'wide': (960, 540)}[size]
        name = '%s-%d%s.webp' % (k, self.pics[k].index(src), '' if size == 'card' else size[0])
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(src), '-vf',
                        'scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d' % (w, h, w, h),
                        '-c:v', 'libwebp', '-quality', '78', str(self.out / 'img' / name)], check=True)
        return '/img/' + name, w, h

    @staticmethod
    def img(uwh, alt, lazy=True):
        if not uwh:
            return ''
        u, w, h = uwh
        return '<img src="%s" alt="%s" width="%d" height="%d"%s>' % (u, E(alt), w, h, ' loading="lazy" decoding="async"' if lazy else '')

    def pick(self, key):
        return self.rnd.choice(LEADS[key])

    # -------------------------------------------------------------- blocks
    def card(self, w, badge=None, meta=None, text=None):
        n = len(w['beats'])
        im = self.img(self.pic(w['id']), w['title'] + ' 剧照')
        head = '<div class="ph">%s<span class="gn">%s</span></div>' % (im, E(badge or w['genre'])) if im else \
            '<div class="ph np"><span class="gn">%s</span></div>' % E(badge or w['genre'])
        return ('<article class="cd%s">%s<div class="bd"><h3>%s</h3>'
                '<p class="mt">%s</p><p>%s</p></div></article>'
                % ('' if im else ' tx', head, E(w['title']),
                   E(meta or ('%s · 共%d%s' % (w['channel'], n, self.unit) if n else w['channel'])), E(self.ok(text, w['summary']))))

    def grid(self, sid, title, lead, works, cols):
        return ('<section class="sec" id="%s"><div class="hd"><h2>%s</h2><p>%s</p></div><div class="gd c%d">%s</div></section>'
                % (sid, E(title), E(lead), cols, ''.join(self.card(w) for w in works)))

    def big_list(self, sid, title, lead, big, small):
        rows = ''.join('<li>%s<div><h3>%s</h3><p class="mt">%s · %s</p><p>%s</p></div></li>'
                       % (self.thumb(w), E(w['title']), E(w['genre']), E(w['channel']),
                          E(self.ok(*(w['beats'][:1] + [w.get('tip'), w['summary']])))) for w in small)
        im = self.img(self.pic(big['id'], 'big'), big['title'] + ' 剧照')
        return ('<section class="sec" id="%s"><div class="hd"><h2>%s</h2><p>%s</p></div><div class="bl"><article class="bg%s">%s'
                '<div class="cap"><span class="gn">%s</span><h3>%s</h3><p>%s</p></div></article><ul class="sl">%s</ul></div></section>'
                % (sid, E(title), E(lead), '' if im else ' np', im, E(big['genre']),
                   E(big['title']), E(big['summary']), rows))

    def thumb(self, w):
        return self.img(self.pic(w['id'], 'thumb'), w['title'] + ' 剧照') if self.rich else ''

    def take(self, pool, n, avoid=()):
        """n works from pool (cycling the rest of the site when short), not in avoid."""
        out = [w for w in pool if w['id'] not in avoid][:n]
        for w in self.works:
            if len(out) >= n:
                break
            if w not in out and w['id'] not in avoid:
                out.append(w)
        return out

    # -------------------------------------------------------------- title / desc
    def title_desc(self):
        acts = O.ACTIONS.get(self.typ, O.ACTIONS['视频'])
        ending = O.ENDINGS.get(self.typ, O.ENDINGS_DEFAULT)
        g1, g2 = self.genres[0][:2], self.genres[1][:2]
        tail = self.cfg.get('tail') or '%s%s%s%s%s' % (self.rnd.choice(['热门', '爆款', '新上']), self.noun if len(self.noun) <= 3 else '',
                                                       acts[self.rnd.randrange(len(acts))], g1 + g2, ending[0])
        title = '%s %s - %s' % (self.brand, tail, self.short)
        gs = '、'.join(self.genres[:3])
        desc = self.cfg.get('desc') or (
            '%s收录%s等%d部原创%s，按%s整理成片单与%s。每部附编辑点评，新一%s上线写明真实日期，%s。'
            % (self.brand, gs, len(self.works), self.noun, '场景频道' if len(self.channels) > 1 else '题材', self.bw,
               self.unit if self.has_beats else '部', self.rnd.choice(['每周持续补充', '隔几天就有新的', '按周慢慢补齐'])))
        e1, w1 = O.check_title(title, self.brand, self.short, self.typ)
        e2, w2 = O.check_desc(desc, self.brand)
        for m in w1 + w2:
            print('  · ' + m)
        if e1 + e2:
            sys.exit('标题/描述不合规：\n  ' + '\n  '.join(e1 + e2) + '\n（在 site.json 里给 tail / desc）')
        return title, desc

    # -------------------------------------------------------------- page
    def build(self):
        if self.out.exists():
            shutil.rmtree(self.out, onexc=lambda fn, p, e: (os.chmod(p, 0o777), fn(p)))
        (self.out / 'img').mkdir(parents=True)
        fav = self.cfg.get('favicon') or 'auto'
        if fav == 'auto':
            self.make_favicon()
        elif Path(fav).is_file():
            shutil.copy2(fav, self.out / 'favicon.ico')
        else:
            sys.exit('favicon 不存在：' + fav)
        self.fv = hashlib.sha1((self.out / 'favicon.ico').read_bytes()).hexdigest()[:8]  # ?v= so browsers drop a cached old icon
        title, desc = self.title_desc()
        B, n_b = self.brand, len(self.brand)
        g = self.genres
        A, Bg, C = self.G[g[0]], self.G[g[1]], self.G[g[2]]
        video = self.typ in O.VIDEO_TYPES
        sec_ids = {'g0': 'g1', 'g1': 'g2', 'g2': 'g3'}
        w0 = (self.W.get(self.cfg.get('feature')) or self.works[0])
        self.ctx = dict(B=B, noun=self.noun, bw=self.bw, n=len(self.works), g0=g[0], g1=g[1], g2=g[2], n0=len(A), n1=len(Bg), n2=len(C),
                        ch0=self.channels[0]['name'], ch1=self.channels[1 % len(self.channels)]['name'], nch=len(self.channels),
                        chs='、'.join(c['name'] for c in self.channels[:4]), w0='《%s》' % w0['title'], s0=self.ok(w0['summary']),
                        root=self.root, d=self.today, y=self.year, S=self.short)
        for k in ('h_ku', 'h_new', 'h_rank', 'h_rv', 'h_cj', 'h_tags', 'h_guide', 'h_upd'):
            self.ctx[k] = self.t(k)

        # hero: video types → decorative player (短剧 vertical, others horizontal); others → poster shelf
        feat = self.W.get(self.cfg.get('feature')) or self.works[-1]
        if video:
            tall = self.typ == '短剧'
            eps = ''.join('<a href="#ku" title="%s">%02d</a>' % (E(w['title']), i + 1) for i, w in enumerate(self.works[:12]))
            vis = ('<div class="player%s" data-player><a class="scr" href="#ku" aria-label="去片库">%s<span class="pl" aria-hidden="true">▶</span>'
                   '<span class="nm">%s · 第1%s</span><span class="bar"><i style="width:%d%%"></i></span></a><div class="eps"><b>选集</b>%s</div></div>'
                   % (' tall' if tall else '', self.img(self.pic(feat['id'], 'tall' if tall else 'wide'), feat['title'] + ' 剧照', lazy=False),
                      E(feat['title']), self.unit, self.rnd.randint(18, 42), eps))
        else:
            vis = '<div class="shelf">%s</div>' % ''.join(self.img(self.pic(w['id'], 'thumb'), w['title'] + ' 封面', lazy=False)
                                                          for w in self.take(self.works[::-1], 6))
        form = FORM.get(self.typ, ['全集', '完结', '合集'])
        tags = ''.join('<li>%s</li>' % t for t in form + [x[:4] for x in g[:5]])
        side = ['', ' flip'][self.slot % 2]
        hero = ('<section class="hero%s"><div class="ht"><h1>%s</h1><p class="lead">%s</p><p>%s</p><ul class="tg">%s</ul><p class="cta"><a class="b1" href="#ku">%s</a>'
                '<a class="b2" href="#new">%s</a></p></div>%s</section>'
                % (side, E(title), E(desc), E(self.t('hero_p')), tags, E(self.t('hero_b1')), E(self.ctx['h_new']), vis))

        guide = ('<section class="sec" id="guide"><div class="hd"><h2>%s</h2><p>%s</p></div><div class="gdn">%s'
                 '<a href="#cj"><b>%s</b><span>%d个频道</span></a></div><ol class="stp">%s</ol></section>'
                 % (E(self.ctx['h_guide']), E(self.t('guide_sub')),
                    ''.join('<a href="#%s"><b>%s</b><span>%d部</span></a>' % (sec_ids['g%d' % i], E(x), len(self.G[x])) for i, x in enumerate(g[:3])),
                    E(self.ctx['h_cj']), len(self.channels), ''.join('<li>%s</li>' % E(x.format(**self.ctx)) for x in self.t('steps'))))
        # brand in headings: ≤5 字 → 1st & 3rd image section + ranking; 6 字 → 1st only; >6 → none
        h1st = (B + self.ctx['h_ku']) if n_b <= 6 else self.ctx['h_ku']
        h3rd = (B + g[1]) if n_b <= 5 else g[1]
        hrank = (B + self.ctx['h_rank']) if n_b <= 5 else self.ctx['h_rank']
        ku = [A[0], Bg[0], C[0], A[1 % len(A)], Bg[1 % len(Bg)], C[1 % len(C)]]
        ku = self.take(ku, 6)
        s_ku = self.grid('ku', h1st, self.t('l_ku'), ku, 3)
        rank = self.take([w for w in self.works if w not in ku], 10)
        rows = ''.join('<li><em>%02d</em>%s<div><h3>%s</h3><p class="mt">%s · %s</p><p>%s</p></div></li>'
                       % (i + 1, self.thumb(w), E(w['title']), E(w['genre']), E(w['channel']),
                          E(self.ok(w.get('tip'), w['summary']))) for i, w in enumerate(rank))
        s_rank = ('<section class="sec" id="rank"><div class="hd"><h2>%s</h2><p>%s</p></div><ol class="rk">%s</ol></section>'
                  % (E(hrank), E(self.t('l_rank')), rows))
        s_a = self.big_list('g1', g[0], self.t('l_g0', g=g[0], n=len(A), w0='《%s》' % A[0]['title']), A[0], self.take(A[1:], 4, avoid={A[0]['id']}))
        s_b = self.grid('g2', h3rd, self.t('l_g1', g=g[1], n=len(Bg), w0='《%s》' % Bg[0]['title']), self.take(Bg, 6), 3)
        n2 = sum(len(w['beats']) for w in self.works) if self.has_beats else sum(len(w.get('hl') or []) for w in self.works)
        stat = ('<section class="st" aria-label="片单数据"><div><b>%d</b><span>%s</span></div><div><b>%d</b><span>%s</span></div>'
                '<div><b>%d</b><span>个频道</span></div><div><b>%d</b><span>类题材</span></div></section>'
                % (len(self.works), self.t('stat_n'), n2, ('%s梗概' % self.unit) if self.has_beats else '条看点', len(self.channels), len(g)))
        revs = ''.join('<article class="rv"><h3>《%s》</h3><p>%s</p><p class="mt">%s · %s</p></article>'
                       % (E(w['title']), E(self.ok(*((w.get('hl') or []) + [w.get('tip'), w['summary']]))), E(self.ctx['h_rv']), E(w['genre']))
                       for w in self.take(self.works[1::2], 6))
        s_rv = '<section class="sec" id="rv"><div class="hd"><h2>%s</h2><p>%s</p></div><div class="rvs">%s</div></section>' % (
            E(self.ctx['h_rv']), E(self.t('l_rv')), revs)
        s_c = self.big_list('g3', g[2], self.t('l_g2', g=g[2], n=len(C), w0='《%s》' % C[-1]['title']), C[-1], self.take(C[:-1], 4, avoid={C[-1]['id']}))
        upd = ('<section class="sec" id="upd"><div class="hd"><h2>%s</h2></div><ul class="up"><li><time>%s</time>%s</li></ul></section>'
               % (E(self.ctx['h_upd']), self.today, E(self.t('upd', k=n2, bw=self.bw if self.has_beats else '看点'))))
        news = sorted(self.works, key=lambda w: w['id'], reverse=True)[:4]
        s_new = ('<section class="sec" id="new"><div class="hd"><h2>%s</h2><p>%s</p></div><div class="gd c4">%s</div></section>'
                 % (E(self.ctx['h_new']), E(self.t('l_new', w0='《%s》' % news[0]['title'])), ''.join(self.card(w, badge=w['eps'][-1]['label'] if w['eps'] else '新上线', meta='%s · %s' % (w['channel'], self.today),
                                                  text=self.ok(*(w['beats'][-1:] + [w.get('tip'), w['summary']]))) for w in news)))
        chs = self.channels[:4] if len(self.channels) >= 4 else self.channels
        cj_cards = []
        for ch in chs:
            ws = [it['id'] for it in ch['items'] if it['id'] in self.W]
            if ws:
                cj_cards.append(self.card(self.W[ws[-1]], badge='%d部' % len(ws), meta=ch['name'],
                                          text=self.ok(ch.get('desc', '').split('，', 1)[-1], ch['name'])))
        s_cj = ('<section class="sec" id="cj"><div class="hd"><h2>%s</h2><p>%s</p></div><div class="gd c%d">%s</div></section>'
                % (E(self.ctx['h_cj']), E(self.t('l_cj')), len(cj_cards), ''.join(cj_cards)))
        tw = form + g[:5] + [c['name'] for c in self.channels[:4] if not self.bad(c['name'])] + ['编辑推荐']
        tagw = ('<section class="sec" id="tags"><div class="hd"><h2>%s</h2><p>%s</p></div><ul class="tw">%s</ul></section>'
                % (E(self.ctx['h_tags']), E(self.t('l_tags')), ''.join('<li><a href="#%s">%s</a></li>' % ('rank' if t == '编辑推荐' else 'ku', E(t)) for t in tw)))
        rf = random.Random(self.host + '|faq')
        pool = list(range(len(FAQ)))
        keep = [0, 5] + rf.sample([i for i in pool if i not in (0, 5)], 4)  # always: what it is, how to report errors
        faq = []
        for i in sorted(keep):
            q, a = FAQ[i]
            faq.append((rf.choice(q).format(**self.ctx), rf.choice(a).format(**self.ctx)))
        faq = [(q, a) for q, a in faq if a.strip()]
        s_faq = ('<section class="sec" id="faq"><div class="hd"><h2>常见问题</h2><p>%s</p></div><div class="fq">%s</div></section>'
                 % (E(self.t('faq_sub')), ''.join('<details%s><summary>%s</summary><p>%s</p></details>' % (' open' if i == 0 else '', E(q), E(a)) for i, (q, a) in enumerate(faq))))
        cta = ('<section class="cx"><h2>%s</h2><p>%s</p><p class="cta"><a class="b1" href="#rank">%s</a><a class="b2" href="#guide">%s</a></p></section>'
               % (E(self.t('cta_h')), E(self.t('cta_p')), E(self.t('cta_b1')), E(self.t('cta_b2'))))

        nav = [('ku', self.ctx['h_ku']), ('g1', g[0]), ('g2', g[1]), ('g3', g[2]), ('new', self.ctx['h_new']), ('faq', '常见问题')]
        foot = self.footer(nav, rank)
        # 早区：导航 + 片库；中区：榜单/数据/点评/更新 插在卡片行之间；晚区：上新/频道/标签；然后常见问题 → 行动按钮
        body = [hero, guide, s_ku, s_rank, s_a, stat, s_b, s_rv, s_c, upd, s_new, s_cj, tagw, s_faq, cta]
        ld = [{'@context': 'https://schema.org', '@type': 'WebSite', 'name': B, 'url': 'https://%s/' % self.host, 'inLanguage': 'zh-CN'},
              {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
                  {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]
        kw = ','.join([B] + ['%s%s' % (x, self.noun) for x in g[:4]] + form[:2])
        tj = ''
        if self.stage == 'full' and self.cfg.get('tongji'):
            tj = ('<script>\nvar _hmt = _hmt || [];\n(function() {\n  var hm = document.createElement("script");\n'
                  '  hm.src = "https://hm.baidu.com/hm.js?%s";\n  var s = document.getElementsByTagName("script")[0]; \n'
                  '  s.parentNode.insertBefore(hm, s);\n})();\n</script>\n' % self.cfg['tongji'])
        page = ('<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
                '<meta http-equiv="Cache-Control" content="no-transform" />\n<meta http-equiv="Cache-Control" content="no-siteapp" />\n'
                '<title>%s</title>\n<meta name="description" content="%s">\n<meta name="keywords" content="%s">\n'
                '<link rel="canonical" href="https://%s/">\n<link rel="icon" href="/favicon.ico?v=%s" sizes="48x48">\n%s'
                '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n<meta property="og:url" content="https://%s/">\n'
                '<style>%s</style>\n%s\n%s</head>\n<body>\n'
                '<header class="tp" id="top"><a class="lg" href="/"><img src="%s" alt="%s" width="32" height="32"><span>%s</span></a><nav>%s</nav></header>\n'
                '<main>%s</main>\n%s\n<script>%s</script>\n</body>\n</html>\n'
                % (E(title), E(desc), E(kw), self.host, self.fv, ('<link rel="icon" href="/favicon.svg?v=%s" type="image/svg+xml">\n<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=%s">\n' % (self.fv, self.fv)
                   if getattr(self, 'icons', False) else ''), E(title), E(desc), self.host, self.css(),
                   ''.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False, indent=1) for x in ld), tj,
                   self.logo, E(B), E(B), ''.join('<a href="#%s">%s</a>' % (a, E(n)) for a, n in nav), ''.join(body), foot, SPY))
        (self.out / 'index.html').write_text(page, encoding='utf-8', newline='\n')
        if self.stage == 'full' and self.cfg.get('robots', True):  # indexed sites keep a sitemap (one URL); bare stage: none (404)
            (self.out / 'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: https://%s/sitemap.xml\n' % self.host, encoding='utf-8', newline='\n')
            (self.out / 'sitemap.xml').write_text(
                '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                '<url><loc>https://%s/</loc><lastmod>%s</lastmod></url>\n</urlset>\n' % (self.host, self.today), encoding='utf-8', newline='\n')
        print('OK %s | %s | 图片 %d 张（每张一次）| %d 字节' % (self.out / 'index.html', title, len(self.used), len(page.encode())))

    FONTS = ['C:/Windows/Fonts/msyhbd.ttc', 'C:/Windows/Fonts/simhei.ttf', 'C:/Windows/Fonts/NotoSansSC-VF.ttf',
             '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', '/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc',
             '/System/Library/Fonts/PingFang.ttc']

    def make_favicon(self):
        """Brand's first character, white on the palette accent, rounded square → favicon.ico (16/32/48),
        apple-touch-icon.png (180), favicon.svg. Readable in a browser tab, unlike a hash pattern."""
        try:
            from PIL import Image, ImageDraw, ImageFont
        except ImportError:
            sys.exit('favicon=auto 需要 Pillow（pip install pillow），或在 site.json 给 favicon 文件路径')
        ch = self.cfg.get('favicon_char') or self.brand[0]
        font = next((f for f in [self.cfg.get('font')] + self.FONTS if f and Path(f).is_file()), None)
        if not font:
            sys.exit('找不到中文粗体字体，请在 site.json 的 font 指定')
        ac = self.palette[4]
        S = 512
        im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, S - 1, S - 1), radius=S // 5, fill=ac)
        f = ImageFont.truetype(font, int(S * .7))
        x0, y0, x1, y1 = d.textbbox((0, 0), ch, font=f)
        d.text(((S - (x1 - x0)) / 2 - x0, (S - (y1 - y0)) / 2 - y0), ch, font=f, fill='white')
        im.save(self.out / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
        bgc = Image.new('RGBA', (S, S), ac)  # apple-touch: opaque, iOS rounds the corners itself
        bgc.alpha_composite(im)
        bgc.convert('RGB').resize((180, 180), Image.LANCZOS).save(self.out / 'apple-touch-icon.png', optimize=True)
        (self.out / 'favicon.svg').write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="13" fill="%s"/>'
            '<text x="32" y="33" font-size="44" font-weight="700" fill="#fff" text-anchor="middle" dominant-baseline="central" '
            'font-family="PingFang SC,Microsoft YaHei,Noto Sans SC,sans-serif">%s</text></svg>\n' % (ac, E(ch)), encoding='utf-8')
        self.icons = True

    @property
    def logo(self):
        return '/apple-touch-icon.png' if getattr(self, 'icons', False) else '/favicon.ico'

    def footer(self, nav, rank):
        B = self.brand
        intro = ('<div class="fa"><p class="fb"><img src="%s" alt="%s" width="28" height="28">%s</p><p>%s</p>'
                 '<p>联系：<a href="mailto:hello@%s">hello@%s</a></p></div>' % (self.logo, E(B), E(B), E(self.t('foot_intro')), self.root, self.root))
        fh, hp = self.t('foot_h'), self.t('help')
        cols = ('<div><h4>%s</h4><ul>%s</ul></div><div><h4>%s</h4><ul>%s</ul></div>'
                '<div><h4>%s</h4><ul><li><a href="#faq">%s</a></li><li><a href="#guide">%s</a></li><li><a href="#rv">%s</a></li>'
                '<li><a href="#top">%s</a></li></ul></div>'
                % (fh[0], ''.join('<li><a href="#%s">%s</a></li>' % (a, E(n)) for a, n in nav[:5]),
                   fh[1], ''.join('<li><a href="#rank">%s</a></li>' % E(w['title']) for w in rank[:5]), fh[2], *hp))
        tags = ('<div class="ftg"><h4>%s</h4><ul class="tg"><li>%s</li>%s</ul></div>'
                % (fh[3], E(B), ''.join('<li>%s</li>' % E(x) for x in FORM.get(self.typ, [])[:2] + self.genres[:4])))
        cp = '<p class="cp">%s</p>' % E(self.t('cp'))
        kind = self.slot % 3  # 0 左介绍右三列 / 1 上品牌一行下四列 / 2 全部居中
        return '<footer class="ft f%d">%s%s%s%s</footer>' % (kind, intro, cols, tags, cp)

    @property
    def palette(self):
        return PALETTES[self.slot % len(PALETTES)]

    def css(self):
        bg, sf, fg, mu, ac, a2, ln, dk = self.palette
        return (':root{--bg:%s;--sf:%s;--fg:%s;--mu:%s;--ac:%s;--a2:%s;--ln:%s;--dk:%s;--r:%dpx}' % (bg, sf, fg, mu, ac, a2, ln, dk, self.rnd.choice([12, 16, 20]))) + CSS


# header tabs: highlight the section being read (and the one clicked)
SPY = ("(function(){var L=[].slice.call(document.querySelectorAll('.tp nav a'));if(!L.length||!('IntersectionObserver' in window))return;"
       "function on(id){L.forEach(function(a){if(a.getAttribute('href')==='#'+id)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');});}"
       "var o=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)on(e.target.id);});},{rootMargin:'-30% 0px -60% 0px'});"
       "L.forEach(function(a){var t=document.getElementById(a.getAttribute('href').slice(1));if(t)o.observe(t);a.addEventListener('click',function(){on(t.id);});});})();")

CSS = """
*,*::before,*::after{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.75 "PingFang SC","Microsoft YaHei",system-ui,sans-serif}
a{color:inherit;text-decoration:none}
img{display:block;max-width:100%;height:auto}
.tp{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:24px;padding:10px max(16px,calc((100% - 1200px)/2));background:var(--bg);border-bottom:1px solid var(--ln)}
.lg{display:flex;align-items:center;gap:8px;font-weight:800;font-size:18px;flex:none}
.lg img{border-radius:8px}
.tp nav{display:flex;flex-wrap:wrap;gap:8px;font-size:14px}
.tp nav a{padding:5px 14px;border-radius:999px;border:1px solid var(--ln);background:var(--sf);color:var(--fg);font-weight:600;line-height:1.5;transition:background .15s,color .15s,border-color .15s}
.tp nav a:hover{border-color:var(--ac);color:var(--ac)}
.tp nav a[aria-current]{background:var(--ac);border-color:var(--ac);color:#fff}
section[id]{scroll-margin-top:72px}
main{max-width:1200px;margin:0 auto;padding:0 16px}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,440px);gap:40px;align-items:center;padding:44px 0 36px}
.hero:has(.tall){grid-template-columns:minmax(0,1fr) 340px}
.hero.flip>.ht{order:2}
.hero h1{font-size:clamp(26px,3.4vw,40px);line-height:1.3;margin:0 0 14px}
.lead{font-size:17px;margin:0 0 10px}
.hero p{color:var(--mu)}
.hero .lead{color:var(--fg)}
.tg{display:flex;flex-wrap:wrap;gap:8px;list-style:none;margin:14px 0;padding:0}
.tg li{padding:3px 12px;border-radius:999px;background:var(--sf);border:1px solid var(--ln);font-size:13px;color:var(--mu)}
.cta{display:flex;flex-wrap:wrap;gap:12px;margin-top:18px}
.cta a{padding:10px 22px;border-radius:999px;font-weight:700}
.b1{background:var(--ac);color:#fff}
.b2{border:1px solid var(--ac);color:var(--ac)}
.player{background:var(--dk);border-radius:22px;padding:10px;box-shadow:0 18px 40px rgba(0,0,0,.18)}
.scr{position:relative;display:block;border-radius:14px;overflow:hidden;aspect-ratio:16/9}
.tall .scr{aspect-ratio:9/16}
.scr img{width:100%;height:100%;object-fit:cover}
.pl{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:64px;height:64px;border-radius:50%;background:rgba(255,255,255,.88);color:var(--ac);display:grid;place-items:center;font-size:24px;padding-left:4px}
.nm{position:absolute;left:14px;bottom:26px;color:#fff;font-weight:700;text-shadow:0 1px 6px rgba(0,0,0,.6)}
.bar{position:absolute;left:14px;right:14px;bottom:14px;height:4px;border-radius:4px;background:rgba(255,255,255,.35)}
.bar i{display:block;height:100%;border-radius:4px;background:var(--a2)}
.eps{display:flex;flex-wrap:wrap;gap:6px;padding:10px 2px 2px;align-items:center}
.eps b{color:#f1f1f1;font-size:12px;margin-right:4px}
.eps a{min-width:34px;text-align:center;padding:3px 0;border-radius:8px;background:rgba(255,255,255,.12);color:#f1f1f1;font-size:12px}
.eps a:hover{background:var(--ac)}
.shelf{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.shelf img{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:10px}
.sec{padding:30px 0}
.hd{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 16px;margin-bottom:16px}
.hd h2{font-size:24px;margin:0}
.hd p{margin:0;color:var(--mu)}
.gd{display:grid;gap:18px}
.c3{grid-template-columns:repeat(3,minmax(0,1fr))}
.c4{grid-template-columns:repeat(4,minmax(0,1fr))}
.c2{grid-template-columns:repeat(2,minmax(0,1fr))}
.cd{background:var(--sf);border:1px solid var(--ln);border-radius:var(--r);overflow:hidden;display:flex;flex-direction:column}
.ph{position:relative}
.ph img{width:100%;aspect-ratio:3/4;object-fit:cover}
.ph.np{height:44px}
.cd.tx .bd{padding-top:4px}
.bg.np{background:linear-gradient(160deg,var(--ac),var(--dk));min-height:320px}
.gn{position:absolute;left:10px;top:10px;padding:2px 10px;border-radius:999px;background:rgba(0,0,0,.66);color:#fff;font-size:12px}
.bd{padding:12px 14px 14px}
.bd h3,.bl h3,.rk h3,.rv h3{font-size:16px;margin:0 0 4px}
.bd p{margin:0;font-size:13.5px;color:var(--mu)}
.mt{font-size:12.5px!important;color:var(--ac)!important;margin-bottom:4px!important}
.bl{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:20px}
.bg{position:relative;border-radius:var(--r);overflow:hidden}
.bg img{width:100%;height:100%;object-fit:cover;aspect-ratio:3/4}
.cap{position:absolute;left:0;right:0;bottom:0;padding:60px 18px 18px;background:linear-gradient(transparent,rgba(0,0,0,.82));color:#fff}
.cap .gn{position:static;display:inline-block;margin-bottom:6px;background:var(--ac)}
.cap p{margin:0;font-size:14px;color:#eee}
.sl{list-style:none;margin:0;padding:0;display:grid;gap:14px}
.sl li,.rk li{display:flex;gap:14px;background:var(--sf);border:1px solid var(--ln);border-radius:var(--r);padding:12px;align-items:center}
.sl img,.rk img{width:96px;height:128px;object-fit:cover;border-radius:10px;flex:none}
.sl p,.rk p{margin:0;font-size:13.5px;color:var(--mu)}
.rk{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.rk em{font-style:normal;font-size:26px;font-weight:800;color:var(--a2);width:34px;flex:none;text-align:center}
.rk img{width:72px;height:96px}
.st{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:10px 0;padding:22px;border-radius:var(--r);background:linear-gradient(120deg,var(--ac),var(--a2));color:#fff;text-align:center}
.st b{display:block;font-size:30px;line-height:1.2}
.st span{font-size:13px}
.rvs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.rv{background:var(--sf);border:1px solid var(--ln);border-left:4px solid var(--a2);border-radius:var(--r);padding:16px}
.rv p{margin:0 0 6px}
.gdn{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.gdn a{background:var(--sf);border:1px solid var(--ln);border-radius:var(--r);padding:14px 16px}
.gdn a:hover{border-color:var(--ac)}
.gdn b{display:block;font-size:17px;color:var(--ac)}
.gdn span{font-size:13px;color:var(--mu)}
.stp{margin:14px 0 0;padding-left:22px;color:var(--mu)}
.tw{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:10px}
.tw a{display:block;padding:6px 16px;border-radius:999px;background:var(--sf);border:1px solid var(--ln)}
.tw a:hover{color:var(--ac);border-color:var(--ac)}
.fq details{background:var(--sf);border:1px solid var(--ln);border-radius:12px;padding:12px 16px;margin-bottom:10px}
.fq summary{cursor:pointer;font-weight:700}
.fq p{margin:8px 0 0;color:var(--mu)}
.up{list-style:none;margin:0;padding:0}
.up li{padding:10px 0;border-bottom:1px dashed var(--ln)}
.up time{display:inline-block;min-width:110px;color:var(--ac);font-weight:700}
.cx{margin:20px 0;padding:30px;border-radius:var(--r);background:var(--dk);color:#fff;text-align:center}
.cx h2{margin:0 0 6px}
.cx p{color:#e8e8e8;margin:0}
.cx .cta{justify-content:center}
.cx .b2{color:#fff;border-color:#fff}
.ft{max-width:1200px;margin:30px auto 0;padding:30px 16px 24px;border-top:1px solid var(--ln);display:grid;gap:24px;font-size:14px;color:var(--mu)}
.ft.f0{grid-template-columns:2fr 1fr 1fr 1fr}
.ft.f1{grid-template-columns:repeat(4,1fr)}
.ft.f1 .fa{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:6px 24px;align-items:center}
.ft.f1 .fa p{margin:0}
.ft.f1 .ftg{grid-column:auto}
.ft.f2{grid-template-columns:repeat(3,1fr);text-align:center}
.ft.f2 .fa{grid-column:1/-1}
.ft.f2 .fb,.ft.f2 .tg{justify-content:center}
.ft h4{margin:0 0 8px;color:var(--fg)}
.ft ul{list-style:none;margin:0;padding:0}
.ft li{margin:4px 0}
.ft a:hover{color:var(--ac)}
.fb{display:flex;align-items:center;gap:8px;font-weight:800;color:var(--fg);font-size:17px;margin:0 0 6px}
.ft .tg{margin:0}
.ftg{grid-column:1/-1}
.cp{grid-column:1/-1;text-align:center;margin:10px 0 0}
@media(max-width:900px){.hero,.hero:has(.tall){grid-template-columns:1fr}.hero.flip>.ht{order:0}.player{max-width:560px;width:100%;margin:0 auto}
.tall{max-width:340px}.c4,.gdn{grid-template-columns:repeat(2,minmax(0,1fr))}.bl,.rk{grid-template-columns:1fr}.rvs{grid-template-columns:1fr 1fr}
.ft.f0,.ft.f1,.ft.f2{grid-template-columns:1fr 1fr}.ft .fa{grid-column:1/-1} }
@media(max-width:600px){.tp{flex-wrap:wrap;gap:8px 16px}.tp nav{gap:6px}.tp nav a{padding:4px 11px;font-size:13px}section[id]{scroll-margin-top:120px}.c3{grid-template-columns:repeat(2,minmax(0,1fr))}.gd{gap:12px}.rvs{grid-template-columns:1fr}
.st{grid-template-columns:repeat(2,1fr)}.sl img{width:80px;height:107px}.bd{padding:10px} }
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--config', required=True, nargs='+', help='一个或多个 site.json')
    ap.add_argument('--out', default='建站批量/onepage_out')
    ap.add_argument('--slot', type=int, help='批内轮换起点（默认按第一个站的域名算；下一批接着上一批的数往后排）')
    ap.add_argument('--stage', choices=['bare', 'full'], default='bare', help='bare=裸站：不写统计代码（robots/sitemap 本来就不生成）')
    a = ap.parse_args()
    import glob
    files = [f for c in a.config for f in (sorted(glob.glob(c)) or [c])]  # PowerShell does not expand *.json
    cfgs = [json.loads(Path(c).read_text(encoding='utf-8-sig')) for c in files]
    base = a.slot if a.slot is not None else cfgs[0]['slot'] if 'slot' in cfgs[0] else int(hashlib.sha1(cfgs[0]['host'].encode()).hexdigest()[:8], 16) % 30
    bad = []
    for i, cfg in enumerate(cfgs):
        try:
            Page(cfg, a.out, a.stage, i, base).build()
        except SystemExit as e:  # one site's problem must not stop the batch
            bad.append(cfg.get('host'))
            print('FAIL %s: %s' % (cfg.get('host'), e))
    if bad:
        print('失败 %d 站：%s' % (len(bad), ', '.join(bad)))
        sys.exit(1)


if __name__ == '__main__':
    main()
