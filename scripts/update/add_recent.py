# -*- coding: utf-8 -*-
"""对新渲染的静态站(build目录)加「最近更新」板块并给当日新内容打标。用法: python add_recent.py <build_dir> <YYYY-MM-DD> [条数=6]"""
import sys, os, re
bd, day = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 6
MARK = ' · 最近更新'
# 1) 全站给当日日期的卡片/详情页打标
for root, _, fs in os.walk(bd):
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.join(root, f)
        h = open(p, encoding='utf-8').read()
        h2 = re.sub(r'(· ' + day + r')(</p>)', r'\1' + MARK + r'\2', h)
        if h2 != h: open(p, 'w', encoding='utf-8').write(h2)
# 2) 首页克隆「精选榜单」section 为「最近更新」
p = os.path.join(bd, 'index.html')
h = open(p, encoding='utf-8').read()
m = re.search(r'<h2[^>]*id="rank"[^>]*>', h)
if not m: sys.exit('NO_RANK_H2')
s0 = h.rfind('<section', 0, m.start())
s1 = h.index('</section>', m.end()) + len('</section>')
sec = h[s0:s1]
lis = re.findall(r'<li\b.*?</li>', sec, re.S)
def date_of(li):
    d = re.search(r'· (\d{4}-\d{2}-\d{2})', li); return d.group(1) if d else '0000'
def vid(li):
    d = re.search(r'/video/v(\d+)/|/(?:comic|drama|book|series)/[a-z]*(\d+)/', li); return int([x for x in d.groups() if x][0]) if d else 0
# 卡片里的列表可能只是榜单子集，需要从全站收集所有卡片
allcards = {}
for root, _, fs in os.walk(bd):
    for f in fs:
        if f.endswith('.html') and ('channel' in root or f == 'index.html'):
            t = open(os.path.join(root, f), encoding='utf-8').read()
            for li in re.findall(r'<li\b[^<]*data-t="[^"]*".*?</li>', t, re.S):
                href = re.search(r'href="([^"]+)"', li)
                if href: allcards.setdefault(href.group(1), li)
cards = list(allcards.values()) or lis
cards.sort(key=lambda li: (date_of(li), vid(li)), reverse=True)
pick = cards[:N]
# 用榜单里的 li 模板（带序号span）重排序号
def renum(li, i):
    return re.sub(r'(<span[^>]*>)\d+(</span>)', lambda mm: mm.group(1) + str(i) + mm.group(2), li, count=1)
body_start = sec.index(lis[0]); body_end = sec.rindex(lis[-1]) + len(lis[-1])
new_lis = ''.join(renum(li, i + 1) for i, li in enumerate(pick))
new_sec = sec[:body_start] + new_lis + sec[body_end:]
new_sec = re.sub(r'(<h2[^>]*)id="rank"([^>]*>)[^<]*', r'\1id="recent"\2最近更新', new_sec, count=1)
h = h[:s0] + new_sec + h[s0:]
open(p, 'w', encoding='utf-8').write(h)
print('最近更新: %d 条, 首条: %s' % (len(pick), re.sub(r'<[^>]+>', '|', pick[0])[:80]))
