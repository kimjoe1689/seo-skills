# -*- coding: utf-8 -*-
import argparse, os, shutil, sys

ap = argparse.ArgumentParser(description='复制模板并替换占位符')
ap.add_argument('--template', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--name', required=True)
ap.add_argument('--desc', required=True)
ap.add_argument('--keywords', required=True)
ap.add_argument('--domain', required=True)
ap.add_argument('--year', default='2026')
a = ap.parse_args()

if os.path.exists(a.out) and os.listdir(a.out):
    sys.exit('输出目录非空，拒绝覆盖: ' + a.out)
shutil.copytree(a.template, a.out, dirs_exist_ok=True)
meta = os.path.join(a.out, 'template.json')
if os.path.exists(meta):
    os.remove(meta)

rep = {'{{SITE_NAME}}': a.name, '{{SITE_DESC}}': a.desc, '{{SITE_KEYWORDS}}': a.keywords, '{{DOMAIN}}': a.domain, '{{YEAR}}': a.year}
n = 0
for root, _, files in os.walk(a.out):
    for f in files:
        if f.endswith(('.html', '.js', '.css')):
            p = os.path.join(root, f)
            t = open(p, encoding='utf-8').read()
            o = t
            for k, v in rep.items():
                t = t.replace(k, v.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;') if f.endswith('.html') else v)
            if t != o:
                open(p, 'w', encoding='utf-8', newline='\n').write(t); n += 1
print('完成: %s 已替换 %d 个文件，已剔除 template.json' % (a.out, n))
