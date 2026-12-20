// 内容加厚(12-12 用户:「站点内容再丰富一些,多加文字描述、板块内容、对应的图文介绍,必须有关于关键词的内容」;只用于以后的新站)
// 四块:①品牌介绍长文(about)②图文介绍(showcase)③每个带图版块多一段说明(leadExtra)④使用指南(guide)
// 全部按类型取词 + 碎片组合,同类站不会一字不差;品牌词用短品牌 sb,控制出现次数(防品牌密度超)
'use strict';
const R = require('./render');
const SP = require('./shellparts');
const TS = require('./title_style');
const { pick, pickN } = require('./config');
const esc = R.esc, imed = R.imed;

const T = {
  视频: { noun: '片子', act: '看', unit: '部', kind: '高清影视在线观看站', lib: '片库', who: ['下班想找部片放松的上班族', '周末喜欢一口气补剧的人', '口味挑、只看高分片的影迷'], order: '题材和评分' },
  短剧: { noun: '短剧', act: '追', unit: '部', kind: '竖屏短剧追剧站', lib: '剧库', who: ['通勤路上想刷两集的人', '喜欢节奏快、反转多剧情的人', '睡前想追一段放松的人'], order: '题材和完结状态' },
  vlog: { noun: '生活片段', act: '看', unit: '期', kind: '生活vlog视频站', lib: '片段库', who: ['想看看别人怎么过日子的人', '需要一段轻松画面解压的人', '喜欢旅行和美食记录的人'], order: '场景和时段' },
  社区: { noun: '帖子', act: '逛', unit: '帖', kind: '兴趣交流社区', lib: '板块', who: ['想找同好聊天的人', '喜欢看真实经验分享的人', '有问题想找人问问的新人'], order: '板块和热度' },
  动漫: { noun: '番剧', act: '追', unit: '部', kind: '新番与经典动漫番剧站', lib: '番库', who: ['当季新番一集不落的番迷', '想把经典老番补完的人', '喜欢国创动画的观众'], order: '季度和题材' },
  漫画: { noun: '漫画', act: '读', unit: '部', kind: '韩漫日漫国漫阅读站', lib: '漫库', who: ['追连载、等更新的漫迷', '喜欢一口气读完完结作品的人', '习惯手机下拉式阅读的人'], order: '题材和连载状态' },
  吃瓜: { noun: '热点', act: '围观', unit: '条', kind: '全网热点整理站', lib: '热榜', who: ['想快速了解最近热议话题的人', '喜欢看事情来龙去脉的人', '碎片时间想刷刷新鲜事的人'], order: '热度和时间线' },
  图库: { noun: '图集', act: '翻', unit: '组', kind: '高清写真图集站', lib: '图库', who: ['找壁纸和配图素材的人', '喜欢按风格慢慢翻图的人', '爱收藏好看照片的人'], order: '风格和主题' },
  博主: { noun: '作品', act: '看', unit: '期', kind: '作品合集站', lib: '合集', who: ['一直关注、想补全作品的老粉', '刚入坑、想从头看起的新粉', '喜欢按系列追更的人'], order: '发布时间和系列' },
};
// @/www 错开:同一域名两站从同一组里取不同的句子(12-12 预查 @↔www 23%)
const hk = ctx => { let h = 0; for (const c of String(ctx.domain || ctx.keyword)) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; };
const alt = (ctx, arr, k) => arr[(hk(ctx) + k * 7 + (ctx.host === 'www' ? 1 : 0)) % arr.length];
const big = r => pick(['三千多', '五千多', '近万', '上万', '两万多', '六千多'], r);

// ---------- ①品牌介绍长文 ----------
// 12-12 改:每句由 3 段碎片拼(每段 5~7 选 1),跟同类站撞句的概率很低;用 ctx.r(换 salt 就换文字,run_batch 才挑得动)
function aboutText(ctx) {
  const r = ctx.r, t = T[ctx.type] || T.视频, sb = ctx.sb || ctx.keyword;
  const tp = pickN((TS.S[ctx.type] || TS.S.视频).topics, 4, r);
  const J = (...parts) => parts.map(x => pick(x, r)).join('');
  const sb0 = sb; { const sb = ctx.kwFull || sb0; var p1 = J(
    [`${sb}是一个专门整理${tp[0]}、${tp[1]}和${tp[2]}的${t.kind}`, `简单说，${sb}就是把${tp[0]}、${tp[1]}、${tp[2]}集中到一起的${t.kind}`, `${sb}的定位是一个干净好用的${t.kind}，主打${tp[0]}、${tp[1]}和${tp[2]}`, `在${sb}，${tp[0]}、${tp[1]}、${tp[2]}这几类是最核心的内容`, `${sb}从${tp[0]}起步，后来又补上了${tp[1]}和${tp[2]}`, `${tp[0]}、${tp[1]}、${tp[2]}，是${sb}这个${t.kind}里最常被点开的三类`],
    ['，', '；', '，'],
    [`首页按热度和更新时间排好`, `界面不花哨，重点放在内容本身`, `不用再到处找`, `分类清楚、找起来不费劲`, `每一类都单独做了入口`, `打开首页就能看到最新的一批`, `入口都放在最显眼的位置`],
    ['，', '，'],
    [`想${t.act}什么基本都能找到。`, `来一次就知道东西放在哪。`, `第一次来也不会迷路。`, `适合有空就来${t.act}几眼。`, `一个地方就够用了。`, `随手点开就能${t.act}。`]);
  }
  const p2 = J(
    [`目前${t.lib}里收录了${big(r)}${t.unit}${t.noun}`, `${t.lib}现在有${big(r)}${t.unit}${t.noun}`, `内容量方面，${t.lib}已经攒下${big(r)}${t.unit}`, `到现在为止，${t.lib}一共整理了${big(r)}${t.unit}${t.noun}`, `${t.lib}的规模在${big(r)}${t.unit}左右`],
    ['，'],
    [`覆盖${tp.join('、')}等分类`, `${tp[3]}和${tp[0]}这类热门的放在前面`, `按${t.order}分门别类`, `冷门但口碑好的也单独整理成了合集`, `其中${tp[3]}是这段时间涨得最快的一类`, `热门的有排行，新上的有专区`],
    ['，', '；'],
    [`每个分类下面又按${t.order}细分。`, `想${t.act}哪类直接点进去。`, `找起来很快。`, `挑起来很省时间。`, `同一类的${t.noun}都挨在一起。`, `翻几页就能找到合口味的。`]);
  const p3 = J(
    [`${t.act}${t.noun}不用下载也不用注册`, `使用上没有门槛`, `不需要装任何软件`, `浏览器打开就能用`, `不用登录也能正常${t.act}`, `整个站都是网页版`],
    ['，', '：', '，'],
    [`电脑和手机打开同一个地址就行`, `手机竖屏、电脑大屏都做了适配`, `页面做了手机适配，单手就能操作`, `加载做过优化，翻页基本不用等`, `网速一般的时候也打得开`, `横屏竖屏切换都不会乱`],
    ['；', '，'],
    [`${t.act}到一半关掉，下次回来还能接着${t.act}。`, `收藏的内容换设备也找得到。`, `不会动不动卡住。`, `看完一个还会推荐相近的。`, `中途退出也会记住位置。`, `字号和亮度都比较舒服。`]);
  const p4 = J(
    [`更新方面，${sb}保持每天上新`, `${t.lib}每天都有新内容进来`, `我们坚持稳定更新，不搞一次性堆量`, `上新节奏比较稳`, `新内容基本按天补`, `每周都会集中整理一次`],
    ['，'],
    [`热门的${t.noun}会优先补上`, `更新时间写在每个${t.noun}旁边`, `过时和重复的会及时清理掉`, `老内容也会定期整理`, `失效的会尽快换掉`, `大家点得多的会往前排`],
    ['。'],
    [`比较适合${pickN(t.who, 2, r).join('、')}。`, `尤其适合${pick(t.who, r)}。`, `如果你是${pick(t.who, r)}，应该会用得顺手。`, `身边不少${pick(t.who, r)}都在用。`]);
  return [p1, p2, p3, p4];
}
function about(ctx) {
  const p = ctx.prefix, sb = ctx.sb || ctx.keyword, paras = aboutText(ctx);
  const title = pick([`关于${sb}`, `${sb}是做什么的`, `认识${sb}`], ctx.r);
  const H = SP.head(ctx, title, null) || `<h2 class="${p}-title text-2xl md:text-3xl font-extrabold text-gray-900 mb-6">${esc(title)}</h2>`;
  const side = ctx.r() > 0.5;
  const body = `<div class="space-y-4 text-gray-600 leading-relaxed text-[15px]">${paras.map(x => `<p>${esc(x)}</p>`).join('')}</div>`;
  const pic = `<div class="overflow-hidden ${p}-rad">${imed(ctx, 'featured', sb + '介绍配图', `w-full ${ctx.img === 'manga' ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}</div>`;
  return `<section id="${p}-about" class="py-14">
  <div class="max-w-[1280px] mx-auto px-5">
    ${H}
    ${side ? `<div class="grid lg:grid-cols-5 gap-10 items-start"><div class="lg:col-span-3">${body}</div><div class="lg:col-span-2">${pic}</div></div>` : `<div class="max-w-4xl">${body}</div>`}
  </div>
</section>`;
}

// ---------- ②图文介绍(3~4 组:一张图 + 一个特点 + 一段话) ----------
const EXTRA = {
  1: ['分类入口放在首页最显眼的位置', '每一项都标了更新时间和状态', '热门和新上的分开放，不会混在一起'],
  2: ['手机上单手就能操作', '加载做过优化，翻页基本不用等', '看到哪里自动记住，下次接着来'],
  3: ['新内容每天按时补进来', '重复和失效的会定期清理', '口碑好的老内容也一直保留'],
};
function showcaseItems(ctx) {
  const r = ctx.r, sb = ctx.sb || ctx.keyword, t = T[ctx.type] || T.视频;
  // 图文介绍按「内容分类」逐个讲(不复用特色版块的文字,避免同页重复)
  const tps = pickN((TS.S[ctx.type] || TS.S.视频).topics, 4, r);
  const D1 = ['把{tp}单独整理成一栏，按热度和更新时间排好', `的{tp}专区收录了不少口碑好的${t.noun}`, '里{tp}这一类更新得最勤', '给{tp}单独开了入口', '的{tp}是老用户最常点的一类', `收的{tp}挑过一轮，留下的都是能${t.act}完的`, '把{tp}按年份和热度两种方式排了'];
  const D2 = ['新上的会放在最前面，每一项都写清楚了状态和更新时间', '老内容也一直保留，想补的随时能找到', `点开就能${t.act}，手机上看也很顺手`, '挑的时候看了口碑，不放凑数的内容', '每一项都写了题材和状态，一眼能看出来', `同类的${t.noun}挨着放，${t.act}完一个顺手点下一个`, '冷门的好内容也没漏掉', '更新到哪一步写得清清楚楚'];
  const D3 = [`适合想集中${t.act}这一类${t.noun}的人。`, '第一次来可以先从这里开始。', '喜欢这一类的，收藏这一栏就够了。', '更新节奏稳定，隔几天来看都会有新的。', '这一栏的回头率挺高。', '没想好看什么的时候来这里准没错。', `周末想${t.act}点东西，可以直接翻这一栏。`, '新人老用户都爱逛。'];
  const d2 = pickN(D2, 4, r), d3 = pickN(D3, 4, r), d1 = tps.map(() => pick(D1, r)); // 同一版块里每组用不同的句子
  const items = tps.map((tp, i) => ({ title: tp, txt: (i % 2 === 0 && [...sb].length < 7 ? sb : pick(['本站', '这里', '站里'], r)) + d1[i] /* 12-12 长品牌(≥7字)这里不重复品牌,控密度 */.replace('{tp}', tp) + '，' + d2[i] + '。' + d3[i] }));
  return items;
}
function showcase(ctx) {
  const p = ctx.prefix, r = ctx.r, sb = ctx.sb || ctx.keyword;
  const items = showcaseItems(ctx);
  const title = pick([`${sb}内容一览`, `${sb}都有些什么`, `在${sb}能看到什么`], r);
  const H = SP.head(ctx, title, null) || `<h2 class="${p}-title text-2xl md:text-3xl font-extrabold text-gray-900 mb-8">${esc(title)}</h2>`;
  const zig = r() > 0.5; // 左右交错 / 四宫格
  const kind = ctx.img === 'manga' ? 'shelf' : 'card', ar = ctx.img === 'manga' ? 'aspect-[3/4]' : 'aspect-[16/10]';
  const inner = zig
    ? `<div class="space-y-10">${items.map((x, i) => `<div class="grid md:grid-cols-2 gap-8 items-center"><div class="${i % 2 ? 'md:order-2' : ''} overflow-hidden ${p}-rad">${imed(ctx, kind, x.title + '配图', `w-full ${ar} object-cover`)}</div><div><p class="text-xs font-semibold text-accent mb-2">0${i + 1}</p><h3 class="text-xl font-bold text-gray-900">${esc(x.title)}</h3><p class="text-gray-600 mt-3 leading-relaxed">${esc(x.txt)}</p></div></div>`).join('')}</div>`
    : `<div class="grid sm:grid-cols-2 gap-6">${items.map(x => `<div class="${p}-card bg-white overflow-hidden border border-gray-100"><div class="overflow-hidden">${imed(ctx, kind, x.title + '配图', `w-full ${ar} object-cover`)}</div><div class="p-5"><h3 class="text-lg font-bold text-gray-900">${esc(x.title)}</h3><p class="text-gray-600 text-sm mt-2 leading-relaxed">${esc(x.txt)}</p></div></div>`).join('')}</div>`;
  return `<section id="${p}-showcase" class="py-14">
  <div class="max-w-[1280px] mx-auto px-5">
    ${H}
    ${inner}
  </div>
</section>`;
}

// ---------- ③带图版块多一段说明(只给前两段带品牌,其余不带,控制密度) ----------
function leadExtra(ctx, row, i) {
  const r = ctx.r, t = T[ctx.type] || T.视频, sb = ctx.sb || ctx.keyword;
  const a = pick([
    `这里放的是${row.name.replace(sb, '')}相关的${t.noun}，按更新时间和热度排好`,
    `${row.name.replace(sb, '')}这一栏挑的是最近${t.act}的人比较多的`,
    `这一栏专门整理${row.name.replace(sb, '')}，新上的会排在前面`,
  ], r);
  const b = (i < 2 && [...sb].length < 7) ? pick([`，在${sb}里属于常被点开的分类。`, `，是${sb}里更新比较勤的一栏。`, `，${sb}会持续往里补新内容。`], r)
    : pick(['，点进去就能直接看。', '，每一项都标了状态和更新时间。', '，没看过的可以从第一个开始。'], r);
  return a + b;
}

// ---------- ④使用指南 ----------
function guideSteps(ctx) {
  const r = ctx.r, sb = ctx.sb || ctx.keyword, t = T[ctx.type] || T.视频;
  const J = (...parts) => parts.map(x => pick(x, r)).join('');
  return [
    [pick(['打开首页', '进入网站', '点开就用', '先逛首页', '从首页开始', '第一步'], r), J(
      [`用浏览器打开${sb}`, `第一次来不用找入口`, `打开${sb}的首页`, `进来先别急着搜`, `首页就是总入口`],
      ['，'],
      ['上方是分类导航', '往下翻就是各个分类', '最新和最热的都摆在前面', '顶部有分类和排行', '每一排都是一个分类'],
      ['，'],
      [`不用注册就能直接${t.act}。`, `免注册直接${t.act}。`, '点哪个都能直接打开。', '大概扫一眼就知道有什么。', '一眼就能看全。'])],
    [pick(['按分类找', '找想看的', '挑分类', '看排行挑', '按口味筛', '先看榜单'], r), J(
      [`点顶部的分类`, `不知道${t.act}什么就先翻排行榜`, `有明确口味的`, `想省事的话`, `按分类往下点`],
      ['，'],
      [`按${t.order}一层层筛`, '热度高的一般不会差', `直接按${t.order}去找`, '先看大家都在点的', '两三步就能定位'],
      ['；', '，'],
      [`大家都在${t.act}的基本不会踩雷。`, '挑起来很快。', '比一个个翻省事多了。', '也可以按题材来挑。', '评价也能顺手看看。'])],
    [pick(['收藏和接着看', '记住进度', '收藏备用', '断点续看', '加个收藏', '留着慢慢看'], r), J(
      [`${t.act}到一半可以直接关掉`, `中途有事关掉也没关系`, `没${t.act}完不用记`, `临时退出不要紧`, `时间不够就先放着`],
      ['，'],
      ['下次回来会记住位置', '再打开会从上次的地方接上', '进度会自己保存', '回来还在原来那一页'],
      ['；', '，'],
      ['喜欢的加入收藏，之后很快就能找到。', '觉得不错的点一下收藏。', '收藏夹里一目了然。', '常看的可以收藏起来。'])],
    [pick(['手机上用', '换设备用', '随时随地', '电脑手机都行', '通勤也能用', '放进书签'], r), J(
      ['手机打开同一个地址就行', '电脑大屏、手机竖屏都排好了版', '地址只有一个', '在手机上打开效果一样', '平板也能正常用'],
      ['，', '；'],
      ['页面会自动适配屏幕', '字号和图片都会自己调整', '不用另外下载App', '操作跟电脑上差不多'],
      ['，'],
      [`建议把${sb}加到浏览器书签。`, `把${sb}存进书签，下次点一下就到。`, '加到主屏幕更方便。', '省得每次重新找。'])],
  ];
}
function guide(ctx) {
  const p = ctx.prefix, r = ctx.r, sb = ctx.sb || ctx.keyword;
  const steps = guideSteps(ctx);
  const title = pick([`${sb}使用指南`, `第一次用${sb}？看这里`, `怎么用${sb}`], r);
  const H = SP.head(ctx, title, null) || `<h2 class="${p}-title text-2xl md:text-3xl font-extrabold text-gray-900 mb-8">${esc(title)}</h2>`;
  return `<section id="${p}-guide" class="py-14">
  <div class="max-w-[1280px] mx-auto px-5">
    ${H}
    <ol class="grid md:grid-cols-2 lg:grid-cols-4 gap-5">${steps.map((s, i) => `<li class="${p}-card bg-white border border-gray-100 p-6"><span class="inline-flex w-9 h-9 items-center justify-center rounded-full ${p}-grad text-white font-bold">${i + 1}</span><h3 class="text-lg font-bold text-gray-900 mt-4">${esc(s[0])}</h3><p class="text-gray-600 text-sm mt-2 leading-relaxed">${esc(s[1])}</p></li>`).join('')}</ol>
  </div>
</section>`;
}

module.exports = { about, showcase, guide, leadExtra, aboutText, showcaseItems, guideSteps };
