# -*- coding: utf-8 -*-
"""写作代理按画面自由分组写好 content.json(item id 用原图 id)后, 用本脚本按频道顺序重新编号为 v01~v20,
并同步重命名 assets/covers/*.jpg 与 assets/videos/*.mp4。用法: python finalize30.py <key>"""
import json, os, shutil, sys
B = '{{WORKDIR}}/建站批量/batch_37/'
k = sys.argv[1]
d = B + 'sites/%s/' % k
c = json.load(open(d + 'content.json', encoding='utf-8'))
items = [it for ch in c['channels'] for it in ch['items']]
if len(items) != 20: raise SystemExit('作品数不是20: %d' % len(items))
old = [it['id'] for it in items]
if len(set(old)) != 20: raise SystemExit('item id 重复')
mp = {o: 'v%02d' % (i + 1) for i, o in enumerate(old)}
if all(o == n for o, n in mp.items()):
    print(k, '无需重编号'); sys.exit(0)
for sub, ext in (('covers', '.jpg'), ('videos', '.mp4')):
    base = d + 'assets/' + sub + '/'
    for o in old:
        p = base + o + ext
        if os.path.exists(p): os.replace(p, base + 'tmp_' + o + ext)
        elif sub == 'covers': raise SystemExit('缺封面 ' + p)
    for o in old:
        t = base + 'tmp_' + o + ext
        if os.path.exists(t): os.replace(t, base + mp[o] + ext)
for it in items:
    n = mp[it['id']]
    it['id'] = n; it['cover'] = 'covers/%s.jpg' % n; it['media'] = 'videos/%s.mp4' % n
json.dump(c, open(d + 'content.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(['v%02d' % (i + 1) for i in range(20)], open(d + 'ids.json', 'w'))
print(k, '已重编号', ' '.join('%s>%s' % (o, mp[o]) for o in old if o != mp[o]))
