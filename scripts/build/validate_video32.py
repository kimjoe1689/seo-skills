# -*- coding: utf-8 -*-
"""batch_37 视频站严格校验。用法: python validate_video32.py <key> [mid|tail]  (不给则取 plan.json 里的 want)"""
import json, re, sys, os, collections
B = '{{WORKDIR}}/建站批量/batch_37/'
LT = ['在线观看', '在线阅读', '免费观看', '免费阅读', '在线看', '免费在线看', '免费追更', '高清在线', '在线追更', '免费畅看', '全集免费', '免费在线观看', '高清免费观看']
GEN_ALL = ['日韩电影', '欧美电影', '日韩大片', '欧美大片', '国产大片', '国产电影', '日韩剧', '国产剧', '欧美剧', '古装大片', '古装剧']
GEN = list(GEN_ALL)
GEN_VID = ['日韩视频', '欧美视频', '国产视频']
GEN_DRAMA = ['日韩剧', '国产剧', '欧美剧', '古装剧']
GEN_HAN = ['日韩剧']
_BAD = re.compile(r'追更|全集|完整版|全片|全篇|正版|授权|官方|独家|下载|APP|会员|写真|图库|美女|性感|诱惑')
CUR = ['']


class _B:
    def search(self, s): return _BAD.search(s.replace(CUR[0], '') if CUR[0] else s)


BAD = _B()
BANNED = ['点击播放', '点击即可', '点开即', '点击封面', '镜头缓缓', '缓缓推近', '缓慢推近', '十秒很快', '唯一的', '唯一一', '细看会发现', '我们只写', '不编造', '不声称', '不涉及任何', '频道里最', '无需任何额外', '青苔']
plan = {s['key']: s for s in json.load(open(B + 'plan.json', encoding='utf-8'))}
HM = '{{BAIDU_TONGJI_ID}}'
HAN = re.compile(r'[\u4e00-\u9fff]')


def han(s): return len(HAN.findall(s))


def pos(t):
    for w in LT:
        i = t.rfind(w)
        if i >= 0: return 'mid' if han(t[i + len(w):]) >= 2 else 'tail'
    return 'none'


def check(k, want):
    errs = []
    f = B + 'sites/' + k + '/content.json'
    if not os.path.exists(f): return ['content.json 不存在']
    c = json.load(open(f, encoding='utf-8'))
    s = plan[k]; line = s['line']; CUR[0] = line
    GEN[:] = GEN_VID if s.get('kind') == 'vid' else (GEN_DRAMA if s.get('kind') == 'drama' else (GEN_HAN if s.get('kind') == 'hanju' else GEN_ALL))
    _fb = {'ou': r'日韩|国产|古装|日剧|韩剧', 'comic_jk': r'国产|欧美|电影|大片|影院|短片', 'vid': r'电影|大片|影院|放映|日剧|韩剧|美剧', 'drama': r'电影|大片|影院|放映', 'hanju': r'国产|欧美|古装|电影|大片|影院|放映|日剧|美剧'}.get(s.get('kind'))
    if _fb:
        _m = re.search(_fb, json.dumps(c, ensure_ascii=False))
        if _m: errs.append('本站品牌词限定，全站不得出现「%s」' % _m.group())
    if c.get('line') != line or c.get('name') != line: errs.append('line/name 必须等于 ' + line)
    if c.get('domain') != s['domain']: errs.append('domain 必须是 ' + s['domain'])
    if not c.get('hero_video'): errs.append('需要 "hero_video": true')
    if c.get('hm_extra') != HM or not c.get('hm_only'): errs.append('hm_extra/hm_only 必须是 %s / true' % HM)
    ht = c.get('home_title', '')
    if s.get('home_title') and ht != s['home_title']: errs.append('home_title须与plan一字不差: ' + s['home_title'])
    if not re.match(re.escape(line) + r'[_\-|｜]', ht): errs.append('home_title须以「品牌词+分隔符(_ - |)」开头')
    if not (22 <= han(ht) <= 48): errs.append('home_title汉字数%d(22~48)' % han(ht))
    if pos(ht) != want: errs.append('home_title长尾词应在「%s」, 现在%s' % (want, pos(ht)))
    if sum(1 for w in GEN if w in ht) < (1 if s.get('kind') == 'hanju' else 2): errs.append('home_title类型词不足')
    if BAD.search(ht): errs.append('home_title含禁词')
    _hts = ht.replace(line, '')
    for _g in GEN:
        if _g in _hts and not any(_g in n for n in [x['name'] for x in c.get('channels', [])]): errs.append('首页标题里的「%s」必须有对应频道名（标题与内容要一致）' % _g)
    th = c.get('theme', '')
    if not (14 <= han(th) <= 30): errs.append('theme 14~30字(现在%d)' % han(th))
    d = c.get('desc', '')
    if not d.startswith(line + '（' + s['root'] + '）'): errs.append('desc须以「%s（%s）」开头' % (line, s['root']))
    if not (60 <= han(d) <= 130) or not any(w in d for w in LT): errs.append('desc 60~130字且含长尾词(现在%d字)' % han(d))
    if han(c.get('intro', '')) < 150: errs.append('intro需>=150字')
    chs = c.get('channels', [])
    if len(chs) != 5: errs.append('频道数须为5')
    names = [x['name'] for x in chs]
    if len(set(names)) != len(names): errs.append('频道名重复')
    for n in names:
        if not ((4 if s.get('kind') == 'vid' else 5) <= han(n) <= 12) or BAD.search(n): errs.append('频道名不合规 ' + n)
    if sum(1 for n in names if any(w in n for w in GEN)) < (2 if s.get('kind') == 'hanju' else 3): errs.append('至少3个频道名含类型词')
    its = [it for ch in chs for it in ch['items']]
    ids = ['v%02d' % (i + 1) for i in range(20)]
    if [it['id'] for it in its] != ids: errs.append('作品id须依次为v01~v20 且每频道4条(用finalize32重编号)')
    ts = [it['title'] for it in its]
    if len(set(ts)) != len(ts): errs.append('作品名站内重复')
    cnt = collections.Counter(pos(t) for t in ts)
    for t in ts:
        if not (6 <= han(t) <= 26) or BAD.search(t): errs.append('作品名长度/禁词 ' + t)
    if cnt['none'] > 2: errs.append('无长尾词的作品名过多(%d)' % cnt['none'])
    if not (11 <= cnt['mid'] <= 16): errs.append('长尾词在中部的作品名应11~16个(目标14), 现在%d' % cnt['mid'])
    if not (4 <= cnt['tail'] <= 9): errs.append('长尾词在尾部的作品名应4~9个(目标6), 现在%d' % cnt['tail'])
    nb = 0; opens = collections.Counter(); ends = collections.Counter(); sents = collections.Counter(); ten = click = 0
    for ch in chs:
        cg = [g for g in GEN if g in ch['name']]
        if len(cg) > 1: errs.append('频道名含多个剧种词: ' + ch['name'])
        for it in ch['items']:
            b = it['body']; t = it['title']; sm = it.get('summary', ''); tg = it.get('tags', [])
            text = t + ' ' + ' '.join(tg) + ' ' + sm + ' ' + b
            if han(b) < 330: errs.append('%s 正文<330字(%d)' % (it['id'], han(b)))
            if BAD.search(text): errs.append('%s 含禁词 %s' % (it['id'], BAD.search(text).group()))
            if line in b: nb += 1
            if line not in tg or not (3 <= len(tg) <= 6): errs.append('%s tags须含品牌词且3~6个' % it['id'])
            if it.get('cover') != 'covers/%s.jpg' % it['id'] or it.get('media') != 'videos/%s.mp4' % it['id']: errs.append('%s cover/media路径' % it['id'])
            opens[b.strip()[:12]] += 1; ends[b.strip()[-10:]] += 1
            for x in re.split(r'[。！？\n]', b):
                x = x.strip()
                if len(x) >= 8: sents[x] += 1
            for g in GEN:
                if g in (t + ' ' + ' '.join(tg)).replace(line, '') and g not in cg: errs.append('%s 标题/标签含剧种词「%s」与频道「%s」不一致' % (it['id'], g, ch['name']))
                if g in b.replace(line, '') and g not in cg: errs.append('%s 正文含剧种词「%s」与频道「%s」不一致' % (it['id'], g, ch['name']))
            if '古装' in text and not any('古装' in g for g in cg): errs.append('%s 含「古装」但频道不是古装频道' % it['id'])
            for w in BANNED:
                if w in b or w in sm or w in t: errs.append('%s 含禁用句式/词「%s」' % (it['id'], w))
            if re.search(r'放在.{0,10}频道|频道里', b): errs.append('%s 含「放在…频道/频道里」元说明' % it['id'])
            if s.get('kind') != 'hanju' and re.search(r'(?<![日韩])[日韩美]剧', text.replace(line, '').replace('日韩剧', '').replace('欧美剧', '')): errs.append('%s 含日剧/韩剧/美剧字样' % it['id'])
            if '十秒' in b: ten += 1
            if '点击' in b: click += 1
    if nb < 12: errs.append('正文含完整品牌词的条目只有%d(需>=12)' % nb)
    if any(n > 1 for n in opens.values()): errs.append('正文开头雷同')
    if any(n > 1 for n in ends.values()): errs.append('多条正文结尾相同')
    dup = [x for x, n in sents.items() if n > 1]
    if dup: errs.append('站内重复整句 %d 处: %s' % (len(dup), dup[:2]))
    if ten > 5: errs.append('正文含「十秒」的条目 %d 条(>5)' % ten)
    if click > 2: errs.append('正文含「点击」的条目 %d 条(>2)' % click)
    intro = c.get('intro', '')
    for ch in chs:
        if ch['name'] not in intro: errs.append('intro 未提到频道名「%s」' % ch['name'])
    return errs


if __name__ == '__main__':
    k = sys.argv[1]; wp = sys.argv[2] if len(sys.argv) > 2 else plan[k]['want']
    e = check(k, wp)
    print(k, 'OK' if not e else 'FAIL')
    for x in e[:40]: print('  -', x)
