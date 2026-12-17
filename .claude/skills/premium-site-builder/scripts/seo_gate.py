# -*- coding: utf-8 -*-
"""发布前 SEO / 文案门禁（静态，读 build 目录；在 check_site.py 之后跑，任一错误即阻断发布）。

用法: python seo_gate.py --site <build> --host www.xx.cn [--root xx.cn] [--today 2026-12-15] [--json out.json]

检查:
  1. 穿帮词黑名单：页面可见文字、title/meta、alt、JSON-LD 全部扫描（生图提示词、自检话术、写作指令、正版/官方等不实宣称）
  2. 邮箱：只允许 contact@<主域名>，出现 contact@www. 或其他域名即报错
  3. /faq/：存在、有 FAQPage JSON-LD、每条问答都能在页面可见文字里找到、5–7 条
  4. VideoObject：有 <video> 的作品/分集页必须有 VideoObject，duration 为 ISO 8601 且与 mp4 真实时长相差 ≤1 秒，contentUrl 文件存在
  5. 标签：题材专题 ≥3 个（不含原行字段），不能只剩「人像」之类泛词
  6. 关键词：首页 meta keywords ≥5 个、每个 ≤24 字、不能是泛词
  7. 规范域：canonical / og:url / sitemap.xml / robots.txt Sitemap 全部是 https://<host>/
  8. 日期：页面、JSON-LD、sitemap 里没有未来日期
  9. 播放器位置：<video> 不得放在 <aside> 里；所有 <video> 带 poster/controls/playsinline/preload=metadata
 10. 同站媒体不重复：站内所有图片/视频文件按内容（sha256）去重，同一张图不得以不同文件名重复出现；
     同一个视频文件不得被两个及以上作品页/分集页共用（首页预告片除外）
 11. 品类文案：任何页面不得出现通用的「阅读与观看说明」；漫画站（有 /comic/ 页）不得出现「下载视频」、<video>、
     「播放提示 / 画质与播放说明 / 观看说明 / 观看指南」等观影文案
 13. 首页 H1：给了 --home-title 时，首页唯一的 H1 必须与它逐字相同（完整原行，含「-xx在线观看/在线阅读」）
 12. 站内搜索：/search/index.html（noindex，不进 sitemap）与 /search-index.json 存在，索引覆盖全部作品页
 14. 防转码：每个 HTML 的 <head> 都有 <meta http-equiv="Cache-Control" content="no-transform"> 与 no-siteapp
 15. 关于本站与图标：/about/ 存在且写明 contact@<主域名>，页脚链接到 /about/；/favicon.ico 存在、非空、是 ICO，<head> 引用它
 16. 首页问答：首页渲染完整 FAQ，带 FAQPage，且与 /faq/ 的问答逐条相同、在首页可见
 17. 品类用词：影视/视频/短剧/动漫站（非漫画站）任何页面不得出现「延伸阅读」
 18. 标题病句：每页 <title>、<h1>、meta keywords 不得出现「免费观看在线观看」「在线视频在线观看」「下载在线观看」这类叠词
 19. 首页播放器：非漫画站首页必须有 <video>（poster/controls/playsinline/preload=metadata）、mp4 文件存在且非空，并有 VideoObject
 20. 黄金 100 字：作品页 H1 之后正文前 100 字内必须出现作品名（先说清“是什么”，再讲故事）
 21. H2 承接搜索意图：作品页正文至少 3 个 H2，其中至少 2 个带作品名（剧情 / 怎么看），不是只有“内容简介”这类泛标题
 22. Meta 描述：作品/频道/专题页 80–150 字；任何页面不得与 <title> 相同；全站 description 不得重复
 23. 标题党：title / H1 / H2 不得出现「震惊」「疯传」「太绝了」「炸裂」「塌房」「惊呆」「速看」等没人搜的情绪词
 24. 堆词：meta keywords ≤12 个且不重复；作品页 <main> 里作品名出现 ≤8 次，单段不超过 2 次
 25. 锚文本：站内链接不得用「点这里 / 点击这里 / 点此」这类无意义锚文本（锚文本应是目标页的核心词）
"""
import argparse
import datetime as _dt
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sitekit import copy as C  # noqa: E402
from sitekit.model import root_domain  # noqa: E402

ISO = re.compile(r'^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?$')
DATE = re.compile(r'\b(20\d\d-\d\d-\d\d)\b')


class Page(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.text, self.alts, self.metas, self.ld, self.videos = [], [], {}, [], []
        self.stack, self.skip, self.canon, self.in_ld, self.buf = [], 0, '', False, ''

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in ('img', 'meta', 'link', 'source', 'input', 'br', 'hr'):
            self.stack.append(tag)
        if tag == 'script':
            self.skip += 1
            self.in_ld = a.get('type') == 'application/ld+json'
            self.buf = ''
        if tag == 'style':
            self.skip += 1
        if tag == 'img':
            self.alts.append(a.get('alt') or '')
        if tag == 'meta' and (a.get('name') or a.get('property')):
            self.metas[a.get('name') or a.get('property')] = a.get('content') or ''
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canon = a.get('href') or ''
        if tag == 'video':
            self.videos.append((a, 'aside' in self.stack))

    def handle_endtag(self, tag):
        if tag in ('script', 'style'):
            self.skip = max(0, self.skip - 1)
            if tag == 'script' and self.in_ld:
                self.ld.append(self.buf)
                self.in_ld = False
        while self.stack:
            t = self.stack.pop()
            if t == tag:
                break

    def handle_data(self, d):
        if self.skip:
            if self.in_ld:
                self.buf += d
            return
        self.text.append(d)

    @property
    def visible(self):
        return ' '.join(' '.join(self.text).split())


def ld_objs(p, errs, url):
    out = []
    for raw in p.ld:
        try:
            o = json.loads(raw)
        except ValueError as e:
            errs.append('%s JSON-LD 不是合法 JSON: %s' % (url, e))
            continue
        out.extend(o if isinstance(o, list) else [o])
    return out


def iso_sec(d):
    m = ISO.match(d or '')
    if not m or not any(m.groups()):
        return None
    h, mi, s = m.groups()
    return int(h or 0) * 3600 + int(mi or 0) * 60 + float(s or 0)


CLICKBAIT = re.compile(r'震惊|疯传|太绝了|炸裂|塌房|惊呆|速看|必看|不看后悔')


def site_brand(home):
    """The site's own keyword line and name (home H1 / og:site_name / <title> parts): exempt from C.SUGGESTIVE."""
    if not home:
        return ()
    raw = home.read_text(encoding='utf-8')
    out = [m for m in re.findall(r'<h1\b[^>]*>(.*?)</h1>', raw, re.S)]
    out += re.findall(r'property="og:site_name" content="([^"]+)"', raw)
    t = re.findall(r'<title>(.*?)</title>', raw, re.S)
    out += [x for x in re.split(r'\s*[|\-_]\s*', t[0])] if t else []
    out = [re.sub(r'<[^>]+>', '', x).strip() for x in out]
    out += [p for x in out for p in re.split(r'\s*[|-]\s*', x)]
    return tuple(x for x in out if len(x) >= 2)


def check(site, host, root=None, today=None):
    site = Path(site)
    root = root or root_domain(host)
    today = today or _dt.date.today().isoformat()
    errs, info = [], {}
    pages = {}
    for f in site.rglob('*.html'):
        rel = f.relative_to(site).as_posix()
        url = '/' + (rel[:-len('index.html')] if rel.endswith('index.html') else rel)
        pages[unquote(url)] = f
    base = 'https://%s' % host
    import media_manifest
    vids, faq_ok, tag_pages = 0, False, []
    brand = site_brand(pages.get('/'))
    for url, f in sorted(pages.items()):
        raw = f.read_text(encoding='utf-8')
        p = Page()
        p.feed(raw)
        p.close()
        blob = ' '.join([p.visible, ' '.join(p.alts), ' '.join(p.metas.values())] + p.ld)
        for w, ctx in C.scan(blob, brand):
            errs.append('%s 穿帮/违规文案「%s」: …%s…' % (url, w, ctx))
        for m in re.findall(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+', raw):
            if m.lower() != 'contact@' + root:
                errs.append('%s 邮箱 %s 不规范（应为 contact@%s）' % (url, m, root))
        if p.canon != base + url and unquote(p.canon) != base + url:
            errs.append('%s canonical %s ≠ %s' % (url, p.canon, base + url))
        if p.metas.get('og:url') and unquote(p.metas['og:url']) != base + url:
            errs.append('%s og:url 与规范地址不一致' % url)
        objs = ld_objs(p, errs, url)
        for o in objs:
            for d in DATE.findall(json.dumps(o, ensure_ascii=False)):
                if d > today:
                    errs.append('%s JSON-LD 出现未来日期 %s' % (url, d))
        for d in re.findall(r'datetime="(20\d\d-\d\d-\d\d)', raw):
            if d > today:
                errs.append('%s 页面出现未来日期 %s' % (url, d))
        for a, in_aside in p.videos:
            if in_aside:
                errs.append('%s 播放器放在了侧栏 <aside> 里' % url)
            miss = [k for k in ('poster', 'controls', 'playsinline') if k not in a] + ([] if a.get('preload') == 'metadata' else ['preload=metadata'])
            if miss:
                errs.append('%s <video> 缺少 %s' % (url, ','.join(miss)))
        kind = 'home' if url == '/' else 'faq' if url == '/faq/' else 'tag' if url.startswith('/tag/') else \
            'detail' if re.fullmatch(r'/(video|drama|comic)/[^/]+/', url) else 'sub' if ('/episode/' in url or '/chapter/' in url) else 'other'
        if kind == 'tag':
            tag_pages.append(url[5:-1])
        if kind in ('detail', 'sub') and p.videos:
            vo = [o for o in objs if o.get('@type') == 'VideoObject']
            if not vo:
                errs.append('%s 有视频但没有 VideoObject' % url)
            for o in vo:
                vids += 1
                sec = iso_sec(o.get('duration'))
                if not sec:
                    errs.append('%s VideoObject.duration 缺失或不是 ISO 8601（%s）' % (url, o.get('duration')))
                cu = o.get('contentUrl', '')
                if not cu.startswith(base + '/'):
                    errs.append('%s VideoObject.contentUrl 不在规范域 %s' % (url, cu))
                    continue
                mf = site / unquote(cu[len(base) + 1:])
                if not mf.is_file():
                    errs.append('%s VideoObject.contentUrl 文件不存在 %s' % (url, cu))
                elif sec:
                    real = media_manifest.mp4_info(mf)['duration']
                    if real and abs(real - sec) > 1:
                        errs.append('%s VideoObject.duration %s 与视频真实时长 %.1fs 不符' % (url, o['duration'], real))
                for k in ('name', 'thumbnailUrl', 'uploadDate'):
                    if not o.get(k):
                        errs.append('%s VideoObject 缺少 %s' % (url, k))
        if kind == 'faq':
            fq = [o for o in objs if o.get('@type') == 'FAQPage']
            if not fq:
                errs.append('/faq/ 没有 FAQPage 结构化数据')
            else:
                qs = fq[0].get('mainEntity') or []
                if not 5 <= len(qs) <= 7:
                    errs.append('/faq/ 问答 %d 条（应 5–7 条）' % len(qs))
                vis = p.visible
                for q in qs:
                    if q.get('name') not in vis or (q.get('acceptedAnswer') or {}).get('text') not in vis:
                        errs.append('/faq/ 结构化问答与页面可见内容不一致: %s' % q.get('name'))
                faq_ok = True
                info['faq'] = len(qs)
        if kind == 'home':
            kws = [k.strip() for k in p.metas.get('keywords', '').split(',') if k.strip()]
            info['keywords'] = kws
            if len(kws) < 5:
                errs.append('首页 meta keywords 只有 %d 个' % len(kws))
            for k in kws:
                if k in C.GENERIC_TAGS or len(k) > 24:
                    errs.append('首页关键词「%s」是泛词或过长' % k)
            hf = [o for o in objs if o.get('@type') == 'FAQPage']
            info['home_faq'] = [(q.get('name'), (q.get('acceptedAnswer') or {}).get('text')) for q in (hf[0].get('mainEntity') or [])] if hf else []
            if not hf:
                errs.append('首页缺少 FAQPage 结构化数据（首页应展示完整问答）')
            for q, a in info['home_faq']:
                if q not in p.visible or a not in p.visible:
                    errs.append('首页 FAQPage 问答在页面上不可见: %s' % q)
            info['home_video'] = [dict(a) for a, _ in p.videos]
            info['home_videoobject'] = sum(1 for o in objs if o.get('@type') == 'VideoObject')
        if kind == 'faq':
            info['faq_list'] = [(q.get('name'), (q.get('acceptedAnswer') or {}).get('text'))
                                for o in objs if o.get('@type') == 'FAQPage' for q in (o.get('mainEntity') or [])]
    if '/faq/' not in pages:
        errs.append('缺少独立 /faq/ 页')
    fields = set()
    home = pages.get('/')
    if home:
        t = re.search(r'<title>(.*?)</title>', home.read_text(encoding='utf-8'), re.S)
        line = (t.group(1).split('｜')[0] if t else '')
        fields = {x.strip() for x in re.split(r'[|,，]', line) if x.strip()}
    genre_tags = [t for t in tag_pages if t not in fields and t not in C.GENERIC_TAGS]
    info['tags'] = tag_pages
    if len(genre_tags) < 3:
        errs.append('题材专题只有 %d 个（%s），至少 3 个' % (len(genre_tags), '、'.join(genre_tags) or '无'))
    for t in tag_pages:
        if t in C.GENERIC_TAGS:
            errs.append('出现泛词标签页 /tag/%s/' % t)
    sm = site / 'sitemap.xml'
    if sm.exists():
        x = sm.read_text(encoding='utf-8')
        for loc in re.findall(r'<loc>(.*?)</loc>', x):
            if not loc.startswith(base + '/'):
                errs.append('sitemap.xml 地址不在规范域: %s' % loc)
        for d in re.findall(r'<lastmod>(.*?)</lastmod>', x):
            if d[:10] > today:
                errs.append('sitemap.xml 出现未来日期 %s' % d)
    rb = site / 'robots.txt'
    if rb.exists() and ('Sitemap: %s/sitemap.xml' % base) not in rb.read_text(encoding='utf-8'):
        errs.append('robots.txt 的 Sitemap 不是 %s/sitemap.xml' % base)
    # 10. no repeated picture / clip inside one site
    import hashlib
    byhash = {}
    for f in sorted(site.rglob('*')):
        if f.is_file() and f.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp', '.gif', '.avif', '.mp4'):
            byhash.setdefault(hashlib.sha256(f.read_bytes()).hexdigest(), []).append(f.relative_to(site).as_posix())
    dups = [v for v in byhash.values() if len(v) > 1]
    for v in dups[:10]:
        errs.append('同站重复媒体（内容相同）: %s' % '、'.join(v[:6]) + (' 等 %d 个' % len(v) if len(v) > 6 else ''))
    if len(dups) > 10:
        errs.append('……另有 %d 组重复媒体' % (len(dups) - 10))
    clip_use = {}
    for url, f in pages.items():
        if url == '/':
            continue
        for src in set(re.findall(r'<video\b[^>]*?\bsrc="([^"]+)"', f.read_text(encoding='utf-8'))
                       + re.findall(r'<source\b[^>]*?\bsrc="([^"]+)"', f.read_text(encoding='utf-8'))):
            clip_use.setdefault(src.split('?')[0], []).append(url)
    for src, urls in sorted(clip_use.items()):
        if len(urls) > 1:
            errs.append('同一个视频 %s 被 %d 个页面共用（%s 等），每个作品/分集应有自己的视频' % (src, len(urls), '、'.join(sorted(urls)[:3])))
    # 11. category wording
    is_comic = any(u.startswith('/comic/') for u in pages)
    for url, f in sorted(pages.items()):
        raw = f.read_text(encoding='utf-8')
        if '阅读与观看说明' in raw:
            errs.append('%s 出现通用的「阅读与观看说明」，应按品类写（观看说明/追番与观看说明/短剧观看说明/漫画阅读说明）' % url)
        if is_comic:
            for w in ('下载视频', '<video', '播放提示', '画质与播放说明', '观看说明', '观看指南', '视频加载'):
                if w in raw:
                    errs.append('%s 漫画站出现观影文案「%s」' % (url, w))
    # 12. site search
    sp, si = site / 'search' / 'index.html', site / 'search-index.json'
    if not sp.exists() or not si.exists():
        errs.append('缺少站内搜索页 /search/ 或 /search-index.json')
    else:
        if 'noindex' not in sp.read_text(encoding='utf-8'):
            errs.append('/search/ 应为 noindex')
        try:
            idx = json.loads(si.read_text(encoding='utf-8'))
            have = {x.get('u') for x in idx}
            det = {u for u in pages if re.match(r'^/(video|drama|comic)/[^/]+/$', u)}
            if det - have:
                errs.append('search-index.json 缺 %d 个作品页（如 %s）' % (len(det - have), sorted(det - have)[0]))
        except ValueError as e:
            errs.append('search-index.json 不是合法 JSON: %s' % e)
        if sm.exists() and '/search/' in sm.read_text(encoding='utf-8'):
            errs.append('sitemap.xml 不应收录 /search/')
    # 14/15/17/18 per page
    import html as _h
    is_comic = any(u.startswith('/comic/') for u in pages)
    root = (root or "").lower()
    for url, f in sorted(pages.items()):
        raw = f.read_text(encoding='utf-8')
        head = raw.split('</head>', 1)[0]
        for v in ('no-transform', 'no-siteapp'):
            if not re.search(r'<meta http-equiv="Cache-Control" content="%s"' % v, head):
                errs.append('%s <head> 缺少 Cache-Control %s' % (url, v))
        if 'href="/favicon.ico"' not in head:
            errs.append('%s <head> 没有引用 /favicon.ico' % url)
        if 'href="/about/"' not in raw:
            errs.append('%s 页脚/导航没有「关于本站」链接' % url)
        if not is_comic and '延伸阅读' in raw:
            errs.append('%s 非漫画站出现「延伸阅读」（应为 相关推荐/相关影片）' % url)
        tdk = re.findall(r'<title>(.*?)</title>', raw, re.S) + re.findall(r'<h1[^>]*>(.*?)</h1>', raw, re.S) \
            + re.findall(r'<meta name="keywords" content="([^"]*)"', raw)
        bad = sorted({w for t in tdk for w in C.awkward(_h.unescape(re.sub(r'<[^>]+>', '', t)))})
        if bad:
            errs.append('%s 标题/H1/关键词出现叠词病句 %s' % (url, '、'.join(bad)))
    # 20–25 on-page rules (SEO 实战教材：核心词前置、黄金 100 字、H2 承接搜索意图、Meta 80–120 字、不堆词、锚文本)
    descs = {}
    for url, f in sorted(pages.items()):
        raw = f.read_text(encoding='utf-8')
        un = lambda x: _h.unescape(re.sub(r'<[^>]+>', '', x)).strip()  # noqa: E731
        title = un((re.findall(r'<title>(.*?)</title>', raw, re.S) or [''])[0])
        dm = re.search(r'<meta name="description" content="([^"]*)"', raw)
        desc = _h.unescape(dm.group(1)) if dm else ''
        noindex = 'noindex' in raw.split('</head>', 1)[0]
        if desc and not noindex:
            if desc == title:
                errs.append('%s description 与 title 相同' % url)
            if desc in descs:
                errs.append('%s description 与 %s 重复' % (url, descs[desc]))
            descs.setdefault(desc, url)
        is_detail = bool(re.fullmatch(r'/(video|drama|comic)/[^/]+/', url))
        if (is_detail or url.startswith(('/channel/', '/tag/'))) and not 80 <= len(desc) <= 150:
            errs.append('%s description %d 字（作品/频道/专题页应 80–150 字）' % (url, len(desc)))
        heads = [title] + [un(x) for x in re.findall(r'<h[12][^>]*>(.*?)</h[12]>', raw, re.S)]
        bait = sorted({m for h in heads for m in CLICKBAIT.findall(h)})
        if bait:
            errs.append('%s 标题/H1/H2 出现情绪词 %s（核心词前置，情绪词没人搜）' % (url, '、'.join(bait)))
        km = re.search(r'<meta name="keywords" content="([^"]*)"', raw)
        if km:
            kws = [k.strip() for k in _h.unescape(km.group(1)).split(',') if k.strip()]
            if len(kws) > 12 or len(set(kws)) != len(kws):
                errs.append('%s meta keywords %d 个或有重复（应 ≤12 个且不重复）' % (url, len(kws)))
        for a in re.findall(r'<a\b[^>]*>(.*?)</a>', raw, re.S):
            if re.fullmatch(r'\s*(点这里|点击这里|点此|点我|click here)\s*', un(a), re.I):
                errs.append('%s 锚文本「%s」无意义（应写目标页的核心词）' % (url, un(a)))
                break
        if not is_detail:
            continue
        crumbs = [o for o in re.findall(r'<script type="application/ld\+json">(.*?)</script>', raw, re.S) if 'BreadcrumbList' in o]
        try:
            work = json.loads(crumbs[0])['itemListElement'][-1]['name']
        except (IndexError, KeyError, ValueError):
            errs.append('%s 缺少面包屑 BreadcrumbList，无法确定作品名' % url)
            continue
        mm = re.search(r'<main\b.*?</main>', raw, re.S)
        main = mm.group(0) if mm else raw
        after = main.split('</h1>', 1)[1] if '</h1>' in main else main
        body = ' '.join(un(re.sub(r'<(script|style)\b.*?</\1>', ' ', after, flags=re.S)).split())
        if work not in body[:100]:
            errs.append('%s 正文前 100 字没有出现作品名「%s」（黄金 100 字要先点题）' % (url, work))
        h2 = [un(x) for x in re.findall(r'<h2[^>]*>(.*?)</h2>', main, re.S)]
        if len(h2) < 3 or sum(work in h for h in h2) < 2:
            errs.append('%s H2 %d 个、带作品名 %d 个（应 ≥3 个且 ≥2 个带作品名）' % (url, len(h2), sum(work in h for h in h2)))
        vis = un(re.sub(r'<(script|style)\b.*?</\1>', ' ', main, flags=re.S))
        if vis.count(work) > 8:
            errs.append('%s 正文里作品名出现 %d 次（>8 像堆词）' % (url, vis.count(work)))
        for para in re.findall(r'<p\b[^>]*>(.*?)</p>', main, re.S):
            if un(para).count(work) > 2:
                errs.append('%s 单段里作品名出现 %d 次（像堆词）' % (url, un(para).count(work)))
                break
    ab = pages.get('/about/')
    if not ab:
        errs.append('缺少关于本站页 /about/')
    elif root and ('contact@' + root) not in ab.read_text(encoding='utf-8'):
        errs.append('/about/ 没有写明 contact@%s' % root)
    fav = site / 'favicon.ico'
    if not fav.is_file() or fav.stat().st_size < 100 or fav.read_bytes()[:4] != b'\x00\x00\x01\x00':
        errs.append('/favicon.ico 缺失、为空或不是 ICO 文件')
    # 16. home FAQ == /faq/
    if info.get('faq_list') is not None and info.get('home_faq') is not None and info['home_faq'] != info['faq_list']:
        errs.append('首页问答（%d 条）与 /faq/（%d 条）不一致' % (len(info['home_faq']), len(info['faq_list'])))
    # 19. home player on video/drama sites
    if not is_comic and '/' in pages:
        hv = info.get('home_video') or []
        if not hv:
            errs.append('首页没有渲染 <video> 播放器')
        for a in hv:
            src = a.get('src') or ''
            if not src:
                m = re.search(r'<video\b.*?<source\b[^>]*?\bsrc="([^"]+)"', pages['/'].read_text(encoding='utf-8'), re.S)
                src = m.group(1) if m else ''
            mf = site / unquote(src.lstrip('/').split('?')[0]) if src.startswith('/') else None
            if not src.endswith('.mp4') or not mf or not mf.is_file() or mf.stat().st_size == 0:
                errs.append('首页播放器的视频文件不存在或不是 mp4: %s' % src)
        if hv and not info.get('home_videoobject'):
            errs.append('首页有播放器但没有 VideoObject')
    for k in ('home_faq', 'faq_list', 'home_video'):
        info.pop(k, None)
    info['media_files'] = sum(len(v) for v in byhash.values())
    info['media_unique'] = len(byhash)
    info.update(pages=len(pages), videos=vids, faq_page=faq_ok, genre_tags=genre_tags)
    return errs, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--site', required=True)
    ap.add_argument('--host', required=True)
    ap.add_argument('--root')
    ap.add_argument('--today')
    ap.add_argument('--json')
    ap.add_argument('--home-title', help='完整原行（如「土豪漫画 | …-土豪漫画在线阅读」），首页 H1 必须与之逐字相同')
    ap.add_argument('--allow-dup-media', action='store_true',
                    help='过渡用：同站重复媒体（第 10 项）只警告不拦截。仅限还没补齐独立素材、线上本来就是轮换图的旧站重发，须在汇报里列出')
    a = ap.parse_args()
    errs, info = check(a.site, a.host.lower(), a.root, a.today)
    if a.home_title:
        import html as _h
        hp = Path(a.site) / 'index.html'
        h1 = re.findall(r'<h1[^>]*>(.*?)</h1>', hp.read_text(encoding='utf-8'), re.S) if hp.exists() else []
        got = [_h.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in h1]
        if got != [a.home_title.strip()]:
            errs.append('首页 H1 应为完整原行「%s」，实际 %s' % (a.home_title.strip(), got))
    if a.allow_dup_media:
        warn = [e for e in errs if e.startswith(('同站重复媒体', '……另有', '同一个视频 '))]
        errs = [e for e in errs if e not in warn]
        if warn:
            print('警告（--allow-dup-media，未拦截）: 同站重复媒体 %d 项' % len(warn))
        info['dup_media_warnings'] = len(warn)
    print('页面 %d | VideoObject %d | FAQ %s 条 | 题材专题 %s | 首页关键词 %d 个'
          % (info['pages'], info['videos'], info.get('faq', 0), '、'.join(info['genre_tags']), len(info.get('keywords', []))))
    print('错误数: %d' % len(errs))
    for e in errs[:60]:
        print(' -', e)
    if a.json:
        Path(a.json).write_text(json.dumps({'errors': errs, 'info': info}, ensure_ascii=False, indent=1), encoding='utf-8')
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
