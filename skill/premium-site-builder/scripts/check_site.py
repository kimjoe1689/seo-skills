# -*- coding: utf-8 -*-
import argparse, os, re, sys, glob
from html.parser import HTMLParser
from urllib.parse import unquote

ap = argparse.ArgumentParser(description='精品建站门禁(针对 build_site.py v3 输出: 目录式网址)')
ap.add_argument('--site', required=True)
ap.add_argument('--line', required=True, help='完整关键词原行')
ap.add_argument('--min-per-channel', type=int, default=4)
ap.add_argument('--min-channels', type=int, default=4)
ap.add_argument('--min-total', type=int, default=16)
ap.add_argument('--min-body', type=int, default=380)
ap.add_argument('--type', choices=['video', 'comic', 'drama'])
a = ap.parse_args()


class P(HTMLParser):
    def __init__(s):
        super().__init__()
        s.title = ''; s.desc = ''; s.h1 = []; s.in_title = False; s.in_h1 = False
        s.imgs = []; s.hrefs = []; s.text = []; s.classes = set(); s.canon = ''; s.og = {}; s.skip = 0
        s.navs = []; s.cur_nav = None; s.h2 = []; s.in_h2 = False
    def handle_starttag(s, tag, at):
        at = dict(at)
        for cl in (at.get('class') or '').split(): s.classes.add(cl)
        if tag == 'title': s.in_title = True
        if tag == 'meta' and at.get('name') == 'description': s.desc = at.get('content', '')
        if tag == 'meta' and (at.get('property') or '').startswith('og:'): s.og[at['property']] = at.get('content', '')
        if tag == 'link' and at.get('rel') == 'canonical': s.canon = at.get('href', '')
        if tag == 'h1': s.in_h1 = True; s.h1.append('')
        if tag == 'h2': s.in_h2 = True; s.h2.append('')
        if tag in ('script', 'style'): s.skip += 1
        if tag == 'img': s.imgs.append((at.get('src', ''), at.get('alt', '')))
        if tag == 'nav': s.cur_nav = [at.get('aria-label', ''), 0]; s.navs.append(s.cur_nav)
        if tag == 'li' and s.cur_nav is not None: s.cur_nav[1] += 1
        if tag == 'a' and at.get('href'): s.hrefs.append(at['href'])
        if tag == 'link' and at.get('href') and at.get('rel') == 'stylesheet': s.hrefs.append(at['href'])
        if tag == 'script' and at.get('src'): s.hrefs.append(at['src'])
    def handle_endtag(s, tag):
        if tag == 'title': s.in_title = False
        if tag == 'h1': s.in_h1 = False
        if tag == 'h2': s.in_h2 = False
        if tag in ('script', 'style'): s.skip = max(0, s.skip - 1)
        if tag == 'nav': s.cur_nav = None
    def handle_data(s, d):
        if s.skip: return
        if s.in_title: s.title += d
        if s.in_h1 and s.h1: s.h1[-1] += d
        if s.in_h2 and s.h2: s.h2[-1] += d
        s.text.append(d)


errs = []; info = []
site = a.site
cssf = glob.glob(os.path.join(site, 'style.*.css')); jsf = glob.glob(os.path.join(site, 'app.*.js'))
if not cssf: errs.append('缺少样式文件')
if not jsf: errs.append('缺少脚本文件')
css = open(cssf[0], encoding='utf-8').read() if cssf else ''
css_classes = set(re.findall(r'\.([a-z]_[a-z0-9]{5,7})\b', css))
for need in ('sitemap.xml', 'robots.txt', 'sitemap.html', 'index.html'):
    if not os.path.exists(os.path.join(site, need)): errs.append('缺少 ' + need)
if os.path.exists(os.path.join(site, 'template.json')): errs.append('template.json 不得进入公开包')

pages = {}
for root, _, files in os.walk(site):
    for f in files:
        if f.endswith('.html'):
            rel = os.path.relpath(os.path.join(root, f), site).replace(os.sep, '/')
            url = '/' + rel[:-len('index.html')] if rel.endswith('index.html') else '/' + rel
            pages[url] = os.path.join(root, f)


def kind(u):
    if u == '/': return 'home'
    if u == '/sitemap.html': return 'sitemap'
    if u.startswith('/channel/'): return 'channel'
    if u.startswith('/tag/'): return 'tag'
    if re.fullmatch(r'/(video|comic|drama)/[^/]+/', u): return 'detail'
    if '/episode/' in u or '/chapter/' in u: return 'sub'
    return 'other'


K = {}
for u in pages: K.setdefault(kind(u), []).append(u)
info.append('页面 %d | 频道页 %d | 标签页 %d | 详情页 %d | 分集/章节页 %d' % (len(pages), len(K.get('channel', [])), len(K.get('tag', [])), len(K.get('detail', [])), len(K.get('sub', []))))
if len(K.get('channel', [])) < a.min_channels: errs.append('频道页 %d < %d' % (len(K.get('channel', [])), a.min_channels))
if len(K.get('detail', [])) < a.min_total: errs.append('详情页 %d < %d' % (len(K.get('detail', [])), a.min_total))


def exists_url(u):
    u = unquote(u.split('#')[0].split('?')[0])
    if not u.startswith('/'): return True
    p = os.path.join(site, u.lstrip('/'))
    return os.path.isfile(p) or os.path.isfile(os.path.join(p, 'index.html'))


parsed = {}; alltitles = {}
fields = [f.strip() for f in re.split(r'[|,，]\s*', a.line) if f.strip()]
for u, path in pages.items():
    t = open(path, encoding='utf-8').read()
    if '{{' in t or '}}' in t: errs.append('%s 残留占位符' % u)
    p = P(); p.feed(t); parsed[u] = p
    if not p.title.startswith(a.line): errs.append('%s title 未以完整原行开头' % u)
    if not p.desc.startswith(a.line): errs.append('%s meta description 未以完整原行开头' % u)
    if p.og.get('og:title', '').strip() != p.title.strip(): errs.append('%s og:title 与 title 不一致' % u)
    if not p.og.get('og:description', '').startswith(a.line): errs.append('%s og:description 未以完整原行开头' % u)
    if len(p.h1) != 1: errs.append('%s H1 数量 %d != 1' % (u, len(p.h1)))
    elif not p.h1[0].strip().startswith(a.line): errs.append('%s H1 未以完整原行开头' % u)
    host = p.canon[len('https://'):].split('/')[0] if p.canon.startswith('https://') else ''
    if not host or unquote(p.canon) != 'https://' + host + u: errs.append('%s canonical 不匹配 (%s)' % (u, p.canon))
    if p.title in alltitles: errs.append('%s title 与 %s 重复' % (u, alltitles[p.title]))
    alltitles[p.title] = u
    for src, alt in p.imgs:
        if src and not src.startswith(('http', 'data:')) and not exists_url(src): errs.append('%s 图片不存在 %s' % (u, src))
        if not alt.strip(): errs.append('%s 图片缺 alt %s' % (u, src))
    for h in p.hrefs:
        if h.startswith(('http', 'mailto', 'javascript', '#')): continue
        if not h.startswith('/'): errs.append('%s 使用相对链接 %s' % (u, h)); continue
        if not exists_url(h): errs.append('%s 链接目标不存在 %s' % (u, h))
    miss = [c for c in p.classes if c not in css_classes]
    if miss: errs.append('%s HTML 类在 CSS 中无规则: %s' % (u, miss[:4]))
    for tag in ('<header', '<main', '<section', '<article', '<nav', '<aside', '<footer'):
        if tag not in t: errs.append('%s 缺少语义标签 %s' % (u, tag))
    mn = [n for n in p.navs if n[0] == '主导航']
    if not mn or mn[0][1] != 4: errs.append('%s 主导航不是4个关键词' % u)
    if '相关搜索' not in ''.join(p.text): errs.append('%s 缺少相关搜索' % u)
    if 'contact@' not in t or '内容索引' not in t: errs.append('%s 页脚缺少联系/内容索引' % u)
    if not re.search(r'hm\.baidu\.com/hm\.js\?[0-9a-f]{32}', t): errs.append('%s 缺少百度统计代码' % u)
    if re.search(r'lorem|演示|占位|测试数据', t, re.I): errs.append('%s 残留演示/占位文本' % u)
    k = kind(u)
    detail_links = set(h for h in p.hrefs if re.fullmatch(r'/(video|comic|drama)/[^/]+/', h))
    if u == '/':
        h2s = ''.join(p.h2)
        want = '漫画阅读说明' if a.type == 'comic' else '观看说明'  # 观看说明 / 追番与观看说明 / 短剧观看说明
        if want not in h2s: errs.append('首页缺少%s（按品类：观看说明 / 追番与观看说明 / 短剧观看说明 / 漫画阅读说明）' % want)
        if '阅读与观看说明' in h2s: errs.append('首页仍是通用的「阅读与观看说明」，应按品类改写')
        for cu in K.get('channel', []):
            if cu not in p.hrefs: errs.append('首页没有链接到 %s' % cu)
    if k == 'channel' and len(detail_links) < a.min_per_channel: errs.append('%s 频道内容 %d < %d' % (u, len(detail_links), a.min_per_channel))
    if k == 'tag' and len(detail_links) < 4: errs.append('%s 标签页内容 %d < 4' % (u, len(detail_links)))
    if k == 'detail':
        body_zh = sum(len(re.findall(r'[一-鿿]', x)) for x in re.findall(r'<p class="[^"]+">([^<]+)</p>', t))
        if body_zh < a.min_body: errs.append('%s 正文汉字 %d < %d' % (u, body_zh, a.min_body))
        if len(detail_links - {u}) < 4: errs.append('%s 相关推荐 %d < 4' % (u, len(detail_links - {u})))
        if 'aria-label="上下篇"' not in t: errs.append('%s 缺少上下篇' % u)
        if a.type in ('drama', 'comic'):
            sub = [x for x in K.get('sub', []) if x.startswith(u)]
            if len(sub) < 4: errs.append('%s 分集/章节页 %d < 4' % (u, len(sub)))
for f in fields:
    if ('/tag/%s/' % f) not in pages: errs.append('原行字段「%s」没有标签页' % f)
sm = unquote(open(os.path.join(site, 'sitemap.xml'), encoding='utf-8').read()) if os.path.exists(os.path.join(site, 'sitemap.xml')) else ''
for u in pages:
    if u != '/' and ('%s</loc>' % u) not in sm and 'name="robots" content="noindex' not in open(pages[u], encoding='utf-8').read():
        errs.append('sitemap.xml 缺少 ' + u)
rb = open(os.path.join(site, 'robots.txt'), encoding='utf-8').read() if os.path.exists(os.path.join(site, 'robots.txt')) else ''
if 'Sitemap:' not in rb: errs.append('robots.txt 缺少 Sitemap')
print('\n'.join(info))
print('错误数: %d' % len(errs))
for e in errs[:60]: print(' -', e)
sys.exit(1 if errs else 0)
