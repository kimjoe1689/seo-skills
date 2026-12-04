# -*- coding: utf-8 -*-
"""用法: python build_site.py --content content.json --type video|comic|drama --template-index 17 --out DIR [--assets DIR]"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import real

ap = argparse.ArgumentParser()
ap.add_argument('--content', required=True)
ap.add_argument('--type', required=True, choices=['video', 'comic', 'drama'])
ap.add_argument('--template-index', type=int, required=True, help='1-100(视频另有 1001-1020 内容丰富型)，对应模板清单中同类型的模板编号')
ap.add_argument('--out', required=True)
ap.add_argument('--assets', help='封面/媒体所在根目录，默认是 content.json 所在目录')
ap.add_argument('--no-strict', action='store_true', help='只警告不中止(不建议)')
a = ap.parse_args()

content = json.load(open(a.content, encoding='utf-8'))
assets = a.assets or os.path.dirname(os.path.abspath(a.content))
content, errs = real.load_and_validate(content, assets, a.type)
if errs:
    print('内容清单校验: %d 个问题' % len(errs))
    for e in errs[:50]: print(' -', e)
    if not a.no_strict or content is None: sys.exit(1)
b = real.Builder(a.type, a.template_index, content, assets, a.out)
b.build_all()
n = b.write()
print('完成: %s | 模板 %s_%03d (布局%s/%s) | 页面 %d | 频道 %d | 内容 %d' % (a.out, a.type, a.template_index, b.spec['layout'], b.S.style['name'], n, len(b.chans), len(b.items)))
