# -*- coding: utf-8 -*-
"""Copy rules: leak blacklist, positioning, genre tags, FAQ banks, watch-notes and long-tail keywords.

All generated text is deterministic per (domain, item) so reruns are idempotent, but differs between sites.
Nothing here claims official/licensed/theatrical sources: the sites carry original write-ups.
"""
import hashlib
import random
import re

# ------------------------------------------------------------------ leak blacklist
# Text that belongs to image prompts, generation self-checks or writing instructions must never reach a page.
LEAK_PATTERNS = [
    r'是一张[^。，,]{0,12}(封面|图|照片|海报|人像)', r'这张(图|图片|封面|照片)', r'成年女性', r'成年男性', r'年满\s*18',
    r'画面(上|中|里)?(没有|无)(任何)?(字幕|文字|台标|水印|logo|LOGO)', r'(没有|无)(台标|水印)', r'(台标|水印|字幕)(已|都)?(去除|去掉|擦除|移除|抹掉)', r'(人物|人脸|面部)(一致|不一致)', r'不是同一张脸', r'同一张脸',
    r'另外[一二三四五六七八九十\d]+张', r'(上|下)一张图', r'第[一二三四五\d]+张图', r'(生成|生图)(提示词|参数|要求)', r'提示词', r'负面提示',
    r'\bprompt\b', r'\bnegative\b', r'masterpiece', r'best quality', r'\b8k\b', r'\b4k uhd\b', r'\bultra[- ]?detailed\b',
    r'\bseed\s*[:=]', r'\bcfg\b', r'\bsteps\s*[:=]', r'stable diffusion', r'midjourney', r'\bsdxl\b', r'\blora\b',
    r'自检', r'需要写清楚', r'避免空泛口号', r'本地抽检', r'测试导览', r'样例站', r'编号备忘', r'只作关键词字段出现',
    r'不解释品牌字面', r'(请|需)(补充|替换)', r'待运营者替换', r'TODO', r'FIXME', r'lorem', r'占位', r'演示数据', r'测试数据',
    r'AI\s*(助手|模型)', r'作为(一个)?(AI|人工智能)', r'以下是', r'根据你的要求', r'好的[，,]', r'字数(要求|不少于)',
]
LEAK_RE = re.compile('|'.join('(?:%s)' % p for p in LEAK_PATTERNS), re.I)
# claims we never make about the content
FALSE_CLAIMS_RE = re.compile(r'(正版|官方授权|院线原片|蓝光原盘|独家首播|官方正版|实拍原片|全网首发)')


# worn-out plot devices that were stamped across many sites by the old fill-in-the-name story banks: never again
STALE_TROPES = ['匿名电话', '十年前的秘密', '准备了一整晚的告白', '外婆唱片店', '外婆的老唱片店']
STALE_RE = re.compile('|'.join(re.escape(x) for x in STALE_TROPES))
# late-night / private / suggestive wording that makes a video site read as adult content (operator feedback 2026-12-16).
# Words inside the site's own keyword line (e.g. a brand like 「午夜视频」「私人影视」) are the operator's and are exempt.
SUGGESTIVE = ['深夜', '午夜', '半夜', '夜色', '私密', '私人', '私藏', '私房', '暧昧', '撩', '偷拍', '裸', '成人', '情色', '色情',
              '诱惑', '性感', '约炮', '激情', '寂寞', '福利']
# word-boundary guards for innocent compounds: 角色情绪 / 表情色彩 / 长大成人、成人礼 / 福利院
_GUARD = {'色情': '(?<!角)色情(?!绪)', '情色': '(?<![表神])情色(?![彩调])', '成人': '(?<!长大)成人(?!礼)', '福利': '福利(?!院)'}
SUGGESTIVE_RE = re.compile('|'.join(_GUARD.get(w, w) for w in SUGGESTIVE))
# clumsy stacked keywords in titles/H1/keywords: 「免费观看在线观看」「在线视频在线观看」「下载在线观看」「在线观看在线观看」
AWKWARD_RE = re.compile(r'(免费观看|在线视频|视频下载|下载|在线观看|在线看|在线)(在线观看|在线看|免费观看)')


def core_name(name):
    """Brand without the action words some keyword names carry (「91爱视频免费观看」→「91爱视频」,
    「蜜桃在线视频」→「蜜桃视频」, 「gay小蓝视频下载」→「gay小蓝视频」), for building phrases such as 「…在线看」."""
    n = name.strip()
    for suf in ('免费观看', '在线观看', '在线看', '下载'):
        if n.endswith(suf) and len(n) > len(suf) + 1:
            n = n[:-len(suf)]
    return n.replace('在线视频', '视频')


def awkward(text):
    """List of clumsy keyword stacks (see AWKWARD_RE) found in text."""
    return [m.group(0) for m in AWKWARD_RE.finditer(text or '')]


def scan(text, brand=()):
    """Return list of (match, context) for leaked prompt/instruction text, unsupported claims, stale tropes and
    suggestive wording; strings in `brand` (the site's own keyword line / name) are masked before the scan."""
    out = []
    for b in sorted((x for x in brand if x), key=len, reverse=True):
        text = (text or '').replace(b, '\u3000' * len(b))
    for rx in (LEAK_RE, FALSE_CLAIMS_RE, STALE_RE, SUGGESTIVE_RE):
        for m in rx.finditer(text or ''):
            s = max(0, m.start() - 12)
            out.append((m.group(0), (text[s:m.end() + 12]).replace('\n', ' ')))
    return out


# ------------------------------------------------------------------ positioning & genre tags
POSITIONING = {
    'cinema': ('院线大片', '电影'),
    'series': ('日韩欧美剧', '电视剧'),
    'short': ('短剧', '短剧'),
    'anime': ('动漫', '漫画'),
    'vlog': ('Vlog', 'vlog'),
}
DEFAULT_POSITIONING = {'video': 'cinema', 'drama': 'short', 'comic': 'anime'}

# genre -> trigger words (matched against title/summary/body/tags/channel)
GENRES = {
    'cinema': {'动作冒险': '动作 追逐 打斗 冒险 爆破 营救 逃亡 特工 枪战', '悬疑犯罪': '悬疑 案件 凶手 侦探 警方 真相 线索 罪 谜',
               '科幻奇幻': '科幻 未来 星际 时空 异能 奇幻 机器 末日 外星', '爱情剧情': '爱情 恋人 重逢 告白 婚礼 心动 分手 雨夜 相遇',
               '喜剧': '喜剧 搞笑 爆笑 乌龙 荒诞 欢乐 误会', '战争历史': '战争 历史 王朝 将军 年代 革命 战场',
               '家庭温情': '家庭 父亲 母亲 亲情 回家 成长 孩子 外婆 老屋'},
    'series': {'日韩热剧': '韩剧 日剧 首尔 东京 釜山 大阪 财阀 社长 前辈', '欧美剧集': '美剧 英剧 纽约 伦敦 巴黎 律所 庄园 小镇',
               '都市情感': '都市 白领 公寓 恋爱 职场 合租 地铁 写字楼', '悬疑犯罪': '悬疑 案件 凶手 侦探 警方 真相 线索 罪',
               '古装历史': '古装 王府 宫廷 江湖 皇帝 公主 将军 侠', '青春校园': '校园 同桌 毕业 社团 高中 大学 青春 学长'},
    'short': {'都市逆袭': '逆袭 打脸 重生 翻身 崛起 赘婿 保安 外卖', '甜宠恋爱': '甜宠 恋爱 心动 宠 告白 约会 暗恋 婚约',
              '豪门恩怨': '豪门 继承 家族 总裁 千金 联姻 遗产', '古装穿越': '穿越 古代 王爷 宫 侯府 庶女 嫡女',
              '悬疑反转': '悬疑 反转 真相 秘密 失踪 局 骗', '职场商战': '职场 公司 项目 上市 谈判 竞标 老板 实习'},
    'anime': {'热血战斗': '战斗 热血 对决 修炼 剑 力量 觉醒 怪物', '恋爱日常': '恋爱 日常 同居 约会 心动 便当',
              '奇幻冒险': '奇幻 冒险 魔法 异世界 王国 龙 精灵 旅途', '校园青春': '校园 社团 同学 学园 青春 考试 毕业',
              '悬疑推理': '推理 悬疑 侦探 案件 密室 谜', '治愈系': '治愈 温柔 猫 咖啡 小镇 晨光 夏天 海边'},
    'vlog': {'城市漫游': '城市 街道 夜景 地铁 天台 河岸 漫游', '旅行记录': '旅行 出发 海边 山 古镇 航班 民宿',
             '生活日常': '日常 晨读 书房 早餐 散步 窗边 周末', '美食探店': '美食 探店 咖啡 甜品 夜市 小吃',
             '时尚穿搭': '穿搭 时尚 造型 妆容 搭配 街拍', '人像写真': '人像 写真 光影 肖像 侧脸 逆光'},
}
GENERIC_TAGS = {'人像', '站内精选', '精选', '推荐', '热门', '最新', '高清', '视频', '图片', '美女'}

LONGTAIL = {
    'cinema': ['{g}电影推荐', '好看的{g}电影', '{g}电影高清在线看'],
    'series': ['{g}推荐', '好看的{g}', '{g}全集在线看'],
    'short': ['{g}短剧推荐', '{g}短剧全集', '好看的{g}短剧'],
    'anime': ['{g}漫画推荐', '好看的{g}漫画', '{g}漫画在线看'],
    'vlog': ['{g}vlog推荐', '{g}视频合集', '{g}vlog在线看'],
}


def rng(*parts):
    return random.Random(int(hashlib.sha1('|'.join(str(p) for p in parts).encode('utf-8')).hexdigest()[:12], 16))


def genre_scores(item, positioning):
    text = ' '.join([item.get('title', ''), item.get('summary', ''), item.get('body', ''), item.get('channel', ''),
                     ' '.join(item.get('tags') or [])])
    out = {}
    for g, words in GENRES[positioning].items():
        s = sum(text.count(w) for w in words.split()) + (5 if g in (item.get('tags') or []) or g in (item.get('genres') or []) else 0)
        out[g] = s
    return out


def assign_genres(items, positioning, domain, lo=3, hi=5, per_tag=4, forced=None):
    """Pick 3-5 genre tags for the site and give every item 1-2 of them, each tag ending with >= per_tag items.

    Explicit item['genres'] from content.json always win. Otherwise the best-matching genres by text are used and,
    where the text is silent, items are spread so that every chosen tag has a real list page.
    """
    names = list(GENRES[positioning])
    sc = [genre_scores(it, positioning) for it in items]
    total = {g: sum(s[g] for s in sc) for g in names}
    r = rng(domain, 'genres')
    order = sorted(names, key=lambda g: (-total[g], r.random()))
    k = max(lo, min(hi, len(items) // per_tag, len([g for g in names if total[g] > 0]) or lo))
    chosen = list(forced)[:hi] if forced and len(forced) >= lo else order[:k]
    assign = [[] for _ in items]
    for i, it in enumerate(items):
        exp = [g for g in (it.get('genres') or []) if g in chosen]
        if exp:
            assign[i] = exp[:2]
            continue
        best = sorted(chosen, key=lambda g: (-sc[i][g], r.random()))
        assign[i] = [best[0]]
        if sc[i][best[1]] > 0:
            assign[i].append(best[1])
    for g in chosen:  # top up thin tags with the items that match them best
        have = [i for i in range(len(items)) if g in assign[i]]
        if len(have) >= per_tag:
            continue
        cand = sorted((i for i in range(len(items)) if g not in assign[i] and len(assign[i]) < 2),
                      key=lambda i: (-sc[i][g], r.random()))
        for i in cand[:per_tag - len(have)]:
            assign[i].append(g)
    for i in range(len(items)):
        if not assign[i]:
            assign[i] = [chosen[i % len(chosen)]]
    return chosen, assign


def keywords(fields, genres, positioning, domain, n=10):
    r = rng(domain, 'kw')
    pats = LONGTAIL[positioning]
    out = []
    for f in fields:
        out.append(f)
    for g in genres:
        out.append(r.choice(pats).format(g=g))
    noun = POSITIONING[positioning][1]
    base = core_name(fields[0])
    out += ['%s在线看' % base, '%s%s推荐' % (base, noun if noun not in base else '')]
    seen, res = set(), []
    for k in out:
        k = k.strip()
        if k and k not in seen:
            seen.add(k)
            res.append(k)
    return res[:n]


# ------------------------------------------------------------------ FAQ banks
def _fmt(s, v):
    return s.format(**v)


FAQ_BANK = {
    'form': {
        'video': [('{name}的影片是什么形式？', '每部作品配一段约{dur}秒的竖横屏短片和一张封面，页面上的剧情梗概、看点和观看说明由本站撰写，画面与故事为虚构创作。'),
                  ('{name}收录的是完整电影吗？', '不是。这里每部作品是一段约{dur}秒的片段式短片，配本站原创的剧情介绍与看点解读，内容为虚构创作，并非影院上映的完整影片。')],
        'drama': [('{name}的短剧怎么看？', '每部短剧分为{eps}集，每集是一段约{dur}秒的短片，配本站撰写的分集剧情，人物与故事均为虚构创作。'),
                  ('{name}的短剧一集有多长？', '每集约{dur}秒，一部共{eps}集，可以在详情页按集切换；剧情说明由本站撰写，故事为虚构创作。')],
        'comic': [('{name}的漫画怎么阅读？', '每部作品分为{eps}话，每话几页插画，配本站撰写的章节导读；故事与画面为原创虚构内容。'),
                  ('{name}的漫画是连载原作吗？', '不是既有漫画的原章节。每部作品由本站原创的插画与章节导读组成，故事为虚构创作，共{eps}话。')],
    },
    'find': [('怎样在{name}找到想看的{noun}？', '首页按频道整理了{chans}，另有{genres}等题材专题；也可以从内容索引页一次浏览全部 {n} 部作品。'),
             ('{name}有哪些题材分类？', '目前设有{genres}几个题材专题，以及{chans}等频道，每个专题页都列出了对应作品。'),
             ('想找{g0}类的作品该看哪里？', '打开「{g0}」专题页即可看到全部相关作品，详情页底部的标签也会跳到对应专题。')],
    'device_comic': [('手机上能直接阅读吗？', '可以。页面针对手机和电脑分别排版，手机竖屏下插画铺满屏幕宽度，无需安装任何应用。'),
                     ('需要注册账号才能读吗？', '不需要。{name}的漫画都在网页上直接阅读，没有会员和登录，把作品页加入收藏即可随时回来。'),
                     ('电脑和手机读到的内容一样吗？', '一样。同一个网址在电脑和手机上都能打开，只是排版会按屏幕宽度自动调整。')],
    'device': [('手机上能直接观看吗？', '可以。页面针对手机和电脑分别排版，播放器支持全屏和拖动进度，无需安装任何应用。'),
               ('需要下载客户端或注册账号吗？', '不需要。{name}所有内容都在网页上直接浏览和播放，不提供下载安装包，也没有会员和登录。'),
               ('电脑和手机看的内容一样吗？', '一样。同一个网址在电脑和手机上都能打开，只是排版会按屏幕宽度自动调整。')],
    'quality': [('播放卡顿怎么办？', '视频启用了边下边播，拖动进度条时只加载需要的片段；如果网络较慢，可以先暂停几秒再继续，封面图会先行显示。'),
                ('视频清晰度如何？', '短片为 H.264 编码的高清 MP4，大多数手机和浏览器都能直接播放，流量消耗不大。'),
                ('看视频费流量吗？', '每段短片约{dur}秒，体积较小；播放器只预加载基本信息，点开播放才开始下载画面。')],
    'update': [('{name}多久更新一次？', '编辑会按频道陆续补充新作品，新内容会出现在首页和对应频道的最前面，页面也会标注发布日期。'),
               ('怎样知道有新作品上线？', '首页的最新内容区和各频道页按发布时间排序，作品页会写明发布日期；也可以收藏内容索引页随时查看。')],
    'feedback': [('发现内容有误怎么反馈？', '可以发送邮件到 {email}，写明页面地址和问题，编辑核实后会修改。'),
                 ('可以给{name}投稿或提建议吗？', '欢迎来信 {email}，题材建议和页面问题都会由编辑查看。')],
    'continue': [('看完一部还能看什么？', '每个作品页下方都有相关推荐和上下篇导航，同题材的作品也可以从专题标签继续浏览。'),
                 ('怎么接着上次看的地方看？', '作品页有上下篇和分集/分话导航，收藏作品页地址后可以直接回到对应位置。')],
}
FAQ_ORDER = ['find', 'device', 'quality', 'update', 'feedback', 'continue']


def faq(site):
    """5-7 site-specific Q&A. 'form' (what the content is) is always first and always truthful."""
    r = rng(site['domain'], 'faq')
    v = dict(name=site['name'], noun=POSITIONING[site['positioning']][1], chans='、'.join(site['chan_names'][:4]),
             genres='、'.join(site['genres']), g0=site['genres'][0], n=site['n'], email=site['email'],
             dur=site['dur'], eps=site['eps'])
    qa = [r.choice(FAQ_BANK['form'][site['type']])]
    pool = [d for d in FAQ_ORDER if not (d == 'quality' and site['type'] == 'comic')]
    r.shuffle(pool)
    n = r.randint(5, 7) - 1
    for d in pool[:n]:
        qa.append(r.choice(FAQ_BANK['device_comic' if d == 'device' and site['type'] == 'comic' else d]))
    return [(_fmt(q, v), _fmt(a, v)) for q, a in qa]


# ------------------------------------------------------------------ per-item watch notes (varied)
HL_OPEN = ['看点在于{a}。', '这部作品最值得留意的是{a}。', '如果只看一处，建议留意{a}。', '{a}，是这部作品的主要看点。']
HL_ASPECT = {
    'cinema': ['节奏紧凑的段落推进', '人物关系的层层揭开', '镜头调度带来的临场感', '结尾处的情绪落点', '光影和色调的统一'],
    'series': ['人物之间的对手戏', '每段剧情的悬念钩子', '生活细节的真实质感', '配角线索的补充', '情绪的慢热铺垫'],
    'short': ['开场几秒的强冲突', '反转出现的时机', '人物动机的转变', '台词感很强的画面停顿', '每集结尾留下的悬念'],
    'anime': ['分镜的节奏感', '角色表情的细腻变化', '世界观的逐步展开', '跨页大图的冲击力', '章节结尾的伏笔'],
    'vlog': ['镜头里的日常氛围', '光线变化带来的情绪', '城市空间的层次', '节奏舒缓的剪辑', '细节特写'],
}
HL_GENRE = ['作为{g}题材，它没有铺太多背景，而是直接把人物放进冲突里。', '放在{g}作品里看，它的处理更克制，靠细节推进情绪。',
            '{g}的观众会熟悉这种节奏：先抛出问题，再一点点给出答案。', '同为{g}题材，这部的特点是画面信息量大，适合暂停细看。']
PLAY_NOTES = ['播放器支持全屏和拖动进度，{dur}秒的片段一般一两秒即可开始播放。', '画面为 {res} 高清 H.264 编码，手机和电脑浏览器都能直接播放。',
              '如果网络较慢，封面会先显示，点开播放后再按需加载画面。', '片段时长约{dur}秒，适合在通勤或休息间隙观看。']
READ_NOTES = ['插画按阅读顺序排列，手机竖屏下单页铺满宽度，电脑端两侧留白方便专注阅读。', '每话末尾都有上一话、下一话的跳转，可以连续阅读。',
              '图片做了压缩和懒加载，翻页时只加载当前附近的页面。']
HEADS = {
    'plot': ['剧情梗概', '故事简介', '内容简介', '剧情介绍'],
    'hl': ['看点解读', '看点拆解', '编辑点评', '值得一看的地方'],
    'play': ['画质与播放说明', '观看说明', '播放提示', '观看指南'],
    'read': ['阅读说明', '阅读提示', '翻页与阅读', '阅读指南'],
}


WORK_NOUN = {'cinema': '电影短片', 'series': '剧集短片', 'short': '短剧', 'anime': '动画短片', 'vlog': 'Vlog 短片'}


def work_noun(site):
    """What one work is, in words a searcher uses: 电影短片 / 剧集短片 / 短剧 / 动画短片 / 漫画."""
    if site['type'] == 'comic':
        return '漫画'
    if site['type'] == 'drama':
        return '短剧'
    return WORK_NOUN.get(site['positioning'], '短片')


def lead(site, it):
    """「黄金 100 字」 opening of a work page: who/what first (work title + channel + genre + kind),
    then one line of the story, then what this page gives. The work title is always in the first sentence.
    Hand-written copy (it['hl'] present, summary containing 《title》) is used as is: a shared sentence frame
    around it would repeat on every page of every site (dup_check flags it)."""
    if it.get('hl') and '《%s》' % it['title'] in (it.get('summary') or ''):
        return it['summary'].strip()
    g = (it.get('genres') or site['genres'] or [''])[0]
    first = re.split(r'(?<=[。！？])', (it.get('summary') or '').strip())[0].strip()
    s = '《%s》是%s「%s」频道的一部%s%s。' % (it['title'], site['name'], it['channel'], g, work_noun(site))
    if first:
        s += first if first.endswith(('。', '！', '？')) else first + '。'
    return s + '本页整理了%s的剧情简介、看点解读和%s说明。' % (it['title'], '阅读' if site['type'] == 'comic' else '画质与播放')


def item_heads(site, it, plot_head, notes):
    """Give the plot heading and the watch/read heading the work title (each H2 answers one search intent:
    讲了什么 / 看点 / 怎么看); the 看点 heading stays plain so the title is not stamped on every H2."""
    T = '《%s》' % it['title']
    ways = set(HEADS['play'] + HEADS['read'])
    return T + plot_head, [((T + h) if h in ways else h, ps) for h, ps in notes]


def item_notes(site, it):
    """Return list of (heading, [paragraphs]) for an item, with order and wording varying per item."""
    r = rng(site['domain'], it['id'], 'notes')
    pos = site['positioning']
    if it.get('hl') and it.get('tip'):  # hand-written per work: no bank sentences that recur across pages and sites
        secs = [(r.choice(HEADS['hl']), list(it['hl'])), (r.choice(HEADS['read' if site['type'] == 'comic' else 'play']), [it['tip']])]
        if r.random() < 0.5:
            secs.reverse()
        return r.choice(HEADS['plot']), secs
    asp = r.sample(HL_ASPECT[pos], 2)
    hl = [r.choice(HL_OPEN).format(a=asp[0]) + '其次是' + asp[1] + '。',
          r.choice(HL_GENRE).format(g=(it.get('genres') or site['genres'])[0])]
    if site['type'] == 'comic':
        play = r.sample(READ_NOTES, 2)
    else:
        v = dict(dur=int(round(it.get('dur') or site['dur'])), res=it.get('res') or '720p')
        play = [p.format(**v) for p in r.sample(PLAY_NOTES, 2)]
    secs = [(r.choice(HEADS['hl']), hl), (r.choice(HEADS['read' if site['type'] == 'comic' else 'play']), play)]
    if r.random() < 0.5:
        secs.reverse()
    return r.choice(HEADS['plot']), secs


# ------------------------------------------------------------------ home-page guide (by category, not one shared block)
GUIDE_TITLE = {'video': '观看说明', 'anime': '追番与观看说明', 'drama': '短剧观看说明', 'comic': '漫画阅读说明'}
GUIDE_BANK = {
    'video': [('打开作品页就能播放吗？', '可以。点击封面进入作品页，播放器在页面主栏，点一下即开始播放，支持全屏和拖动进度。'),
              ('手机上怎么看更顺畅？', '手机浏览器直接打开即可，横屏后点全屏画面更大；播放器在点击后才加载画面，不会提前消耗流量。'),
              ('画面清晰度如何？', '短片为高清 H.264 编码，电脑和手机浏览器都能直接播放；网络较慢时会先显示封面。'),
              ('一部作品有多长？', '每部作品是一段约{dur}秒的原创短片，页面同时附剧情简介与看点，适合在休息间隙看完。'),
              ('看完怎么接着看下一部？', '播放器下方有上一部、下一部和同题材推荐，也可以从频道或题材专题继续挑选。')],
    'anime': [('怎么追{name}的更新？', '新作品按真实发布日期上线，首页的最新内容和「最近更新」页按时间排列，收藏后回来就能看到新内容。'),
              ('作品怎么播放？', '进入作品页点播放即可，支持全屏和拖动进度；每部约{dur}秒，配本站撰写的剧情介绍。'),
              ('手机能追吗？', '可以，手机浏览器直接打开即可播放，横屏全屏观看效果更好，无需安装应用。'),
              ('看完一部接着看什么？', '作品页下方有上一部、下一部和同题材推荐，按题材专题也能一口气连着看。')],
    'drama': [('短剧怎么选集？', '每部短剧共{eps}集，作品页下方列出全部分集，点集数即可切换，每集约{dur}秒。'),
              ('能一集接一集连着看吗？', '每一集页面都有上一集、下一集按钮，看完直接点下一集即可连播，不用回到列表。'),
              ('手机竖屏看方便吗？', '短剧页面针对手机排版，播放器宽度撑满屏幕，点全屏后可横屏观看。'),
              ('从哪一集开始看？', '建议从第 1 集看起；作品页的分集剧情可以帮你快速了解前情，再挑感兴趣的一集。')],
    'drama1': [('一部短剧有多长？', '每部短剧是一段约{dur}秒的原创短片，配本站撰写的剧情简介，几分钟就能看完好几部。'),
               ('能一部接一部连着看吗？', '播放器下方有上一部、下一部和同题材推荐，看完直接点下一部即可。'),
               ('手机竖屏看方便吗？', '页面针对手机排版，播放器宽度撑满屏幕，点全屏后可横屏观看。'),
               ('怎样找同类型的短剧？', '作品页的题材标签和首页的题材专题都按类型整理，点进去即可看到同类作品。')],
    'comic': [('漫画怎么阅读？', '进入作品页后在目录里选择章节，每部共{eps}话，每话配插画与章节导读，从第 1 话开始读即可。'),
              ('怎样连续阅读下一话？', '每一话页面底部都有上一话、下一话，读完直接点下一话，不用返回目录。'),
              ('手机上阅读体验如何？', '手机竖屏下插画铺满屏幕宽度，电脑端两侧留白便于专注阅读；图片按需加载，翻页更快。'),
              ('怎么把喜欢的漫画放进书架？', '本站无需注册，把作品页加入浏览器收藏或书签就相当于放进书架，下次可直接回到目录继续读。')],
}


def guide_category(site):
    """comic / drama / anime / video, from the site type and what its name and title line promise."""
    if site['type'] == 'comic':
        return 'comic'
    text = site['name'] + site.get('line', '')
    if site['type'] == 'drama' or '短剧' in text:
        return 'drama'
    if '动漫' in text or '番' in text:
        return 'anime'
    return 'video'


def guide(site):
    """(title, 3 Q&A) for the home-page guide block, worded for the site's category only."""
    cat = guide_category(site)
    bank = GUIDE_BANK['drama1' if cat == 'drama' and site['type'] != 'drama' else cat]
    r = rng(site['domain'], 'guide')
    v = dict(name=site['name'], dur=site['dur'], eps=site['eps'])
    return GUIDE_TITLE[cat], [(q.format(**v), a.format(**v)) for q, a in r.sample(bank, 3)]
