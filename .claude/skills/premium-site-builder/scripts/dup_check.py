# -*- coding: utf-8 -*-
"""Duplication gate for built sites: text fragments and images, within one site and across sites.

Why: a synopsis assembled from shared banks can pass a whole-document similarity check (Jaccard over the full
text stays low) while one whole sentence is identical on many works with only the character name swapped, e.g.
"X继承了外地亲戚留下的一间小店，附带一位不肯走的租客" on three sites. Readers and reviewers see that as copying.

Text: every paragraph in <main> of every work page is reduced to its Chinese characters, with all work titles,
channel names, tag names and the site name removed. Two works "share a fragment" when they have a run of
>= --run (default 10) identical characters in the same section. Names are 2-3 characters, so swapping the name
does not hide a shared sentence. Sections: lead (before the first H2), plot (剧情/简介/故事 H2), notes (the others).

Images: every <img>/poster/og:image file a work page uses, by sha256 (identical bytes) and by a 64-bit dHash
from ffmpeg (same picture re-encoded / resized / slightly cropped: Hamming distance <= --hamming, default 6).
A work's own cover reused on its own page several times is fine; the same picture on two different works is not.

  python dup_check.py --sites D:/.../sites [--sites more ...] [--json out.json] [--max-text 0] [--max-image 0]
  --sites takes directories that hold <domain>/build (or are themselves a build with index.html).
Exit code 1 when a limit is exceeded. Use --scope plot to gate only synopses (the default gates every section).
"""
import argparse
import concurrent.futures as cf
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

WORK_DIRS = ('video', 'drama', 'comic', 'movie', 'tv', 'anime', 'vlog', 'play', 'watch', 'read')
HAN = re.compile(r'[\u4e00-\u9fff]')


def builds(roots):
    out = []
    for r in roots:
        r = Path(r)
        if (r / 'index.html').exists():
            out.append((r.parent.name if r.name == 'build' else r.name, r))
            continue
        for d in sorted(r.iterdir()):
            b = d / 'build' if (d / 'build' / 'index.html').exists() else d
            if (b / 'index.html').exists():
                out.append((d.name, b))
    return out


def work_pages(b):
    for wd in WORK_DIRS:
        base = b / wd
        if base.is_dir():
            for p in sorted(base.glob('*/index.html')):
                yield wd + '/' + p.parent.name, p


def strip_tags(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s))


def sections(page):
    m = re.search(r'<main\b.*?</main>', page, re.S | re.I)
    main = m.group(0) if m else page
    main = re.sub(r'<(script|style|nav|aside|footer|form)\b.*?</\1>', ' ', main, flags=re.S | re.I)
    cur, out = 'lead', []
    for tag, inner in re.findall(r'<(h2|h3|p|li|blockquote)\b[^>]*>(.*?)</\1>', main, re.S | re.I):
        t = strip_tags(inner).strip()
        if tag.lower() in ('h2', 'h3'):
            if tag.lower() == 'h2':
                cur = 'plot' if re.search(r'剧情|简介|故事|内容介绍', t) else 'notes'
            continue
        if t:
            out.append((cur, t))
    return out


def names_of(b, page_home):
    """Words that may legitimately repeat: titles, channel/tag names, site name (all removed before comparing)."""
    words = set()
    for p in list(b.glob('*/*/index.html')) + [b / 'index.html']:
        try:
            t = p.read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        h1 = re.search(r'<h1\b[^>]*>(.*?)</h1>', t, re.S | re.I)
        if h1:
            words.update(x.strip() for x in re.split(r'[｜|丨\-—]', strip_tags(h1.group(1))) if x.strip())
        words.update(re.findall(r'《([^》]{1,20})》', t))
    m = re.search(r'"name"\s*:\s*"([^"]{1,30})"', page_home)
    if m:
        words.add(m.group(1))
    return sorted((w for w in words if 2 <= len(w) <= 24), key=len, reverse=True)


def norm(text, words):
    for w in words:
        text = text.replace(w, '#')
    return ''.join(HAN.findall(text.replace('#', '〇'))).replace('〇', '#')


# ------------------------------------------------------------------ images
def dhash(path, ff):
    try:
        raw = subprocess.run([ff, '-v', 'error', '-i', str(path), '-vf', 'scale=9:8:flags=area,format=gray', '-frames:v', '1',
                              '-f', 'rawvideo', '-'], capture_output=True, timeout=30).stdout
    except Exception:
        return None
    if len(raw) != 72:
        return None
    bits = 0
    for y in range(8):
        for x in range(8):
            bits = (bits << 1) | (raw[y * 9 + x] > raw[y * 9 + x + 1])
    return bits


def img_refs(page, b):
    refs = set(re.findall(r'<img\b[^>]*\bsrc=["\']([^"\']+)', page, re.I))
    refs |= set(re.findall(r'\bposter=["\']([^"\']+)', page, re.I))
    refs |= set(re.findall(r'property=["\']og:image["\'][^>]*content=["\']([^"\']+)', page, re.I))
    out = set()
    for u in refs:
        u = re.sub(r'^https?://[^/]+', '', u).split('?')[0]
        if u.startswith('/') and not u.endswith('.svg'):
            f = b / u.lstrip('/')
            if f.is_file():
                out.add(f)
    return out


def own_cover(page, b):
    m = re.search(r'property=["\']og:image["\'][^>]*content=["\']([^"\']+)', page, re.I)
    if not m:
        return None
    f = b / re.sub(r'^https?://[^/]+', '', m.group(1)).split('?')[0].lstrip('/')
    return f if f.is_file() else None


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--sites', nargs='+', required=True)
    ap.add_argument('--run', type=int, default=10, help='shared run of this many Chinese characters = duplicate fragment')
    ap.add_argument('--scope', choices=('all', 'plot'), default='all')
    ap.add_argument('--hamming', type=int, default=6)
    ap.add_argument('--max-text', type=int, default=0, help='allowed duplicated fragments (default 0)')
    ap.add_argument('--max-image', type=int, default=0, help='allowed duplicated cover pictures (default 0)')
    ap.add_argument('--no-images', action='store_true')
    ap.add_argument('--json')
    ap.add_argument('--examples', type=int, default=12)
    opt = ap.parse_args()

    k = opt.run
    grams = defaultdict(set)  # (section, gram) -> {(site, work)}
    texts = {}                # (site, work, section) -> list of (raw sentence, normalized)
    covers, all_imgs = {}, defaultdict(set)
    sites = builds(opt.sites)
    if not sites:
        sys.exit('没有找到站点 build 目录')
    for site, b in sites:
        home = (b / 'index.html').read_text(encoding='utf-8', errors='replace')
        words = names_of(b, home)
        for wid, p in work_pages(b):
            page = p.read_text(encoding='utf-8', errors='replace')
            for sec, para in sections(page):
                if opt.scope == 'plot' and sec != 'plot':
                    continue
                for sent in re.split(r'(?<=[。！？；])', para):
                    n = norm(sent, words)
                    if len(n) < k:
                        continue
                    texts.setdefault((site, wid, sec), []).append((sent.strip(), n))
                    for i in range(len(n) - k + 1):
                        g = n[i:i + k]
                        if g.count('#') <= 1:
                            grams[(sec, g)].add((site, wid))
            c = own_cover(page, b)
            if c:
                covers[(site, wid)] = c
            for f in img_refs(page, b):
                all_imgs[f].add((site, wid))

    # duplicated sentences: a sentence of work A that contains a gram also used by another work
    dup_sent = defaultdict(set)  # normalized sentence key -> {(site, work)}
    raw_of = {}
    for (site, wid, sec), sents in texts.items():
        for raw, n in sents:
            others = set()
            for i in range(len(n) - k + 1):
                g = n[i:i + k]
                if g.count('#') <= 1:
                    others |= grams[(sec, g)] - {(site, wid)}
            if others:
                key = (sec, n)
                dup_sent[key] |= others | {(site, wid)}
                raw_of.setdefault(key, raw)
    # group sentences sharing a gram into one "fragment" family (union-find over grams)
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for key in dup_sent:
        sec, n = key
        gs = [(sec, n[i:i + k]) for i in range(len(n) - k + 1) if len(grams[(sec, n[i:i + k])]) > 1]
        for g in gs:
            parent[find(g)] = find(key)
    fam = defaultdict(set)
    for key in dup_sent:
        fam[find(key)].add(key)
    families = []
    for root, keys in fam.items():
        works = set().union(*(dup_sent[x] for x in keys))
        sitesn = {s for s, _ in works}
        same_site = any(sum(1 for s2, _ in works if s2 == s) > 1 for s in sitesn)
        families.append(dict(section=next(iter(keys))[0], works=len(works), sites=len(sitesn), same_site=same_site,
                             cross_site=len(sitesn) > 1, example=[raw_of[x] for x in list(keys)[:3]],
                             where=sorted('%s/%s' % w for w in works)[:6]))
    families.sort(key=lambda f: (-f['works'], f['section']))

    # images
    img_report = dict(checked=0, same_file=[], near=[])
    if not opt.no_images:
        ff = shutil.which('ffmpeg')
        files = sorted(all_imgs)
        sha = {}
        for f in files:
            sha[f] = hashlib.sha256(f.read_bytes()).hexdigest()
        dh = {}
        if ff:
            with cf.ThreadPoolExecutor(8) as ex:
                for f, h in zip(files, ex.map(lambda f: dhash(f, ff), files)):
                    dh[f] = h
        img_report['checked'] = len(files)
        img_report['dhash'] = bool(ff)
        # picture identity: union files with equal sha or near dHash
        par = {f: f for f in files}

        def fd(x):
            while par[x] != x:
                par[x] = par[par[x]]
                x = par[x]
            return x
        by_sha = defaultdict(list)
        for f in files:
            by_sha[sha[f]].append(f)
        for fs in by_sha.values():
            for f in fs[1:]:
                par[fd(f)] = fd(fs[0])
        hs = [(f, h) for f, h in dh.items() if h is not None]
        for i in range(len(hs)):
            for j in range(i + 1, len(hs)):
                if bin(hs[i][1] ^ hs[j][1]).count('1') <= opt.hamming:
                    par[fd(hs[i][0])] = fd(hs[j][0])
        pic = defaultdict(set)
        for f in files:
            pic[fd(f)].add(f)
        cover_pics = {}
        for w, f in covers.items():
            cover_pics.setdefault(fd(f), set()).add(w)
        for root, ws in cover_pics.items():
            if len(ws) > 1:
                sitesn = {s for s, _ in ws}
                img_report['near' if len({sha[f] for f in pic[root]}) > 1 else 'same_file'].append(dict(
                    works=sorted('%s/%s' % w for w in ws), sites=len(sitesn),
                    same_site=any(sum(1 for s2, _ in ws if s2 == s) > 1 for s in sitesn),
                    files=sorted(str(f) for f in pic[root])[:6]))

    tf = [f for f in families]
    img_dups = img_report['same_file'] + img_report['near']
    summary = dict(sites=len(sites), works=len({(s, w) for s, w, _ in texts}), run=k, scope=opt.scope,
                   text_fragments=len(tf), text_same_site=sum(f['same_site'] for f in tf), text_cross_site=sum(f['cross_site'] for f in tf),
                   text_by_section={s: sum(1 for f in tf if f['section'] == s) for s in ('lead', 'plot', 'notes')},
                   works_touched=len(set().union(*(dup_sent[x] for x in dup_sent))) if dup_sent else 0,
                   images_checked=img_report['checked'], image_dups=len(img_dups),
                   image_same_site=sum(d['same_site'] for d in img_dups), image_cross_site=sum(d['sites'] > 1 for d in img_dups))
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    for f in tf[:opt.examples]:
        print('[%s] %d 部作品 / %d 站%s：%s' % (f['section'], f['works'], f['sites'], '（含同站）' if f['same_site'] else '', f['example'][0][:60]))
    for d in img_dups[:opt.examples]:
        print('[图片] %d 部作品 / %d 站%s：%s' % (len(d['works']), d['sites'], '（含同站）' if d['same_site'] else '', ', '.join(d['works'][:4])))
    if opt.json:
        Path(opt.json).write_text(json.dumps(dict(summary=summary, text=tf, images=img_report), ensure_ascii=False, indent=1), encoding='utf-8')
    bad = summary['text_fragments'] > opt.max_text or summary['image_dups'] > opt.max_image
    print('结果：%s' % ('不通过' if bad else '通过'))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
