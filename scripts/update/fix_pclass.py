# -*- coding: utf-8 -*-
"""样板条目摘要==第一段时, 补丁会把「摘要行」并进第一段且丢样式类。按样板页补齐: ①正文段落带样板的样式类 ②第一段前补回摘要行。
用法: python fix_pclass.py <site_dir> <new_id> <donor_id>"""
import sys, os, re, json, collections
site, nid, did = sys.argv[1:4]
urlp = 'video' if nid[0] == 'v' else ('drama' if nid[0] == 'd' else 'comic')
E = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
c = json.load(open(os.path.join(site, 'content.json'), encoding='utf-8'))
items = {i['id']: i for ch in c['channels'] for i in ch['items']}
don, new = items[did], items[nid]
d = open(os.path.join(site, 'build', urlp, did, 'index.html'), encoding='utf-8').read()
npth = os.path.join(site, 'build_patch', urlp, nid, 'index.html'); n = open(npth, encoding='utf-8').read()
paras = lambda b: [p.strip() for p in re.split(r'\n\n|\n', b) if p.strip()]
dp, np_ = paras(don['body']), paras(new['body'])
cls = collections.Counter()
for p in dp:
    m = re.search(r'<p class="([^"]+)">' + re.escape(E(p)) + '</p>', d) or re.search(r'<p class="([^"]+)">' + re.escape(p) + '</p>', d)
    if m: cls[m.group(1)] += 1
if not cls: print('样板正文段落无样式类, 不处理'); sys.exit(0)
cl = cls.most_common(1)[0][0]
done = 0
for p in np_:
    for t in (E(p), p):
        if ('<p>' + t + '</p>') in n:
            n = n.replace('<p>' + t + '</p>', '<p class="%s">%s</p>' % (cl, t), 1); done += 1; break
# 摘要行: 样板页里「摘要」<p> 在第一段之前
first = '<p class="%s">%s</p>' % (cl, E(np_[0]))
sm = '<p>%s</p>' % E(new['summary'])
if first in n and sm not in n[:n.find(first) + 1] and (n.find(first) - n.rfind('</nav>', 0, n.find(first))) < 20:
    n = n.replace(first, sm + first, 1); added = 1
else: added = 0
open(npth, 'w', encoding='utf-8').write(n)
print('样式类', cl, '段落补类', done, '/', len(np_), '补摘要行', added)
