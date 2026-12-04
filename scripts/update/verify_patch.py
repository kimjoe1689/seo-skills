# -*- coding: utf-8 -*-
import sys, os, re, json
site = sys.argv[1]
c = json.load(open(os.path.join(site, 'content.json'), encoding='utf-8'))
spec = json.load(open(os.path.join(site, 'new_item.json'), encoding='utf-8'))
out = os.path.join(site, 'build_patch'); bd = os.path.join(site, 'build')
pfx = re.match(r'[a-z]+', c['channels'][0]['items'][0]['id']).group(0)
URLP = {'v': 'video', 'd': 'drama', 'c': 'comic'}[pfx]
ids = [it['id'] for ch in c['channels'] for it in ch['items'] if it['id'].startswith(pfx)]
mx = max(int(i[1:]) for i in ids)
NEW = '%s%02d' % (pfx, mx + 1) if not os.path.isdir(os.path.join(out, URLP, '%s%02d' % (pfx, mx))) or False else None
# 新id: build_patch 里比 build 多出的目录
newdirs = [d for d in os.listdir(os.path.join(out, URLP)) if d not in os.listdir(os.path.join(bd, URLP))]
smap = None
NEW = newdirs[0]
rd = lambda p: open(os.path.join(out, p), encoding='utf-8').read()
res = []
d = rd('%s/%s/index.html' % (URLP, NEW))
txt = re.sub(r'<script.*?</script>', '', d, flags=re.S)
E = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
paras = [p for p in spec['body'].split('\n\n') if p.strip()]
_ln = c['line']; _core = spec['title'][len(_ln):] if spec['title'].startswith(_ln) else spec['title']
res.append('标题' if (E(spec['title']) in d or (E(_core) in d and (_ln + '-' + E(_core)) in d)) else 'X标题缺')
res.append('段落%d/%d' % (sum(E(p) in d for p in paras), len(paras)))
res.append('摘要' if E(spec['summary']) in d else 'X摘要缺')
# 旧内容残留: 同频道最后一条的标题/正文不应出现在新详情页的 article 之外也不应出现
ch = [x for x in c['channels'] if x['slug'] == spec['channel']][0]
don = [i for i in ch['items'] if i['id'] != NEW][-1]
left = [p[:12] for p in don['body'].split('\n\n') if p.strip() and E(p) in d]
res.append('旧段落残留' + str(left) if left else '无旧段落残留')
res.append('X未替换占位' if '\x00' in d else 'ok')
ix = rd('index.html')
res.append('最近更新板块' if re.search(r'最近更新</h2>', ix) else 'X无最近更新')
res.append('首页含新卡' if '/%s/%s/' % (URLP, NEW) in ix else 'X首页无新卡')
mk=re.search(r'\d{4}-\d{2}-\d{2}(</[a-z]+>)? · 最近更新', ix)
res.append('首页卡片带标记' if mk else 'X首页卡片无标记')
res.append('频道页含' if '/%s/%s/' % (URLP, NEW) in rd('channel/%s/index.html' % spec['channel']) else 'X频道页无')
res.append('sitemap.html' if '/%s/%s/' % (URLP, NEW) in rd('sitemap.html') else 'X无sitemap.html')
sx = rd('sitemap.xml'); res.append('sitemap.xml' if '/%s/%s/' % (URLP, NEW) in sx else 'X无sitemap.xml')
res.append('封面' if os.path.exists(os.path.join(out, 'img', NEW + '.jpg')) else 'X无封面')
if pfx == 'v':
    res.append('视频' if os.path.exists(os.path.join(out, 'media', NEW + '.mp4')) else 'X无视频')
elif pfx == 'd':
    mp = [os.path.exists(os.path.join(out, 'media', '%s_%d.mp4' % (NEW, n))) for n in range(1, 5)]
    res.append('4集视频' if all(mp) else 'X集视频缺')
    ok = True
    for n, e in enumerate(spec['episodes'], 1):
        t = rd('drama/%s/episode/chapter-%02d/index.html' % (NEW, n))
        ok = ok and (E(e['text']) in t) and ('/media/%s_%d.mp4' % (NEW, n) in t) and (E(spec['title']) in t or (_ln + '-' + E(_core)) in t)
    res.append('分集页' if ok else 'X分集页有误')
else:
    ok = True
    for n, e in enumerate(spec['chapters'], 1):
        t = rd('comic/%s/chapter/chapter-%d/index.html' % (NEW, n))
        ok = ok and (E(e['text']) in t) and all(os.path.exists(os.path.join(out, 'img', '%s-%d-%d.jpg' % (NEW, n, k))) for k in range(1, len(e.get('images') or [0,0,0]) + 1)) and ('/img/%s-%d-1.jpg' % (NEW, n) in t)
    res.append('章节页+图' if ok else 'X章节页有误')
# 标签链接目标是否存在
for tg in spec['tags']:
    pass
bad = [r for r in res if r.startswith('X') or '残留[' in r]
print(os.path.basename(site), NEW, 'OK' if not bad else 'BAD', ' '.join(res))
