# -*- coding: utf-8 -*-
"""补丁后: 模板会给详情页 title/h1/og:title 自动加「品牌词-」前缀, 而新标题以品牌词开头 → 出现「品牌词-品牌词…」。
把 build_patch 里有改动的页面里的「品牌词-品牌词」收敛成「品牌词-」。用法: python fix_dup_brand.py <site_dir>"""
import sys, os, json, hashlib
site = sys.argv[1]; bd, out = os.path.join(site, 'build'), os.path.join(site, 'build_patch')
line = json.load(open(os.path.join(site, 'content.json'), encoding='utf-8'))['line']
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest(); n = 0
for root, _, fs in os.walk(out):
    for f in fs:
        if not f.endswith(('.html', '.xml')): continue
        p = os.path.join(root, f); old = os.path.join(bd, os.path.relpath(p, out))
        if os.path.exists(old) and md5(old) == md5(p): continue
        t = open(p, encoding='utf-8').read()
        t2 = t.replace(line + '-' + line, line + '-')
        if t2 != t: open(p, 'w', encoding='utf-8').write(t2); n += 1
print('fix_dup_brand: 修改页面', n)
