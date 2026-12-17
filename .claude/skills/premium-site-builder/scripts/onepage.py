# -*- coding: utf-8 -*-
"""Content-type single-page landing sites (单页落地站, rules of 2026-12-11): pre-build plan + post-build gate.

  plan  关键词清单 → 类型 / 短品牌 / 红线 / 博主待确认 / 标题与描述自检
        python onepage.py plan --keys keys.txt [--json plan.json]      # keys.txt 每行 关键词<Tab>域名
  gate  逐页验收已生成的单页（index.html），跨站查 6 字片段重复率；有 error 退出码 1
        python onepage.py gate --pages out/ [--stage bare|full] [--online-dir 已上线站目录 ...] [--json gate.json]
        pages 下每个子目录 = 一个站（目录名 = 主机名，如 example.com 或 www.example.com），里面是 index.html

The generator itself (拼站程序) lives outside this repo; this module only encodes the rules so every batch is checked
the same way. Items of the 2026-12-11 prompt that are NOT enforced as written (see SKILL.md §13): user-review blocks
are editorial notes (no invented users / stars / Review JSON-LD); footer update time and © year are real, never random.
The bare domain is not a second site: it 301s to https://www.<domain> (owner decision 2026-12-17).
"""
import argparse
import datetime as _dt
import html as _html
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common  # noqa: E402,F401  (utf-8 stdout)

# ---------------------------------------------------------------- vocabulary
TYPES = ['视频', '短剧', '动漫', '漫画', 'vlog', '社区', '吃瓜', '图库', '博主']
TYPE_HINTS = [  # (type, keyword regex) — first match wins
    ('吃瓜', r'吃瓜|黑料|爆料'),
    ('短剧', r'短剧|微短剧|爽剧'),
    ('动漫', r'动漫|番剧|动画|新番|二次元|acg'),
    ('漫画', r'漫画|韩漫|日漫|国漫|条漫|漫|comic'),
    ('图库', r'图库|写真|美图|壁纸|图集|相册'),
    ('社区', r'社区|论坛|社|圈|交流|bbs'),
    ('vlog', r'vlog|日常|旅拍'),
    ('视频', r'视频|影视|影院|电影|剧场|tv|TV|直播|传媒|在线'),
]
BLOGGER_RE = re.compile(r'(姐姐|妹妹|老师|女神|小姐姐|博主|主播|酱|宝贝|一姐)$')
ACTIONS = {
    '视频': ['免费在线观看', '高清在线看'], '短剧': ['免费在线追', '全集在线看'], '动漫': ['免费在线观看', '高清在线看'],
    'vlog': ['免费在线观看', '高清在线看'], '博主': ['免费在线观看', '高清在线看'],
    '漫画': ['免费在线阅读', '下拉式阅读'], '社区': ['在线交流', '免费浏览'], '吃瓜': ['实时围观', '每日更新'],
    '图库': ['在线浏览', '免费欣赏'],
}
ENDINGS = {'社区': ('合集', '全集', '大全', '社区', '专区')}
ENDINGS_DEFAULT = ('合集', '全集', '大全')
# words that must not cross types (section 一.3)
CROSS = {'漫画': ['直播', '追剧'], '视频': ['章节', '条漫'], '短剧': ['章节', '条漫'], '动漫': ['章节', '条漫'],
         'vlog': ['章节', '条漫'], '图库': ['直播', '章节', '条漫'], '博主': ['韩剧', '美剧', '综艺', '院线', '章节', '条漫']}
VIDEO_TYPES = {'视频', '短剧', '动漫', 'vlog', '博主'}

MINOR_RE = re.compile(r'幼|萝|学生|校园|未成年|童|少女')                     # 十一.1 red line on keyword / domain
MINOR_PINYIN = re.compile(r'(you|luo|xuesheng|xiaoyuan|tong|shaonv)', re.I)  # domain hint only → manual check
BANNED = ['深夜', '预警', '演绎', '摆拍', '虚构']                                 # 十一.2
SENSITIVE = ['仙侠', '玄幻', '修仙', '校园', '学生', '少女', '少年', '萝莉', '私密', '激情', '福利', '诱惑', '情色', '大尺度',
             '限制级', '擦边', '劲爆', '裸聊', '约炮', '偷拍', '偷窥', '香艳', '午夜', '私人', '暧昧', '色情', '性感']  # 十一.3 + copy.SUGGESTIVE
_GUARD = {'福利': '福利(?!院)', '色情': '(?<!角)色情(?!绪)', '少年': '(?<!青)少年'}
WORD_RE = re.compile('|'.join(_GUARD.get(w, re.escape(w)) for w in BANNED + SENSITIVE))
CLICHE = ['打开就能看', '零门槛', '一键直达', '海量资源', '应有尽有', '全网最全']
STATS_RE = re.compile(r'hm\.baidu\.com|cnzz\.com|51\.la|googletagmanager|google-analytics|umami|clarity\.ms', re.I)
ICP_RE = re.compile(r'ICP[备证]?|备案号|[京沪粤浙苏鲁闽川渝津冀豫鄂湘皖赣晋陕甘蒙辽吉黑桂琼贵云藏青宁新]ICP|公网安备')
EMBED_RE = re.compile(r'<iframe\b|<video\b[^>]*\bsrc=|<source\b[^>]*\.(mp4|m3u8|flv)|youku|bilibili\.com/video|v\.qq\.com|player\.', re.I)
RESIDUE_RE = re.compile(r'\{\{|\}\}|\{%|lorem|TODO|占位|示例文字|XXX|xxx|undefined|NaN|\[object')
FAKE_SOCIAL_RE = re.compile(r'(微信|微博|WeChat|Weibo|QQ群)[^<]{0,6}</(a|button)>', re.I)
RATING_RE = re.compile(r'AggregateRating|"@type"\s*:\s*"Review"|ratingValue|★★|☆☆|评分\s*[0-9]\.[0-9]')


# ---------------------------------------------------------------- helpers
def short_brand(keyword):
    """'52吃瓜网 - 每日大赛|投稿第一站' → '52吃瓜网'; '黑料吃瓜网998.SU永久有效' → '黑料吃瓜网'; '丝瓜视频' → '丝瓜视频网'."""
    k = keyword.strip()
    k = re.split(r'\s*[-|·｜]\s*|\s+', k)[0]
    m = re.search(r'^(.*?网站?)', k)
    if m and len(m.group(1)) >= 2:
        return m.group(1)
    return k if k.endswith('网') else k + '网'


def brand_of(keyword):
    """Brand at the head of the title: first segment, cut after 网/网站 if any (no trailing 网 added)."""
    k = re.split(r'\s*[-|·｜]\s*|\s+', keyword.strip())[0]
    m = re.search(r'^(.*?网站?)', k)
    return m.group(1) if m and len(m.group(1)) >= 2 else k


def classify(keyword):
    k = keyword.strip()
    if BLOGGER_RE.search(brand_of(k)) and not re.search(r'视频|影视|漫|剧|社|瓜|图', k):
        return '博主'
    for t, rx in TYPE_HINTS:
        if re.search(rx, k, re.I):
            return t
    return '视频'


def redline(keyword, domain=''):
    """List of reasons this keyword/domain must not be built (empty = ok)."""
    out = []
    if MINOR_RE.search(keyword):
        out.append('关键词涉未成年：' + MINOR_RE.search(keyword).group(0))
    if domain and MINOR_PINYIN.search(domain.split('.')[0]):
        out.append('域名疑似涉未成年拼音「%s」，人工确认' % MINOR_PINYIN.search(domain).group(0))
    for w in WORD_RE.findall(keyword):
        out.append('关键词含禁用/敏感词：' + w)
    return out


def check_title(title, brand, short, typ):
    """Return (errors, warnings) for 「品牌 长尾词 - 短品牌网」."""
    E, W = [], []
    if not title.startswith(brand):
        E.append('标题不是以品牌「%s」开头' % brand)
    m = re.fullmatch(re.escape(brand) + r' (\S+) - (\S+)', title)
    if not m:
        E.append('标题格式应为「品牌 长尾词 - 短品牌网」（品牌后一个空格，结尾「 - 」）：' + title)
        return E, W
    tail, end = m.group(1), m.group(2)
    if end != short:
        E.append('标题结尾应为「%s」，实际「%s」' % (short, end))
    acts = ACTIONS.get(typ, ACTIONS['视频'])
    core = {'免费在线观看': '在线观看', '高清在线看': '在线看', '免费在线阅读': '在线阅读', '下拉式阅读': '下拉式',
            '免费在线追': '在线追', '全集在线看': '在线看'}
    if not any(a in tail or core.get(a, a) in tail for a in acts):
        E.append('长尾词缺少%s类动作词（%s）' % (typ, '/'.join(acts)))
    if not tail.endswith(ENDINGS.get(typ, ENDINGS_DEFAULT)):
        E.append('长尾词收尾应为 %s' % '/'.join(ENDINGS.get(typ, ENDINGS_DEFAULT)))
    for w in ('高清', '每日', '合集', '免费', '在线', '全集', '大全'):
        if tail.count(w) > 1:
            E.append('长尾词重复用词「%s」' % w)
    if '官网' in title or '官方' in title:
        E.append('标题不得出现「官网/官方」（冒充官网风险）')
    if re.search(r'[：:]', title):
        E.append('标题不要写成「品牌：一句话」')
    if len(title) > 42:
        W.append('标题 %d 字，超过 42 字' % len(title))
    return E, W


def check_desc(desc, brand):
    E, W = [], []
    n = len(desc)
    if not desc.startswith(brand):
        E.append('描述不是以品牌开头')
    if n < 60 or n > 100:
        E.append('描述 %d 字，应 60~100（建议 62 起）' % n)
    elif n < 62:
        W.append('描述 %d 字，建议 ≥62' % n)
    if re.search(r'[,.!?;:]', re.sub(r'[A-Za-z0-9.]+\.[A-Za-z]{2,}|\d+\.\d+', '', desc)):
        E.append('描述里有半角标点，应用全角')
    for c in CLICHE:
        if c in desc:
            E.append('描述套话「%s」' % c)
    parts = [p for p in re.split(r'[。！？]', desc) if p]
    if len(parts) >= 2:
        a, b = parts[0], ''.join(parts[1:])
        shared = {a[i:i + 2] for i in range(len(a) - 1)} & {b[i:i + 2] for i in range(len(b) - 1)}
        shared = {s for s in shared if re.fullmatch(r'[一-鿿]{2}', s) and s not in brand}
        if shared:
            W.append('描述第二句与第一句重复用词：' + '、'.join(sorted(shared)[:5]))
    else:
        E.append('描述应有两句（收录与整理 + 态度/承诺）')
    return E, W


def visible_text(raw):
    t = re.sub(r'<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->', ' ', raw, flags=re.S | re.I)
    return _html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t))).strip()


def han(s):
    return re.sub(r'[^一-鿿]', '', s)


def grams(text, brand, n=6):
    h = han(text.replace(brand, ''))
    return {h[i:i + n] for i in range(len(h) - n + 1)}


# ---------------------------------------------------------------- plan
def cmd_plan(a):
    rows, out, used = [], [], set()
    for ln in Path(a.keys).read_text(encoding='utf-8-sig').splitlines():
        if ln.strip():
            p = ln.split('\t')
            rows.append((p[0].strip(), (p[1].strip() if len(p) > 1 else '')))
    bad = 0
    for kw, dom in rows:
        typ = classify(kw)
        r = dict(keyword=kw, domain=dom, type=typ, brand=brand_of(kw), short=short_brand(kw), redline=redline(kw, dom),
                 confirm=[])
        if typ == '博主':
            r['confirm'].append('判为博主类：人名/博主名，须负责人确认后再做；不用其本人照片，不写“官方/本人授权”')
        if r['brand'] in used:
            r['confirm'].append('同批品牌重复')
        used.add(r['brand'])
        bad += bool(r['redline'])
        out.append(r)
        flag = ('拒建 ' + '；'.join(r['redline'])) if r['redline'] else ('待确认 ' + '；'.join(r['confirm']) if r['confirm'] else 'OK')
        print('%-24s %-18s %-4s 品牌=%s 短品牌=%s  %s' % (kw[:24], dom, typ, r['brand'], r['short'], flag))
    print('共 %d 词；拒建 %d；博主待确认 %d' % (len(out), bad, sum(1 for r in out if r['type'] == '博主')))
    if a.json:
        Path(a.json).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


# ---------------------------------------------------------------- gate
def first(rx, s, flags=re.S | re.I):
    m = re.search(rx, s, flags)
    return _html.unescape(m.group(1)).strip() if m else ''


def check_page(site_dir, stage, year, keyword=None, typ=None):
    host = site_dir.name
    root = host[4:] if host.startswith('www.') else host
    raw = (site_dir / 'index.html').read_text(encoding='utf-8')
    E, W = [], []
    title = first(r'<title>(.*?)</title>', raw)
    desc = first(r'<meta\s+name="description"\s+content="([^"]*)"', raw)
    h1s = [visible_text(x) for x in re.findall(r'<h1\b[^>]*>(.*?)</h1>', raw, re.S | re.I)]
    brand = keyword and brand_of(keyword) or re.split(r'\s', title)[0]
    typ = typ or (classify(keyword) if keyword else classify(brand))
    short = short_brand(keyword or brand)
    e, w = check_title(title, brand, short, typ)
    E += e
    W += w
    e, w = check_desc(desc, brand)
    E += e
    W += w
    if len(h1s) != 1:
        E.append('H1 有 %d 个，应 1 个' % len(h1s))
    elif h1s[0] != title:
        E.append('H1「%s」与标题不一致' % h1s[0])
    text = visible_text(raw)
    alts = ' '.join(re.findall(r'\balt="([^"]*)"', raw))
    scan_txt = ' '.join([title, desc, text, alts])
    for w_ in sorted(set(WORD_RE.findall(scan_txt.replace(brand, '')))):
        E.append('禁用/敏感词「%s」' % w_)
    for w_ in CROSS.get(typ, []):
        if w_ in text:
            E.append('%s站出现别的类型的词「%s」' % (typ, w_))
    if ICP_RE.search(raw):
        E.append('出现备案号/备案字样（不放备案号）')
    if stage == 'bare':
        if STATS_RE.search(raw):
            E.append('裸站阶段不得挂统计代码')
        for f in ('robots.txt', 'sitemap.xml'):
            if (site_dir / f).exists():
                E.append('裸站阶段不放 %s（应 404）' % f)
    if EMBED_RE.search(raw):
        E.append('出现真实视频嵌入（iframe/video src/播放器外链）')
    if RESIDUE_RE.search(raw):
        E.append('模板残留：' + RESIDUE_RE.search(raw).group(0))
    for href in re.findall(r'\b(?:href|src)="(https?://[^"]+)"', raw):
        h = re.sub(r'^https?://', '', href).split('/')[0].lower()
        if h not in (root, 'www.' + root):
            E.append('外链残留 ' + href[:80])
    imgs = re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', raw, re.I)
    if len(imgs) < 15:
        E.append('图片 %d 张，少于 15' % len(imgs))
    if not 30 <= len(imgs) <= 60:
        W.append('图卡 %d 张（建议 30~48）' % len(imgs))
    for s in imgs + re.findall(r'<script\b[^>]*\bsrc="([^"]+)"', raw, re.I) + re.findall(r'<link\b[^>]*\bhref="([^"]+\.css)"', raw, re.I):
        if not s.startswith(('http', 'data:', '//')) and not (site_dir / s.lstrip('/').split('?')[0]).is_file():
            E.append('资源不存在 ' + s)
    if typ in VIDEO_TYPES and not re.search(r'data-player|class="[^"]*\bplayer\b', raw):
        E.append('视频类缺少播放器版块（data-player 或 class="player"）')
    mail = 'hello@' + root
    if mail not in raw:
        E.append('页尾缺少联系邮箱 ' + mail)
    for m in set(re.findall(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+', raw)) - {mail}:
        E.append('多余邮箱 ' + m)
    if FAKE_SOCIAL_RE.search(raw):
        E.append('假「微信/微博」按钮')
    if re.search(r'All rights reserved', raw, re.I):
        E.append('英文 All rights reserved')
    if '免责声明' in text:
        E.append('不加免责声明')
    cy = re.findall(r'©\s*(\d{4})', text)
    if not cy:
        E.append('页尾缺少「© 年份 品牌网 版权所有」')
    elif any(y != str(year) for y in cy):
        E.append('版权年份 %s 不是当年 %s（年份不随机）' % (','.join(cy), year))
    if not re.search(r'©\s*\d{4}\s*%s\s*版权所有' % re.escape(short), text):
        W.append('版权行建议写成「© %s %s 版权所有」' % (year, short))
    if RATING_RE.search(raw):
        E.append('出现评分/Review 结构化数据或星级（好评区只写编辑点评，不编用户评分）')
    for d in re.findall(r'(20\d\d)[-/年.](\d{1,2})[-/月.](\d{1,2})', text):
        try:
            if _dt.date(int(d[0]), int(d[1]), int(d[2])) > _dt.date.today():
                E.append('出现未来日期 %s-%s-%s' % d)
        except ValueError:
            pass
    if re.search(r'(\d+)\s*([期集话章])[^<]{0,12}?\1\s*\2', text):
        W.append('卡片上期数/集数写了两遍')
    for c in CLICHE:
        if c in text:
            W.append('套话「%s」' % c)
    if '官网' in text:
        n = text.count('官网')
        (E if n > 2 else W).append('正文出现「官网」%d 次（不要满屏官网）' % n)
    hb = han(text)
    dens = text.count(brand) * len(han(brand)) / max(1, len(hb)) * 100
    if dens > 5.5:
        W.append('品牌词密度 %.1f%% > 5.5%%' % dens)
    elif dens < 2:
        W.append('品牌词密度 %.1f%% < 2%%' % dens)
    if not 5 <= len(re.findall(r'<section\b', raw, re.I)) or not re.search(r'常见问题', text):
        W.append('版块偏少或缺常见问题')
    return dict(host=host, title=title, brand=brand, type=typ, images=len(imgs), density=round(dens, 2),
                errors=E, warnings=W, text=text)


def dup_rate(a, b, brand_a, brand_b):
    ga, gb = grams(a, brand_a), grams(b, brand_b)
    return len(ga & gb) / max(1, len(ga))


def cmd_gate(a):
    year = a.year or _dt.date.today().year
    kws = {}
    if a.plan:
        for r in json.loads(Path(a.plan).read_text(encoding='utf-8')):
            for h in (r['domain'], 'www.' + r['domain']):
                kws[h] = (r['keyword'], r['type'])
    sites = sorted(p.parent for p in Path(a.pages).glob('*/index.html'))
    res = []
    for s in sites:
        kw, typ = kws.get(s.name, (None, None))
        res.append(check_page(s, a.stage, year, kw, typ))
    online = []
    for d in a.online_dir or []:
        for p in Path(d).glob('*/index.html'):
            raw = p.read_text(encoding='utf-8')
            online.append((p.parent.name, visible_text(raw), re.split(r'\s', first(r'<title>(.*?)</title>', raw))[0]))
    pool = [(r['host'], r['text'], r['brand']) for r in res] + online
    for r in res:
        worst = (0, '')
        for h, t, b in pool:
            if h == r['host']:
                continue
            v = dup_rate(r['text'], t, r['brand'], b)
            if v > worst[0]:
                worst = (v, h)
        r['dup_max'] = round(worst[0] * 100, 1)
        r['dup_with'] = worst[1]
        if worst[0] >= 0.20:
            r['errors'].append('与 %s 文字 6 字片段重复率 %.1f%% ≥ 20%%' % (worst[1], worst[0] * 100))
    titles = Counter(r['title'] for r in res)
    for r in res:
        if titles[r['title']] > 1:
            r['errors'].append('标题与同批其他站相同')
    bad = 0
    for r in res:
        bad += bool(r['errors'])
        print('%s %-26s %s 图%d 密度%.1f%% 重复%.1f%%(%s)' % ('OK  ' if not r['errors'] else 'FAIL', r['host'], r['type'],
                                                       r['images'], r['density'], r['dup_max'], r['dup_with'] or '-'))
        for e in r['errors']:
            print('   ✗ ' + e)
        for w in r['warnings']:
            print('   · ' + w)
    print('通过 %d / %d（阶段：%s）' % (len(res) - bad, len(res), a.stage))
    if a.json:
        Path(a.json).write_text(json.dumps([{k: v for k, v in r.items() if k != 'text'} for r in res], ensure_ascii=False,
                                           indent=1), encoding='utf-8')
    return 1 if bad or not res else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('plan')
    p.add_argument('--keys', required=True)
    p.add_argument('--json')
    g = sub.add_parser('gate')
    g.add_argument('--pages', required=True)
    g.add_argument('--stage', choices=['bare', 'full'], default='bare', help='bare=裸站（无统计/robots/sitemap）')
    g.add_argument('--plan', help='plan 输出的 json（给出关键词与类型；不给时从标题推断）')
    g.add_argument('--online-dir', nargs='*', help='已上线站点目录（子目录/index.html），参与重复率比对')
    g.add_argument('--year', type=int)
    g.add_argument('--json')
    a = ap.parse_args()
    sys.exit(cmd_plan(a) if a.cmd == 'plan' else cmd_gate(a))


if __name__ == '__main__':
    main()
