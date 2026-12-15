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


def scan(text):
    """Return list of (match, context) for leaked prompt/instruction text and unsupported claims."""
    out = []
    for rx in (LEAK_RE, FALSE_CLAIMS_RE):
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
    out += ['%s%s在线看' % (fields[0], ''), '%s%s推荐' % (fields[0], noun if noun not in fields[0] else '')]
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
        qa.append(r.choice(FAQ_BANK[d]))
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
}


def item_notes(site, it):
    """Return list of (heading, [paragraphs]) for an item, with order and wording varying per item."""
    r = rng(site['domain'], it['id'], 'notes')
    pos = site['positioning']
    asp = r.sample(HL_ASPECT[pos], 2)
    hl = [r.choice(HL_OPEN).format(a=asp[0]) + '其次是' + asp[1] + '。',
          r.choice(HL_GENRE).format(g=(it.get('genres') or site['genres'])[0])]
    if site['type'] == 'comic':
        play = r.sample(READ_NOTES, 2)
    else:
        v = dict(dur=int(round(it.get('dur') or site['dur'])), res=it.get('res') or '720p')
        play = [p.format(**v) for p in r.sample(PLAY_NOTES, 2)]
    secs = [(r.choice(HEADS['hl']), hl), (r.choice(HEADS['play']), play)]
    if r.random() < 0.5:
        secs.reverse()
    return r.choice(HEADS['plot']), secs
