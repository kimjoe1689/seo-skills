# -*- coding: utf-8 -*-
"""整站渲染（新链路，替代 build_site.py + apply_skin.py）：6 套独立骨架 × 10 配色 × 3 圆角。

用法:
  python render_site.py --content <站>/content.json --type video|drama|comic --out <站>/build \
      --site-key <key> --registry 建站批量/sitekit_registry.json \
      [--manifest 建站批量/media_manifest.json] [--ledger <站>/publish_ledger.json] [--release N] \
      [--root xx.cn] [--assets DIR] [--skin theater-inkgreen-r1] [--tongji 32位ID]
  python render_site.py list                     # 打印骨架、配色与组合数

- 内容先过校验与穿帮词黑名单，任何一条命中都不出站。
- 发布日期来自 publish_ledger.json：作品第一次发布那天记为发布日期，内容变化记为更新日期；--release N
  每次最多放出 N 部新作品（首发仍保证每频道 ≥4 部、全站 ≥16 部），日期因此按真实上新节奏自然错开。
- 先写到 <out>.tmp，自检通过后整体换成 <out>，不会留下半成品。
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import load_config, norm_path  # noqa: E402
from sitekit import copy as C  # noqa: E402
from sitekit.model import SiteModel  # noqa: E402
from sitekit.skeletons import SKELETONS  # noqa: E402
import skins  # noqa: E402  (palettes)

PALETTES = {k: dict(zip(skins.PKEYS[1:], v[1:])) for k, v in skins.PALETTES.items()}
PAL_NAMES = {k: v[0] for k, v in skins.PALETTES.items()}
SEARCH_BOX = ('<style>#sq{display:flex;gap:8px;max-width:560px;margin:16px 0}#sq input{flex:1;min-width:0;padding:10px 12px;font-size:16px;'
              'border:1px solid currentColor;border-radius:8px;background:transparent;color:inherit}#sq button{padding:10px 16px;font-size:16px;'
              'border:1px solid currentColor;border-radius:8px;background:transparent;color:inherit;cursor:pointer}#sq-out{list-style:none;padding:0;'
              'margin:0 0 20px;display:grid;gap:10px}#sq-out a{display:flex;gap:12px;align-items:center;color:inherit;text-decoration:none}'
              '#sq-out img{width:60px;height:80px;object-fit:cover;border-radius:6px;flex:none}#sq-out span{display:flex;flex-direction:column;gap:4px;min-width:0}'
              '#sq-out small{opacity:.75}</style>'
              '<form id="sq" role="search" action="/search/"><input id="sq-in" name="q" type="search" placeholder="输入作品名、题材或频道" '
              'aria-label="搜索本站作品" autocomplete="off"><button type="submit">搜索</button></form><p id="sq-msg" aria-live="polite"></p><ul id="sq-out"></ul>')
SEARCH_JS = ('var b=d.getElementById("sq");if(b){var inp=d.getElementById("sq-in"),out=d.getElementById("sq-out"),msg=d.getElementById("sq-msg"),data=null;'
             'var esc=function(x){return String(x).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;"}[c];});};'
             'var run=function(){var q=(inp.value||"").replace(/^\\s+|\\s+$/g,"").toLowerCase();if(!q||!data){out.innerHTML="";msg.textContent="";return;}'
             'var ws=q.split(/\\s+/),r=[];for(var i=0;i<data.length;i++){var x=data[i],h=(x.t+" "+x.c+" "+x.g+" "+x.s).toLowerCase(),ok=true;'
             'for(var j=0;j<ws.length;j++){if(h.indexOf(ws[j])<0){ok=false;break;}}if(ok){r.push(x);}}'
             'msg.textContent=r.length?"找到 "+r.length+" 部相关作品":"没有找到与“"+inp.value+"”相关的作品，可以先看看下面的热门推荐。";'
             'var hs="";for(var k=0;k<r.length&&k<30;k++){var y=r[k];hs+=\'<li><a href="\'+esc(y.u)+\'"><img src="\'+esc(y.i)+\'" alt="" loading="lazy">\'+'
             '\'<span><b>\'+esc(y.t)+\'</b><small>\'+esc(y.c+(y.g?" · "+y.g:""))+\'</small></span></a></li>\';}out.innerHTML=hs;};'
             'var m=/[?&]q=([^&]*)/.exec(location.search);if(m){try{inp.value=decodeURIComponent(m[1].replace(/\\+/g," "));}catch(e){}}'
             'var xr=new XMLHttpRequest();xr.open("GET","/search-index.json");xr.onload=function(){try{data=JSON.parse(xr.responseText);}catch(e){data=[];}run();};xr.send();'
             'inp.addEventListener("input",run);b.addEventListener("submit",function(e){e.preventDefault();'
             'if(history.replaceState){history.replaceState(null,"","/search/?q="+encodeURIComponent(inp.value));}run();});}')
APP_JS = ('(function(){var d=document;var v=d.querySelectorAll("video");for(var i=0;i<v.length;i++){'
          'v[i].addEventListener("play",function(e){for(var j=0;j<v.length;j++){if(v[j]!==e.target){v[j].pause();}}});}'
          'var a=d.querySelectorAll("a[href]");for(var k=0;k<a.length;k++){if(a[k].getAttribute("href")===location.pathname){a[k].setAttribute("aria-current","page");}}'
          + SEARCH_JS + '})();\n')




def _replace(src, dst, tries=8):
    """os.replace with retries: on Windows a scanner/indexer briefly holding the folder gives WinError 5."""
    import time
    for k in range(tries):
        try:
            return os.replace(src, dst)
        except PermissionError:
            if k == tries - 1:
                raise
            time.sleep(0.5 * (k + 1))

def _rmtree(path):
    """rmtree that also removes read-only files/folders (Windows refuses RemoveDirectory on read-only dirs)."""
    def _rw(fn, p, _exc):
        os.chmod(p, 0o777)
        fn(p)
    shutil.rmtree(path, onexc=_rw)

def all_skins():
    return ['%s-%s-r%d' % (s, p, r) for s in SKELETONS for p in PALETTES for r in (0, 1, 2)]


def parse_skin(sid):
    s, p, r = sid.rsplit('-', 2)
    if s not in SKELETONS or p not in PALETTES or r not in ('r0', 'r1', 'r2'):
        raise SystemExit('皮肤编号无效: %s' % sid)
    return s, p, int(r[1])


def choose_skin(reg, key, domain, forced=None):
    sites = reg.setdefault('sites', {})
    if key in sites and not forced:
        return sites[key]['skin'], False
    used = {v['skin'] for k, v in sites.items() if k != key}
    if forced:
        parse_skin(forced)
        if forced in used:
            raise SystemExit('皮肤 %s 已被其他站使用' % forced)
        sites[key] = {'skin': forced, 'domain': domain}
        return forced, True
    order = [v['skin'] for k, v in sites.items() if k != key]
    last = parse_skin(order[-1]) if order else (None, None, None)
    cnt_s, cnt_p = {}, {}
    for sid in order:
        s, p, _ = parse_skin(sid)
        cnt_s[s] = cnt_s.get(s, 0) + 1
        cnt_p[p] = cnt_p.get(p, 0) + 1
    h = lambda sid: hashlib.sha1(('%s|%s' % (domain, sid)).encode()).hexdigest()
    cands = [sid for sid in all_skins() if sid not in used]
    strict = [sid for sid in cands if parse_skin(sid)[0] != last[0] and parse_skin(sid)[1] != last[1]]
    pool = strict or cands
    if not pool:
        raise SystemExit('皮肤组合已用完（%d 种）' % len(all_skins()))
    pick = min(pool, key=lambda sid: (cnt_s.get(parse_skin(sid)[0], 0), cnt_p.get(parse_skin(sid)[1], 0), h(sid)))
    sites[key] = {'skin': pick, 'domain': domain}
    return pick, True


def tongji_id(ct, opt):
    if opt.tongji:
        return opt.tongji
    if os.environ.get('BAIDU_TONGJI_ID'):
        return os.environ['BAIDU_TONGJI_ID'].strip()
    try:
        v = (load_config().get('baidu_tongji_id') or '').strip()
        if v:
            return v
    except SystemExit:
        pass
    return ct.get('hm_extra') or ''


def cut(s, n=110):
    s = ' '.join((s or '').split())
    return s if len(s) <= n else s[:n - 1] + '…'


def home_title(s):
    t = s.ct.get('home_title')
    if t:  # an operator-fixed home title must still start with the full line
        if not t.startswith(s.line):
            raise SystemExit('home_title 必须以完整原行开头')
        return t
    return '%s｜%s' % (s.line, s.ct.get('theme') or s.name)


def related_for(items, i):
    """8 recommendations for items[i]: same channel first, then same genre, then the rest; each group rotated by the
    work's position so that different pages recommend different works (not the same first few of every channel)."""
    it, n = items[i], len(items)
    ring = [items[(i + k) % n] for k in range(1, n)]
    same = [x for x in ring if x['cslug'] == it['cslug']]
    genre = [x for x in ring if x['cslug'] != it['cslug'] and set(x.get('genres') or []) & set(it.get('genres') or [])]
    rest = [x for x in ring if x not in same and x not in genre]
    out = []
    for x in same[:3] + genre + same[3:] + rest:
        if x not in out:
            out.append(x)
    return out[:8]


def pages(s):
    L, P = s.line, []
    hero = s.hero()
    # home H1 = the complete keyword line (e.g. 「土豪漫画 | …书架库-土豪漫画在线阅读」), same text as the operator's home title
    P.append(dict(kind='home', url='/', title=home_title(s), h1=s.ct.get('home_title') or L, desc=s.ct['desc'],
                  image=hero['poster'] if hero else s.by_date[0]['img'],
                  video=dict(src=hero['video'], poster=hero['poster'], w=hero['w'], h=hero['h'], label=hero['label']) if hero else None,
                  ld=[{'@context': 'https://schema.org', '@type': 'WebSite', 'name': s.name, 'alternateName': L, 'url': s.abs('/'),
                       'inLanguage': 'zh-CN', 'description': s.ct['desc']}]
                  + ([s.ld_video(hero['label'], cut(s.ct['desc'], 160), hero['poster'], hero['video'], hero['dur'], s.by_date[0]['published'])]
                     if hero and hero.get('dur') else []),
                  date=s.by_date[0]['modified']))
    for ch in s.chans:
        u = s.u_ch(ch['slug'])
        P.append(dict(kind='channel', url=u, title='%s｜%s' % (L, ch['name']), h1='%s｜%s' % (L, ch['name']),
                      desc='%s｜%s：%s' % (L, ch['name'], cut(ch['desc'] or ch['items'][0]['summary'], 90)),
                      lead=ch['desc'] or '共 %d 部作品' % len(ch['items']), items=ch['items'], image=ch['items'][0]['img'],
                      keywords=[ch['name']] + s.keywords[:6], ld=[s.ld_crumbs([(s.name, '/'), (ch['name'], u)])],
                      date=max(x['modified'] for x in ch['items'])))
    for t, its in s.tags.items():
        u = s.u_tag(t)
        P.append(dict(kind='tag', url=u, title='%s｜%s专题' % (L, t), h1='%s｜%s专题' % (L, t),
                      desc='%s｜%s专题：收录%s的 %d 部%s作品，按发布时间排列。' % (L, t, s.name, len(its), t),
                      lead='「%s」共 %d 部作品' % (t, len(its)), items=sorted(its, key=lambda x: x['published'], reverse=True),
                      image=its[0]['img'], keywords=[t] + s.keywords[:6], ld=[s.ld_crumbs([(s.name, '/'), (t, u)])],
                      date=max(x['modified'] for x in its)))
    seq = s.items
    for i, it in enumerate(seq):
        others = related_for(s.items, i)
        prev = (seq[i - 1]['href'], seq[i - 1]['title']) if i else ('/', '首页')
        nxt = (seq[i + 1]['href'], seq[i + 1]['title']) if i + 1 < len(seq) else ('/sitemap.html', '内容索引')
        v = None
        if it.get('media'):
            v = dict(src=it['media'], poster=it['img'], w=it.get('vw'), h=it.get('vh'), label=it['title'])
        elif s.type == 'drama' and it['subs']:
            v = dict(src=it['subs'][0]['media'], poster=it['img'], w=it['subs'][0].get('vw'), h=it['subs'][0].get('vh'), label=it['title'])
        ld = [s.ld_crumbs([(s.name, '/'), (it['channel'], s.u_ch(it['cslug'])), (it['title'], it['href'])])]
        if v:
            ld.append(s.ld_video(it['title'], cut(it['summary'], 160), it['img'], v['src'], it.get('dur'), it['published']))
        P.append(dict(kind='detail', url=it['href'], title='%s｜%s' % (L, it['title']), h1='%s｜%s' % (L, it['title']),
                      desc='%s｜%s' % (L, cut(it['summary'])), item=it, related=others[:8], prev=prev, next=nxt, video=v,
                      image=it['img'], keywords=[it['title']] + it['genres'] + [it['channel'], s.fields[0]], ld=ld, date=it['modified']))
        for j, sb in enumerate(it['subs']):
            pv = (it['subs'][j - 1]['url'], it['subs'][j - 1]['label']) if j else (it['href'], '返回作品')
            nx = (it['subs'][j + 1]['url'], it['subs'][j + 1]['label']) if j + 1 < len(it['subs']) else (it['href'], '返回作品')
            ld = [s.ld_crumbs([(s.name, '/'), (it['title'], it['href']), (sb['label'], sb['url'])])]
            if sb.get('media'):
                ld.append(s.ld_video('%s %s' % (it['title'], sb['label']), cut(sb['text'], 160), it['img'], sb['media'], sb.get('dur'), it['published']))
            P.append(dict(kind='sub', url=sb['url'], title='%s｜%s｜%s' % (L, it['title'], sb['label']),
                          h1='%s｜%s｜%s' % (L, it['title'], sb['label']), desc='%s｜%s %s：%s' % (L, it['title'], sb['label'], cut(sb['text'], 80)),
                          item=it, sub=sb, prev=pv, next=nx, image=it['img'], keywords=[it['title'], sb['label']] + it['genres'],
                          video=dict(src=sb['media'], poster=it['img']) if sb.get('media') else None, ld=ld, date=it['modified']))
    P.append(dict(kind='faq', url='/faq/', title='%s｜常见问题' % L, h1='%s｜常见问题' % L,
                  desc='%s｜%s常见问题：%s' % (L, s.name, cut('；'.join(q for q, _ in s.faq), 90)), faq=s.faq, image=s.by_date[0]['img'],
                  ld=[{'@context': 'https://schema.org', '@type': 'FAQPage',
                       'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in s.faq]},
                      s.ld_crumbs([(s.name, '/'), ('常见问题', '/faq/')])], date=s.by_date[0]['modified']))
    latest = s.by_date[:24]  # newest works by their real publish date (ledger); no invented rankings
    P.append(dict(kind='tag', url='/latest/', title='%s｜最近更新' % L, h1='%s｜最近更新' % L,
                  desc='%s｜%s最近更新：按真实上线日期排列的最新 %d 部作品。' % (L, s.name, len(latest)),
                  lead='最近上线的 %d 部作品，按发布日期从新到旧排列' % len(latest), items=latest, image=latest[0]['img'],
                  keywords=['最近更新'] + s.keywords[:6],
                  ld=[s.ld_crumbs([(s.name, '/'), ('最近更新', '/latest/')]),
                      {'@context': 'https://schema.org', '@type': 'ItemList', 'name': '%s最近更新' % s.name,
                       'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': s.abs(it['href']), 'name': it['title']}
                                           for i, it in enumerate(latest)]}],
                  date=max(x['modified'] for x in latest)))
    hot = s.by_date[:8]
    P.append(dict(kind='tag', url='/search/', title='%s｜站内搜索' % L, h1='%s｜站内搜索' % L, noindex=True,
                  desc='%s｜在%s站内按作品名、题材和频道搜索全部 %d 部作品。' % (L, s.name, len(s.items)),
                  lead='没有找到想看的？先看看本站热门作品', items=hot, image=hot[0]['img'], keywords=[s.name + '搜索'] + s.keywords[:5],
                  ld=[s.ld_crumbs([(s.name, '/'), ('站内搜索', '/search/')])], date=s.by_date[0]['modified']))
    P.append(dict(kind='index', url='/sitemap.html', title='%s｜内容索引' % L, h1='%s｜内容索引' % L,
                  desc='%s｜%s内容索引：%d 个频道、%d 个专题、%d 部作品。' % (L, s.name, len(s.chans), len(s.tags), len(s.items)),
                  lead='共 %d 部作品，按频道与专题整理。' % len(s.items), image=s.by_date[0]['img'],
                  ld=[s.ld_crumbs([(s.name, '/'), ('内容索引', '/sitemap.html')])], date=s.by_date[0]['modified']))
    return P


def logo_svg(name, pal):
    ch = name.strip()[:1] or 'S'
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="%s"/>'
            '<text x="32" y="43" font-size="34" text-anchor="middle" fill="%s" font-family="sans-serif">%s</text></svg>\n'
            % (pal['ac'], pal['bf'], ch))


def fpath(url):
    return 'index.html' if url == '/' else (url.lstrip('/') + 'index.html' if url.endswith('/') else url.lstrip('/'))


def render(opt):
    from urllib.parse import unquote
    content_p = norm_path(opt.content)
    ct = json.loads(content_p.read_text(encoding='utf-8-sig'))
    if opt.host:
        ct['domain'] = opt.host.lower()
    assets = norm_path(opt.assets) if opt.assets else content_p.parent
    hero = None
    if opt.manifest:
        man = json.loads(norm_path(opt.manifest).read_text(encoding='utf-8-sig'))
        hero = (man.get('sites') or {}).get(opt.site_key)
        if not hero:
            raise SystemExit('media_manifest 里没有站点 %s：先跑 media_manifest.py allocate' % opt.site_key)
    tj = tongji_id(ct, opt)
    s = SiteModel(ct, opt.type, assets, ledger=norm_path(opt.ledger) if opt.ledger else content_p.parent / 'publish_ledger.json',
                  release=opt.release, today=opt.today, root=opt.root, tongji=tj, hero=hero)
    if not tj or len(tj) != 32:
        s.errors.append('缺少 32 位百度统计 ID（--tongji / BAIDU_TONGJI_ID / config.json baidu_tongji_id / content.hm_extra）')
    if not s.errors:
        s.prepare()
    if s.errors:
        print('内容未通过，未出站（%d 个问题）:' % len(s.errors))
        for e in s.errors[:60]:
            print(' -', e)
        return 1
    reg_p = norm_path(opt.registry) if opt.registry else None
    reg = json.loads(reg_p.read_text(encoding='utf-8')) if reg_p and reg_p.exists() else {'sites': {}}
    sid, changed = choose_skin(reg, opt.site_key or s.host, s.host, opt.skin)
    skel, pal, rad = parse_skin(sid)
    K = SKELETONS[skel](s, PALETTES[pal], rad, tj)
    P = pages(s)
    out = norm_path(opt.out)
    tmp = out.with_name(out.name + '.tmp')
    if tmp.exists():
        _rmtree(tmp)
    tmp.mkdir(parents=True)
    docs = {}
    for p in P:
        docs[p['url']] = K.render(p)
    css = K.css()
    import re as _re
    have = set(_re.findall(r'\.([a-z]_[a-z0-9]{6})\b', css))
    missing = sorted(K.used_classes() - have)
    if missing:
        _rmtree(tmp)
        raise SystemExit('骨架 %s 有 %d 个类没有样式（%s），未出站' % (skel, len(missing), missing[:5]))
    # last line of defence: scan the rendered pages (text, attributes, JSON-LD) for leaked prompt/instruction text
    from sitekit import copy as C
    leaks = []
    for u, h in docs.items():
        txt = _re.sub(r'<style\b.*?</style>|<script(?![^>]*ld\+json)\b.*?</script>', ' ', h, flags=_re.S)
        txt = _re.sub(r'<[^>]+?(?:alt|content|title|aria-label)="([^"]*)"[^>]*>', r' \1 ', txt)
        leaks += ['%s「%s」…%s…' % (u, w, ctx) for w, ctx in C.scan(_re.sub(r'<[^>]+>', ' ', txt))]
    if leaks:
        _rmtree(tmp)
        raise SystemExit('成品页面命中穿帮词/不实宣称 %d 处，未出站：\n  %s' % (len(leaks), '\n  '.join(leaks[:10])))
    cn = 'style.%s.css' % hashlib.md5(css.encode()).hexdigest()[:8]
    jn = 'app.%s.js' % hashlib.md5(APP_JS.encode()).hexdigest()[:8]
    if '/search/' in docs:
        docs['/search/'] = docs['/search/'].replace('</h1>', '</h1>' + SEARCH_BOX, 1)
    for u, h in docs.items():
        f = tmp / unquote(fpath(u))
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(h.replace('href="/style.css"', 'href="/%s"' % cn).replace('src="/app.js"', 'src="/%s"' % jn), encoding='utf-8', newline='\n')
    (tmp / cn).write_text(css, encoding='utf-8', newline='\n')
    (tmp / jn).write_text(APP_JS, encoding='utf-8', newline='\n')
    s.copy_media(tmp)
    (tmp / 'img' / 'logo.svg').write_text(logo_svg(s.name, PALETTES[pal]), encoding='utf-8', newline='\n')
    urls = ''.join('<url><loc>%s</loc><lastmod>%s</lastmod></url>' % (s.abs(p['url']), p.get('date') or s.today) for p in P if not p.get('noindex'))
    idx = [dict(t=it['title'], u=it['href'], i=it['img'], c=it['channel'], g=' '.join(it.get('genres') or []),
                s=(it.get('summary') or '')[:60]) for it in s.by_date]
    (tmp / 'search-index.json').write_text(json.dumps(idx, ensure_ascii=False, separators=(',', ':')), encoding='utf-8', newline='\n')
    (tmp / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>\n' % urls,
                                     encoding='utf-8', newline='\n')
    bots = ['GPTBot', 'ClaudeBot', 'CCBot', 'PerplexityBot', 'Google-Extended', 'Applebot-Extended']
    (tmp / 'robots.txt').write_text('User-agent: *\nAllow: /\n\n' + ''.join('User-agent: %s\nDisallow: /\n\n' % b for b in bots)
                                    + 'Sitemap: %s\n' % s.abs('/sitemap.xml'), encoding='utf-8', newline='\n')
    # swap into place
    if out.exists():
        old = out.with_name(out.name + '.old')
        if old.exists():
            _rmtree(old)
        _replace(out, old)
        _replace(tmp, out)
        _rmtree(old)
    else:
        _replace(tmp, out)
    s.save_ledger()
    if reg_p and changed:
        reg_p.parent.mkdir(parents=True, exist_ok=True)
        reg_p.write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    print('完成 %s | 皮肤 %s（%s · %s · 圆角%d）| 页面 %d | 作品 %d（待发布 %d）| 题材 %s | 时长中位 %ds'
          % (out, sid, K.LABEL, PAL_NAMES[pal], rad, len(P), len(s.items), s.held, '、'.join(s.genres), s.dur))
    return 0


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'list':
        print('骨架 %d: %s' % (len(SKELETONS), '、'.join('%s(%s)' % (k, v.LABEL) for k, v in SKELETONS.items())))
        print('配色 %d: %s' % (len(PALETTES), '、'.join('%s(%s)' % (k, PAL_NAMES[k]) for k in PALETTES)))
        print('圆角 3 | 组合 %d 种' % len(all_skins()))
        return 0
    ap = argparse.ArgumentParser()
    ap.add_argument('--content', required=True)
    ap.add_argument('--type', required=True, choices=['video', 'drama', 'comic'])
    ap.add_argument('--out', required=True)
    ap.add_argument('--assets')
    ap.add_argument('--site-key')
    ap.add_argument('--registry')
    ap.add_argument('--skin')
    ap.add_argument('--manifest')
    ap.add_argument('--ledger')
    ap.add_argument('--release', type=int)
    ap.add_argument('--root')
    ap.add_argument('--host', help='覆盖 content.json 的 domain（规范主机，如 www.example.com）')
    ap.add_argument('--today')
    ap.add_argument('--tongji')
    opt = ap.parse_args()
    if opt.manifest and not opt.site_key:
        ap.error('--manifest 需要 --site-key')
    return render(opt)


if __name__ == '__main__':
    sys.exit(main())
