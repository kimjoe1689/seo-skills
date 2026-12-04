# -*- coding: utf-8 -*-
"""补丁后把 build_patch/sitemap.xml 里「内容有改动的页面」的 lastmod 更新为 DAY。
用法: python fix_lastmod.py <site_dir> <YYYY-MM-DD>"""
import sys, os, re, hashlib, urllib.parse
site, DAY = sys.argv[1:3]
bd, out = os.path.join(site, 'build'), os.path.join(site, 'build_patch')
def md5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()
changed = set()
for root, _, fs in os.walk(out):
    for f in fs:
        rel = os.path.relpath(os.path.join(root, f), out).replace(os.sep, '/')
        if not rel.endswith('.html'): continue
        old = os.path.join(bd, rel.replace('/', os.sep))
        if (not os.path.exists(old)) or md5(old) != md5(os.path.join(root, f)):
            changed.add(rel)
def path_of(rel):
    if rel == 'index.html': return '/'
    if rel.endswith('/index.html'): return '/' + rel[:-len('index.html')]
    return '/' + rel
paths = {path_of(r) for r in changed}
sp = os.path.join(out, 'sitemap.xml')
x = open(sp, encoding='utf-8').read(); n = 0
def sub(m):
    global n
    loc = urllib.parse.unquote(urllib.parse.urlparse(m.group(1)).path)
    if loc in paths:
        n += 1; return '<loc>%s</loc><lastmod>%s</lastmod>' % (m.group(1), DAY)
    return m.group(0)
x2 = re.sub(r'<loc>([^<]+)</loc><lastmod>[^<]*</lastmod>', sub, x)
open(sp, 'w', encoding='utf-8').write(x2)
print('lastmod 已更新', n, '条; 改动页面', len(paths))
