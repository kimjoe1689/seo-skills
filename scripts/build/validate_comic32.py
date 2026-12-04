import json, re, os, sys, collections
B = '{{WORKDIR}}/建站批量/batch_37/'
LT = ['在线观看', '在线阅读', '免费观看', '免费阅读', '在线看', '免费在线看', '免费追更', '高清在线', '在线追更', '免费畅读', '全集免费', '免费在线阅读', '免费在线观看']
CAT = ['日韩动漫', '国产原创动漫', '国产漫画', '国产动漫', '日韩漫画', '国产特色原创漫画', '国产原创漫画', '国产特色']
BAD = re.compile(r'影院|放映|短片|播放|十秒|10秒')
plan = {s['key']: s for s in json.load(open(B + 'plan.json', encoding='utf-8'))}
HM_ID = '{{BAIDU_TONGJI_ID}}'


def han(s): return len(re.findall(r'[\u4e00-\u9fff]', s))


def pos(t):
    best = None
    for w in LT:
        i = t.rfind(w)
        if i < 0: continue
        after = han(t[i + len(w):])
        best = 'mid' if after >= 2 else 'tail'
        break
    return best or 'none'


def check(k, want_pos='mid'):
    errs = []
    f = B + 'sites/' + k + '/content.json'
    if not os.path.exists(f): return ['content.json 不存在']
    c = json.load(open(f, encoding='utf-8'))
    s = plan[k]; line = s['line']; ppc = 1
    _fb = {'ou': r'日韩|国产|古装|日剧|韩剧', 'comic_jk': r'国产|欧美|电影|大片|影院|短片'}.get(s.get('kind'))
    if _fb:
        _m = re.search(_fb, json.dumps(c, ensure_ascii=False))
        if _m: errs.append('本站品牌词限定，全站不得出现「%s」' % _m.group())
    _m = re.search(r'电影|大片|影院|放映|短片', json.dumps(c, ensure_ascii=False))
    if _m: errs.append('漫画站全站不得出现影视词: ' + _m.group())
    if c.get('line') != line or c.get('name') != line: errs.append('line/name 必须等于品牌词 ' + line)
    if c.get('domain') != s['domain']: errs.append('domain 必须是 ' + s['domain'])
    if c.get('hero_video'): errs.append('不应有 hero_video')
    if c.get('hm_extra') != HM_ID or not c.get('hm_only'): errs.append('hm_extra/hm_only 必须是 %s / true' % HM_ID)
    ht = c.get('home_title', '')
    if s.get('home_title') and ht != s['home_title']: errs.append('home_title须与plan一字不差: ' + s['home_title'])
    if not re.match(re.escape(line) + r'[_\-|｜]', ht): errs.append('home_title须以「品牌词+分隔符(_ - |)」开头')
    if not (22 <= han(ht) <= 48): errs.append('home_title汉字数%d(22~48)' % han(ht))
    if pos(ht) != want_pos: errs.append('home_title长尾词应在「%s」(mid=后面还有>=2个汉字, tail=以长尾词结尾), 现在是%s' % (want_pos, pos(ht)))
    if sum(1 for w in CAT if w in ht) < 2: errs.append('home_title至少含2个类型词')
    if BAD.search(ht): errs.append('home_title含禁词')
    _hts = ht.replace(line, '')
    _blob = ' '.join([x['name'] for x in c.get('channels', [])] + [g for ch in c.get('channels', []) for it in ch.get('items', []) for g in it.get('tags', [])])
    for _w in ['日韩漫画', '日韩动漫', '国产原创漫画', '国产漫画', '国产动漫', '热血冒险', '治愈日常', '校园恋爱', '奇幻冒险', '校园', '恋爱', '冒险', '治愈', '日常', '奇幻', '热血']:
        if _w in _hts and _w not in _blob and not (_w in ('校园','恋爱','冒险','治愈','日常','奇幻','热血') and any(_w in x for x in ['热血冒险','治愈日常','校园恋爱','奇幻冒险'] if x in _hts)): errs.append('首页标题里的「%s」必须出现在频道名或标签里（标题与内容要一致）' % _w)
    th = c.get('theme', '')
    if not (14 <= han(th) <= 30) or not ('漫画' in th or '动漫' in th): errs.append('theme 14~30字且含漫画/动漫')
    d = c.get('desc', '')
    if not d.startswith(line + '（' + s['root'] + '）'): errs.append('desc须以「%s（%s）」开头' % (line, s['root']))
    if not (60 <= han(d) <= 130) or not any(w in d for w in LT): errs.append('desc 60~130字且含长尾词 (现在%d字)' % han(d))
    if han(c.get('intro', '')) < 150: errs.append('intro需>=150字')
    chs = c.get('channels', [])
    if len(chs) != 5: errs.append('频道数须为5')
    names = [x['name'] for x in chs]
    if len(set(names)) != len(names): errs.append('频道名重复')
    for n in names:
        if not (5 <= han(n) <= 12) or BAD.search(n): errs.append('频道名不合规 ' + n)
    if sum(1 for n in names if any(w in n for w in CAT)) < 5: errs.append('5个频道名都必须含类型词(日韩漫画/日韩动漫/国产漫画/国产动漫/国产原创漫画…)')
    for ch in chs:
        cd = ch.get('desc', ''); tw = [w for w in CAT if w in ch['name']]
        if not ('漫画' in cd or '动漫' in cd or '漫剧' in cd): errs.append('频道「%s」desc须写出漫画/动漫内容(含「漫画」或「动漫」)' % ch['name'])
        if tw and not any(w in cd for w in tw): errs.append('频道「%s」desc须含与频道名一致的类型词「%s」' % (ch['name'], tw[0]))
        if han(cd) < 40: errs.append('频道「%s」desc太短(<40字)' % ch['name'])
    its = [it for ch in chs for it in ch['items']]
    ids = ['c%02d' % (i + 1) for i in range(20)]
    if [it['id'] for it in its] != ids: errs.append('作品id须依次为c01~c20 且每频道4部')
    ts = [it['title'] for it in its]
    if len(set(ts)) != len(ts): errs.append('作品名站内重复')
    cnt = collections.Counter(pos(t) for t in ts)
    for t in ts:
        if not (6 <= han(t) <= 24) or BAD.search(t): errs.append('作品名长度/禁词 ' + t)
    if cnt['none'] > 2: errs.append('无长尾词的作品名过多(%d)' % cnt['none'])
    if not (11 <= cnt['mid'] <= 16): errs.append('长尾词在中部的作品名应11~16个(目标14), 现在%d' % cnt['mid'])
    if not (4 <= cnt['tail'] <= 9): errs.append('长尾词在尾部的作品名应4~9个(目标6), 现在%d' % cnt['tail'])
    nb = 0; opens = collections.Counter(); sents = collections.Counter()
    for it in its:
        b = it['body']
        if han(b) < 330: errs.append('%s 正文<330字(%d)' % (it['id'], han(b)))
        if BAD.search(b): errs.append('%s 正文含禁词' % it['id'])
        if line in b: nb += 1
        opens[b.strip()[:12]] += 1
        for x in re.split(r'[。！？\n]', b):
            x = x.strip()
            if len(x) >= 8: sents[x] += 1
        if len(it.get('chapters', [])) != 4: errs.append('%s 须4话' % it['id'])
        for ci, chp in enumerate(it.get('chapters', [])):
            exp = ['pages/%s_%d_%d.jpg' % (it['id'], ci + 1, p + 1) for p in range(ppc)]
            if chp.get('pages') != exp: errs.append('%s 第%d话pages须为%s' % (it['id'], ci + 1, exp)); break
        tg = it.get('tags', [])
        if line not in tg or not (3 <= len(tg) <= 6): errs.append('%s tags须含品牌词且3~6个' % it['id'])
        if it.get('cover') != 'covers/%s.jpg' % it['id']: errs.append('%s cover路径须为covers/%s.jpg' % (it['id'], it['id']))
    if nb < 12: errs.append('正文提到完整品牌词的条目只有%d(需>=12)' % nb)
    if any(n > 1 for n in opens.values()): errs.append('正文开头雷同')
    if any(n > 1 for n in sents.values()): errs.append('站内有重复整句')
    return errs


if __name__ == '__main__':
    k = sys.argv[1]; wp = sys.argv[2] if len(sys.argv) > 2 else plan[k]['want']
    e = check(k, wp)
    print(k, 'OK' if not e else 'FAIL')
    for x in e[:25]: print('  -', x)
