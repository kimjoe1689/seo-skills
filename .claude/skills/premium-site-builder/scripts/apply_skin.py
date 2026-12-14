# -*- coding: utf-8 -*-
"""Layer a skin (layout x palette x variant) onto an engine-built homepage.

Run after build_site.py and before check_site.py. Opt-in: the engine and gate are untouched.

用法:
  # 1) 批量预分配（推荐，开批时跑一次；幂等，已分配的站不变）
  python apply_skin.py assign --plan 建站批量/batch_NN/plan.json [--registry 建站批量/skin_registry.json]

  # 2) 逐站套用
  python apply_skin.py apply --build <site>/build --content <site>/content.json --type drama \
      --site-key www_xx_cn --manifest 建站批量/media_manifest.json [--registry ...] [--skin <skin_id>]

  # 3) 查看组合池与已分配情况
  python apply_skin.py list [--registry ...]

分配规则（skins.choose）: 组合不重复；与上一个站的骨架、配色、细节变体都不同；
骨架和配色按使用次数均衡。结果持久化在 skin_registry.json（站点 key -> skin_id / 序号 / 域名）。

apply 做的事:
  - 把引擎首页含 H1 的首屏 section 换成皮肤首屏（H1 原文保留），其余模块/页头页脚不动；
  - 首屏 MP4 + poster + 主推封面只取 media_manifest.json 分给本站的文件，复制到 build/assets/media/；
  - 皮肤 CSS 追加进 style.*.css，重算指纹文件名并改写所有页面引用；
  - 可重复执行：旧皮肤 section 与旧 CSS 片段会被整段替换。
"""
import argparse
import hashlib
import re
import shutil
import sys
from html import unescape

from _common import dump_json, load_json, norm_path, read_text, write_text
import skins

TAG_RE = re.compile(r'<!--.*?-->|<(/?)([a-zA-Z][a-zA-Z0-9]*)\b[^>]*?(/?)>', re.S)
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


# ------------------------------------------------------------------ registry
def registry_path(opt):
    if opt.registry:
        return norm_path(opt.registry)
    if getattr(opt, 'manifest', None):
        return norm_path(opt.manifest).parent / 'skin_registry.json'
    if getattr(opt, 'plan', None):
        return norm_path(opt.plan).parent.parent / 'skin_registry.json'
    sys.exit('请用 --registry 指定 skin_registry.json')


def load_registry(p):
    return load_json(p) if p.exists() else {'version': 1, 'sites': {}}


def history(reg):
    return [s['skin_id'] for s in sorted(reg['sites'].values(), key=lambda s: s['seq'])]


def ensure_site(reg, key, domain, forced=None):
    s = reg['sites'].get(key)
    if s and not forced:
        return s['skin_id'], False
    if forced:
        skins.parse_id(forced)
        other = [k for k, x in reg['sites'].items() if x['skin_id'] == forced and k != key]
        if other:
            sys.exit('skin_id %s 已被 %s 使用，不能重复' % (forced, other[0]))
        sid = forced
    else:
        sid = skins.choose(history(reg), domain)
    seq = s['seq'] if s else (max([x['seq'] for x in reg['sites'].values()] or [0]) + 1)
    reg['sites'][key] = {'skin_id': sid, 'seq': seq, 'domain': domain}
    return sid, True


# ------------------------------------------------------------------ html surgery
def element_end(html, start, tag):
    depth = 0
    for m in TAG_RE.finditer(html, start):
        if m.group(0).startswith('<!--') or m.group(2).lower() != tag:
            continue
        if m.group(1):
            depth -= 1
            if depth == 0:
                return m.end()
        elif not m.group(3):
            depth += 1
    raise ValueError('unbalanced <%s>' % tag)


def hero_span(html):
    m = re.search(r'<section\b[^>]*\bdata-skin="[^"]+"', html)
    if m:
        return m.start(), element_end(html, m.start(), 'section')
    mm = re.search(r'<main\b[^>]*>', html)
    h1 = re.search(r'<h1\b', html)
    if not mm or not h1 or h1.start() < mm.end():
        raise ValueError('首页没有 <main> 或 <main> 内没有 <h1>')
    stack = []
    for t in TAG_RE.finditer(html, mm.end(), h1.start()):
        if t.group(0).startswith('<!--'):
            continue
        name = t.group(2).lower()
        if name in VOID or t.group(3):
            continue
        if t.group(1):
            for i in range(len(stack) - 1, -1, -1):
                if stack[i][0] == name:
                    del stack[i:]
                    break
        else:
            stack.append((name, t.start()))
    main_len = element_end(html, mm.start(), 'main') - mm.end()
    for name, s in stack:
        if name == 'section':
            e = element_end(html, s, 'section')
            if (e - s) < 0.6 * main_len:
                return s, e
            break
    return h1.start(), element_end(html, h1.start(), 'h1')


def h1_text(html):
    m = re.search(r'<h1\b[^>]*>(.*?)</h1>', html, re.S)
    if not m:
        raise ValueError('首页没有 <h1>')
    return unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()


def line_fields(line):
    return [f.strip() for f in re.split(r'[|,，]\s*', line) if f.strip()]


# ------------------------------------------------------------------ commands
def cmd_assign(opt):
    rp = registry_path(opt)
    reg = load_registry(rp)
    plan = load_json(norm_path(opt.plan))
    print('%-28s %-30s %s' % ('站点', 'skin_id', '说明'))
    for x in plan:
        sid, new = ensure_site(reg, x['key'], x.get('domain') or x['key'])
        print('%-28s %-30s %s%s' % (x['key'], sid, skins.describe(sid), '' if new else '（已有）'))
    dump_json(rp, reg)
    print('已记录 %d 个站 -> %s' % (len(reg['sites']), rp))
    return 0


def cmd_list(opt):
    total = len(skins.all_ids())
    print('骨架 %d × 配色 %d × 圆角 %d × 按钮 %d × 纹理 %d = %d 种组合（预设 %d 套）'
          % (len(skins.LAYOUTS), len(skins.PALETTES), len(skins.RADII), len(skins.BUTTONS), len(skins.TEXTURES), total, len(skins.PRESETS)))
    for k, v in skins.LAYOUTS.items():
        print('  骨架 %-9s %s' % (k, v))
    for k, v in skins.PALETTES.items():
        print('  配色 %-9s %s' % (k, v[0]))
    rp = registry_path(opt) if (opt.registry or opt.manifest) else None
    if rp and rp.exists():
        reg = load_registry(rp)
        print('已分配 %d 个站，剩余 %d 种' % (len(reg['sites']), total - len(reg['sites'])))
    return 0


def cmd_apply(opt):
    build = norm_path(opt.build)
    ct = load_json(norm_path(opt.content))
    man = load_json(norm_path(opt.manifest))
    site = (man.get('sites') or {}).get(opt.site_key)
    if not site:
        sys.exit('media_manifest 里没有站点 %s：先跑 media_manifest.py allocate' % opt.site_key)
    domain = ct.get('domain') or opt.site_key
    rp = registry_path(opt)
    reg = load_registry(rp)
    sid, reg_changed = ensure_site(reg, opt.site_key, domain, opt.skin)

    (build / 'assets' / 'media').mkdir(parents=True, exist_ok=True)

    def place(entry):
        src = norm_path(entry['src'])
        dst = build / entry['file']
        if not src.exists() or src.stat().st_size == 0:
            sys.exit('素材缺失或为空: %s' % src)
        if not dst.exists() or dst.stat().st_size != src.stat().st_size:
            shutil.copyfile(src, dst)
        return entry['file']

    hv = site['hero_video']
    hero = dict(video=place(hv), poster=place(site['poster']), width=hv.get('width'), height=hv.get('height'),
                label=ct.get('name') or '首屏预览')
    items = sorted((it for ch in ct['channels'] for it in ch['items']), key=lambda it: it.get('date', ''), reverse=True)
    covers = site['covers']
    if len(items) < len(covers):
        sys.exit('内容条目少于主推卡片数')
    featured = [dict(href='/%s/%s/' % (opt.type, it['id']), title=it['title'], cover=place(cv),
                     width=cv.get('width'), height=cv.get('height')) for it, cv in zip(items, covers)]
    chans = [dict(slug=ch['slug'], name=ch['name'], desc=ch.get('desc', '')) for ch in ct['channels']]

    idx = build / 'index.html'
    html = read_text(idx)
    title_h1 = h1_text(html)
    s, e = hero_span(html)
    c, v = skins.names(domain, sid)
    block = skins.render(sid, c, dict(h1=title_h1, sub=ct.get('desc') or '', kicker=ct.get('kicker'), chans=chans,
                                      fields=line_fields(ct['line']), hero=hero, featured=featured))
    html = html[:s] + block + html[e:]
    if len(re.findall(r'<h1\b', html)) != 1:
        sys.exit('替换后 H1 数量不是 1，放弃写入（这个模板首屏结构特殊，先人工看一下）')

    cssf = sorted(build.glob('style.*.css'))
    if len(cssf) != 1:
        sys.exit('build 里应当恰好有一个 style.*.css，实际 %d 个' % len(cssf))
    old = cssf[0]
    css = re.sub(re.escape(skins.CSS_START) + r'.*?' + re.escape(skins.CSS_END), '', read_text(old), flags=re.S).rstrip('\n')
    css = css + '\n' + skins.css(sid, c, v) + '\n'
    new = build / ('style.%s.css' % hashlib.md5(css.encode('utf-8')).hexdigest()[:8])
    write_text(idx, html)
    if new.name != old.name:
        write_text(new, css)
        old.unlink()
        for p in build.rglob('*.html'):
            t = read_text(p)
            if old.name in t:
                write_text(p, t.replace('/' + old.name, '/' + new.name))
    if reg_changed:
        dump_json(rp, reg)
    print('皮肤 %s（%s）| 站点 %s | 首屏视频 %s | 主推 %d | CSS %s'
          % (sid, skins.describe(sid), opt.site_key, hero['video'], len(featured), new.name))
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('assign')
    p.add_argument('--plan', required=True)
    p.add_argument('--registry')
    p = sub.add_parser('list')
    p.add_argument('--registry')
    p.add_argument('--manifest')
    p = sub.add_parser('apply')
    p.add_argument('--build', required=True)
    p.add_argument('--content', required=True)
    p.add_argument('--type', required=True, choices=['video', 'comic', 'drama'])
    p.add_argument('--manifest', required=True)
    p.add_argument('--site-key', required=True)
    p.add_argument('--registry')
    p.add_argument('--skin', help='强制指定 skin_id（仍检查不与他站重复）')
    opt = ap.parse_args()
    sys.exit({'assign': cmd_assign, 'list': cmd_list, 'apply': cmd_apply}[opt.cmd](opt))


if __name__ == '__main__':
    main()
