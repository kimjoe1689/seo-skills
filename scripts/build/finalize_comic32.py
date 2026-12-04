# -*- coding: utf-8 -*-
"""漫画站: 写作代理按画面自由分组后(item id 用原图编号), 按频道顺序重编号为 c01~c20,
并同步重命名 assets/covers/cNN.jpg 与 assets/pages/cNN_k_1.jpg, 更新 content.json 里 id/cover/chapters.pages。
用法: python finalize_comic32.py <key>"""
import json, os, sys, re
B = '{{WORKDIR}}/建站批量/batch_37/'
k = sys.argv[1]
d = B + 'sites/%s/' % k
c = json.load(open(d + 'content.json', encoding='utf-8'))
items = [it for ch in c['channels'] for it in ch['items']]
if len(items) != 20: raise SystemExit('作品数不是20: %d' % len(items))
old = [it['id'] for it in items]
if len(set(old)) != 20: raise SystemExit('item id 重复')
mp = {o: 'c%02d' % (i + 1) for i, o in enumerate(old)}
if all(o == n for o, n in mp.items()):
    print(k, '无需重编号'); sys.exit(0)
pd = d + 'assets/pages/'; cd = d + 'assets/covers/'
# 先全部改成 tmp_ 名
for o in old:
    p = cd + o + '.jpg'
    if not os.path.exists(p): raise SystemExit('缺封面 ' + p)
    os.replace(p, cd + 'tmp_' + o + '.jpg')
for f in os.listdir(pd):
    m = re.match(r'^(c\d\d)_(\d+_\d+\.jpg)$', f)
    if m and m.group(1) in mp: os.replace(pd + f, pd + 'tmp_' + f)
# 再改成新名
for o in old:
    os.replace(cd + 'tmp_' + o + '.jpg', cd + mp[o] + '.jpg')
for f in os.listdir(pd):
    m = re.match(r'^tmp_(c\d\d)_(\d+_\d+\.jpg)$', f)
    if m and m.group(1) in mp: os.replace(pd + f, pd + mp[m.group(1)] + '_' + m.group(2))
def fix(s, o, n): return s.replace('pages/%s_' % o, 'pages/%s_' % n)
for it in items:
    o = it['id']; n = mp[o]
    it['id'] = n; it['cover'] = 'covers/%s.jpg' % n
    for chp in it.get('chapters', []):
        chp['pages'] = [fix(p, o, n) for p in chp.get('pages', [])]
json.dump(c, open(d + 'content.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(['c%02d' % (i + 1) for i in range(20)], open(d + 'ids.json', 'w'))
print(k, '已重编号', ' '.join('%s>%s' % (o, mp[o]) for o in old if o != mp[o]))
