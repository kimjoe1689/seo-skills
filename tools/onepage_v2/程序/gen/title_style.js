// 标题/描述「一句话」写法(12-11 用户指定学 51吃瓜网):
//   标题 = 品牌左置 + 「：」 + 一句通顺的话(动作 + 具体内容A与B),如「51吃瓜网：每日吃瓜一手掌握网红事件与网络热门」
//   描述 = 品牌 + 一句「收录了什么、怎么整理」 + 一句「态度/承诺」,读着像真人介绍站,不是套话堆砌
// 只学写法,不抄原句;每类型自己一套题材词和句子,@/www 用不同句式
'use strict';
const { pick, pickN } = require('./config');
const S2 = require('./title_s2'); // 描述第二句的碎片池

const S = {
  视频: {
    topics: ['热播剧集', '院线新片', '高分电影', '经典老片', '综艺现场', '纪录片', '悬疑大片', '都市好剧'],
    title: ['{kw}：每日更新一手掌握{A}与{B}', '{kw}：全网好片一站追齐{A}与{B}', '{kw}：新片当天上架，{A}与{B}高清在线看', '{kw}：把{A}和{B}一次看个够', '{kw}：高清片库随点随看{A}与{B}'],
    s1: ['全天候收录{A}、{B}、{C}与{D}，热播新片上线当天就补进片库。', '从{A}到{B}，从{C}到{D}，一部部按口碑和热度排好。', '把{A}、{B}、{C}和{D}分门别类整理好，想看哪类一点就到。'],
    s2: ['不注水不拼接，画质清晰线路稳，陪每一位影迷安心看完每一部。', '拒绝模糊片源和满屏弹窗，打开就是干净的播放页，还能接着上次的进度看。', '不用到处找资源，片库天天在更，周末窝在沙发刚刚好。'],
  },
  短剧: {
    topics: ['甜宠短剧', '逆袭爽剧', '悬疑反转剧', '古装短剧', '都市情感剧', '豪门恩怨剧', '重生复仇剧', '职场逆袭剧'],
    title: ['{kw}：每天上新一口气追完{A}与{B}', '{kw}：竖屏追剧随时看{A}与{B}', '{kw}：热门短剧全集免费追，{A}与{B}天天更新', '{kw}：一集一个爽点，{A}与{B}追到停不下'],
    s1: ['每天汇总{A}、{B}、{C}与{D}，热门剧当天多更、完结剧一次放全。', '从{A}到{B}，从{C}到{D}，每一部都按热度和完结状态排好。', '把{A}、{B}、{C}和{D}按题材分好，想追哪类直接点开。'],
    s2: ['不卡集数不断更，竖屏单手就能刷，陪每一位追剧党把爽点看个够。', '剧情快反转多，进度自动记住，通勤路上随时接着追。', '不用等更新不用找资源，一部追完下一部马上接上。'],
  },
  vlog: {
    topics: ['城市日常', '旅行记录', '美食探店', '露营户外', '居家生活', '情侣日常', '宠物日常', '周末漫游'],
    title: ['{kw}：记录真实生活，陪你看{A}与{B}', '{kw}：每天一段{A}与{B}的慢时光', '{kw}：把{A}和{B}装进每天的小片段', '{kw}：随手点开就是{A}与{B}'],
    s1: ['持续收录{A}、{B}、{C}与{D}，清晨到入夜都有合适的一段。', '从{A}到{B}，从{C}到{D}，一段段按场景和时段排好。', '把{A}、{B}、{C}和{D}整理成合集，想看哪种心情点哪段。'],
    s2: ['不刻意不浮夸，镜头稳画面干净，陪每一个忙碌的人慢下来看看生活。', '都是普通人的真实一天，看着放松，睡前刷一段刚刚好。', '节奏慢、画面暖，忙完一天点开就能松口气。'],
  },
  社区: {
    topics: ['热门话题', '资源分享', '经验交流', '图文晒单', '新人问答', '兴趣圈子', '精华好帖', '同城交流'],
    title: ['{kw}：同好聚集地，每天聊{A}与{B}', '{kw}：一站逛遍{A}与{B}', '{kw}：每日精华帖，{A}与{B}都在这', '{kw}：每天都有新帖，{A}与{B}随时冒泡'],
    s1: ['汇集{A}、{B}、{C}与{D}，精华帖每天整理置顶，新帖新回复随时冒出来。', '从{A}到{B}，从{C}到{D}，每个板块都有人在回。', '把{A}、{B}、{C}和{D}分好板块，想聊什么直接进对应的圈子。'],
    s2: ['不刷屏不引战，氛围友好回复快，陪每一位新人老友找到自己的圈子。', '干货和闲聊都有，发帖盖楼手机上也顺手。', '高赞回答置顶，新人进来也不迷路。'],
  },
  动漫: {
    topics: ['当季新番', '经典番剧', '国创动画', '剧场版', '热血番', '恋爱番', '治愈番', '完结补番'],
    title: ['{kw}：新番跟播不掉队，{A}与{B}高清在线看', '{kw}：每周追番一手掌握{A}与{B}', '{kw}：番剧一站补齐{A}与{B}', '{kw}：追番补番都在这，{A}与{B}随点随看'],
    s1: ['按季度收录{A}、{B}、{C}与{D}，新番按跟播节奏每周补新集。', '从{A}到{B}，从{C}到{D}，番单按季度和题材排好。', '把{A}、{B}、{C}和{D}整理成番单，补番照着看就行。'],
    s2: ['画质清晰字幕齐全，补番追番都顺手，陪每一位番迷把喜欢的作品看完。', '更新跟得紧，看到哪一集自动记住，换设备也能接着看。', '不用到处找片源，当季的经典的都在一处。'],
  },
  漫画: {
    topics: ['韩漫', '日漫', '国漫', '全彩条漫', '完结漫画', '连载新作', '都市恋爱漫画', '热血冒险漫画'],
    title: ['{kw}：日更连载一手掌握{A}与{B}', '{kw}：下拉式阅读{A}与{B}免费看', '{kw}：好漫一站读完{A}与{B}', '{kw}：追漫不断档，{A}与{B}每日更新'],
    s1: ['持续收录{A}、{B}、{C}与{D}，连载作品日更不断档、完结作品一次读完。', '从{A}到{B}，从{C}到{D}，每一部都按人气和连载状态排好。', '把{A}、{B}、{C}和{D}分好类，想追哪种画风一点就到。'],
    s2: ['下拉式阅读高清不糊，书架进度自动同步，陪每一位漫迷安心追更。', '章节齐全不跳话，手机上单手翻页很顺。', '加载快不用等，熬夜补完一整部也不卡。'],
  },
  吃瓜: {
    topics: ['网红动态', '热搜话题', '娱乐爆料', '明星八卦', '社会热点', '网友投稿', '争议事件', '热门反转'],
    title: ['{kw}：每天新瓜不断，第一时间围观{A}与{B}', '{kw}：热点一手追踪{A}与{B}', '{kw}：吃瓜不迷路，{A}与{B}实时更新', '{kw}：一站看懂{A}与{B}'],
    s1: ['全天整理{A}、{B}、{C}与{D}，按时间线把事情经过理清楚。', '从{A}到{B}，从{C}到{D}，每条都按热度和时间排好。', '把{A}、{B}、{C}和{D}汇在一处，刚发酵的话题也能马上看到。'],
    s2: ['多方说法放在一起看，不带节奏不造谣，陪每一位网友理性围观。', '后续进展随时补上，来龙去脉一眼看懂。', '只整理公开信息，不传谣不站队，围观也要看得明白。'],
  },
  图库: {
    topics: ['高清写真', '清新日系', '复古胶片', '街拍人像', '风景摄影', '主题特辑', '人像专辑', '壁纸合集'],
    title: ['{kw}：每日上新，一手收藏{A}与{B}', '{kw}：高清原图随手翻{A}与{B}', '{kw}：好图一站看全{A}与{B}', '{kw}：按风格挑图，{A}与{B}每天更新'],
    s1: ['按风格整理{A}、{B}、{C}与{D}，新合集每天准点上新。', '从{A}到{B}，从{C}到{D}，一组组按色调和主题排好。', '把{A}、{B}、{C}和{D}整理成合集，想要哪种风格一筛就有。'],
    s2: ['原图清晰不压缩，翻图加载快，陪每一位爱图的人慢慢逛。', '成套的组图放在一起看，收藏起来随时翻。', '细节放大也清楚，当壁纸也够用。'],
  },
  博主: {
    topics: ['最新作品', '旅拍系列', '幕后花絮', '主题特辑', '经典作品', '完整版合集', '早期作品', '高清原版'],
    title: ['{kw}：新作首发一站掌握{A}与{B}', '{kw}：按时间线收录{A}与{B}', '{kw}：每期新作第一时间看，{A}与{B}全都有', '{kw}：从早期到最新一期，{A}与{B}一次看全'],
    s1: ['持续整理从早期到最新一期的全部作品，{A}、{B}、{C}与{D}分门别类。', '把{A}、{B}、{C}和{D}按发布时间排好，想补哪一期直接点开。', '从{A}到{B}，从{C}到{D}，每一期都整理在合集里。'],
    s2: ['不放残缺片段不搞标题党，新作上线当天补进合集，陪老粉新粉安心追更。', '画质清晰时长完整，看完正片接着看花絮，一期都不落下。', '按时间线一路看下来，早期风格和最新作品对比着看更有意思。'],
  },
};

const L = s => [...s].length;
const fill = (t, kw, w) => t.replace(/\{kw\}/g, kw).replace(/\{A\}/g, w[0]).replace(/\{B\}/g, w[1]).replace(/\{C\}/g, w[2]).replace(/\{D\}/g, w[3]);

// avoid:@ 的 {ti, s1i, s2i},www 选不同的句式
function make(type, kw, r, avoid) {
  const P = S[type] || S.视频;
  const idx = (n, av) => { if (av == null || n < 2) return Math.floor(r() * n); let i; do { i = Math.floor(r() * n); } while (i === av); return i; };
  const ti = idx(P.title.length, avoid && avoid.ti), s1i = idx(P.s1.length, avoid && avoid.s1i), s2i = idx(P.s2.length, avoid && avoid.s2i);
  const w = pickN(P.topics, 4, r);
  let title = fill(P.title[ti], kw, w);
  if (L(title) > 32) title = fill(P.title.find(t => L(fill(t, kw, w)) <= 32) || P.title[ti], kw, w); // 长品牌换短句式
  // 描述用另一组题材词,不跟标题完全重复
  const w2 = pickN(P.topics, 4, r);
  const one = kw + fill(P.s1[s1i], kw, w2);
  // 第二句 = 两个短句碎片 + 一个收尾(同类站几百种组合,结尾不会一字不差);控制总长 62~100
  const F = S2[type] || S2.视频;
  let desc = one, g = 0;
  const dup = x => { for (let i = 0; i + 3 <= x.length; i++) if (one.includes(x.slice(i, i + 3))) return true; return false; }; // 跟第一句撞三个字以上的碎片不用(防「每一期…每一期」)
  const mids = F.mid.filter(x => !dup(x)), ends = F.end.filter(x => !dup(x));
  do { const [m1, m2] = pickN(mids.length >= 2 ? mids : F.mid, 2, r); desc = one + m1 + '，' + m2 + '，' + pick(ends.length ? ends : F.end, r) + '。'; } while ((L(desc) < 62 || L(desc) > 100) && ++g < 20);
  if (L(desc) > 100) desc = one;
  return { title, desc, ti, s1i, s2i };
}

module.exports = { make, S };

// ===== 12-11 用户定的最终标题格式:「品牌 长尾词 - 品牌网」(品牌必须左置;品牌本身以「网」结尾就不再加) =====
// 长尾词学用户给的例子「欧美大片免费在线观看生活记录合集」:题材A + 动作 + 题材B + 收尾
const LT = {
  视频: { more: ['欧美大片', '国产好剧', '日韩电影', '动作大片', '爱情电影', '喜剧电影'], act: ['免费在线观看', '高清在线看', '在线免费看'], end: ['合集', '全集', '大全'] },
  短剧: { more: ['热门短剧', '微短剧', '竖屏短剧'], act: ['免费在线追', '全集在线看', '高清在线观看'], end: ['合集', '全集', '大全'] },
  vlog: { more: ['生活记录', '日常vlog', '旅行vlog'], act: ['在线观看', '高清在线看', '免费在线看'], end: ['合集', '大全', '精选'] },
  社区: { more: ['同好交流', '热帖精选', '资源分享'], act: ['在线交流', '每日更新', '免费浏览'], end: ['社区', '专区', '合集'] },
  动漫: { more: ['日本动漫', '国产动漫', '热门番剧'], act: ['免费在线观看', '高清在线看', '在线追番'], end: ['合集', '全集', '大全'] },
  漫画: { more: ['韩漫日漫', '热门漫画', '全彩漫画'], act: ['免费在线阅读', '下拉式阅读', '在线免费看'], end: ['合集', '大全', '全集'] },
  吃瓜: { more: ['网红黑料', '每日热瓜', '吃瓜爆料'], act: ['实时围观', '在线看', '每日更新'], end: ['合集', '专区', '大全'] },
  图库: { more: ['高清写真', '精选图集', '高清壁纸'], act: ['在线浏览', '免费欣赏', '高清在线看'], end: ['合集', '大全', '图集'] },
  博主: { more: ['免费高清作品', '最新作品', '全部作品'], act: ['在线观看', '高清在线看', '免费在线看'], end: ['合集', '全集', '大全'] },
};
const TPL = [
  (a, b, x, e) => `${a}${x}${b}${e}`,   // 欧美大片免费在线观看生活记录合集(用户给的例子)
  (a, b, x, e) => `${a}${b}${x}${e}`,   // 欧美大片生活记录免费在线观看合集
];
// 短品牌:「茄子视频 - 海量精彩视频持续上新」→ 茄子视频;「御梦子vlog圣诞特别篇…」→ 御梦子vlog;正文/页尾/小标题用它,全称只放标题/H1/描述
function shortBrand(kw) {
  // 12-12 用户指定的正文短品牌(gen/sb_override.json:关键词→正文里用的叫法),如 成年人快手vlog→成年人快手
  try { const ov = JSON.parse(require('fs').readFileSync(require('path').join(__dirname, 'sb_override.json'), 'utf8'))[kw]; if (ov) return ov; } catch (e) {}
  let sb = kw.split(/\s*[-_|｜·]\s*|\s+/)[0] || kw;
  const mw = sb.match(/^(.+?网站?)/); if (mw && L(mw[1]) >= 2) sb = mw[1];
  if (L(sb) > 6) { const mk = sb.match(/^(.+?(?:vlog|VLOG|TV|tv|视频|影视|影院|传媒|动漫|漫画|社区|MV|mv))/); if (mk && L(mk[1]) >= 2) sb = mk[1]; }
  // 12-12 长词(御梦子在线观看视频/快猫在线观看视频)正文里每提一次品牌都是整串,密度冲到 6%+ → 正文去掉通用尾巴;完整关键词仍在标题/大标题/描述里
  if (L(sb) > 5) { const cut = sb.replace(/(在线观看视频|在线观看|在线看|免费观看|在线播放|在线视频)$/, ''); if (L(cut) >= 2) sb = cut; }
  return sb;
}
function longTitle(type, kw, r, avoid) {
  const P = S[type] || S.视频, T = LT[type] || LT.视频;
  const pool = [...new Set([...T.more, ...P.topics])].filter(t => !kw.includes(t) && !t.includes(kw));
  // 结尾「品牌网」用短品牌:「52吃瓜网 - 每日大赛|投稿第一站」→ 52吃瓜网;「黑料吃瓜网998.SU永久有效」→ 黑料吃瓜网
  let sb = kw.split(/\s*[-_|｜·]\s*|\s+/)[0] || kw;
  const mw = sb.match(/^(.+?网站?)/); if (mw && L(mw[1]) >= 2) sb = mw[1];
  // 还是太长(「御梦子vlog圣诞特别篇百度视频channel」)→ 截到第一个品牌字眼为止:御梦子vlog / 92影院 / 四虎视频
  if (L(sb) > 6) { const mk = sb.match(/^(.+?(?:vlog|VLOG|TV|tv|视频|影视|影院|传媒|动漫|漫画|社区|MV|mv))/); if (mk && L(mk[1]) >= 2) sb = mk[1]; }
  const tail = /网站?$/.test(sb) ? sb : sb + '网';
  // 关键词本身带分隔符的(「茄子视频 - 海量精彩视频持续上新」)→ 分隔符换成空格,免得标题里出现两个「 - 」
  const kwT = kw.replace(/\s*[-_|｜·]\s*/g, ' ').replace(/\s+/g, ' ').trim();
  // 关键词已经很长(≥9字,自带长尾)→ 中间只加一个短的「动作+收尾」(免费在线观看合集),不再堆题材
  if (L(kw) >= 9) {
    for (let g = 0; g < 30; g++) {
      const x = pick(T.act, r), e = pick(T.end, r), lt = x + e;
      if (avoid && avoid.lt === lt) continue;
      if (['高清', '免费', '在线', '观看', '合集', '大全'].some(w => kw.includes(w) && lt.includes(w)) && g < 25) continue; // 跟关键词别重复
      return { title: `${kwT} ${lt} - ${tail}`, lt, lti: -1 };
    }
  }
  let best = null;
  for (let g = 0; g < 30; g++) {
    const ti = Math.floor(r() * TPL.length);
    if (avoid && avoid.lti === ti && TPL.length > 1) continue;     // @/www 长尾句式错开
    const [a, b] = pickN(pool, 2, r);
    const x = pick(T.act, r);
    const ends = T.end.filter(e => !(a + b).includes(e));
    if (!ends.length || ['高清', '免费', '在线', '每日', '更新'].some(w => (a + b).includes(w) && x.includes(w))) continue; // 不重复「高清…高清」「合集合集」
    const lt = TPL[ti](a, b, x, pick(ends, r));
    if (avoid && avoid.lt === lt) continue;
    const title = `${kwT} ${lt} - ${tail}`;
    if (L(lt) >= 10 && L(lt) <= 18) { best = { title, lt, lti: ti }; break; }
    if (!best || L(lt) < L(best.lt)) best = { title, lt, lti: ti };
  }
  return best;
}

module.exports.longTitle = longTitle;
module.exports.shortBrand = shortBrand;
module.exports.LT = LT;

// ===== 12-20 用户定(V2,只用于 gen/pair_batches.txt 里的新批次):标题短一点 15~20 字、描述 50~70 字;@/www 两套不同 =====
// 标题 = 关键词 + 「：」 + 两个内容点(A与B)+ 可选短尾,不写「一站掌握/一手」这类空话
const ST = ['{kw}：{A}与{B}', '{kw}：{A}和{B}合集', '{kw}：{A}与{B}在线看', '{kw}：{A}、{B}每日更新', '{kw}：{A}与{B}全收录', '{kw}：{A}和{B}随时看'];
const ST1 = ['{kw}：{A}合集', '{kw}：{A}每日更新', '{kw}：{A}在线看']; // 关键词偏长时只放一个内容点
const NOREAD = new Set(['社区', '吃瓜', '漫画', '图库']); // 这几类不说「在线看/随时看」
// 12-20 用户选 B:一半站用「欧美大片/日韩电影 + 免费看/在线看/合集」这种(老长尾标题的词),一半用题材词那种
const LX = { 视频: ['免费看', '在线看', '免费在线看', '高清在线看', '合集', '大全'], 短剧: ['免费看', '全集在线看', '免费在线追', '合集', '全集'], vlog: ['在线看', '免费看', '合集', '精选'],
  动漫: ['免费看', '在线看', '在线追番', '合集', '全集'], 博主: ['在线看', '免费看', '高清在线看', '合集', '全集'], 漫画: ['免费阅读', '在线阅读', '下拉式阅读', '合集', '大全'],
  社区: ['在线交流', '每日更新', '专区'], 吃瓜: ['每日更新', '实时围观', '专区', '合集'], 图库: ['在线浏览', '免费欣赏', '图集', '合集'] };
const MORE = { 视频: ['欧美大片', '日韩电影', '国产好剧', '日韩剧集', '动作大片', '爱情电影', '喜剧电影', '港台电影'], 博主: ['最新作品', '高清作品', '经典作品', '旅拍系列', '幕后花絮'], 短剧: ['热门短剧', '微短剧', '竖屏短剧', '甜宠短剧', '逆袭爽剧'] };
const CORE = { 视频: ['欧美大片', '日韩电影', '国产好剧', '日韩剧集'] }; // 视频站第一个内容点优先用用户点名的这几类
function shortTitleLT(type, kw, kwT, r, avoid) {
  const T = LT[type] || LT.视频, more = (MORE[type] || T.more).filter(t => !kw.includes(t) && !t.includes(kw));
  const xs = (LX[type] || LX.视频).filter(x => !['免费', '在线', '观看', '合集', '全集', '大全'].some(w => kw.includes(w) && x.includes(w)));
  const tpl2 = ['{kw}：{A}{B}{x}', '{kw}：{A}与{B}{x}', '{kw}：{A}和{B}{x}'], tpl1 = ['{kw}：{A}{x}'];
  let best = null;
  for (let g = 0; g < 80; g++) {
    const one = L(kwT) >= 11 || (g >= 50 && !best), pool = one ? tpl1 : tpl2, ti = Math.floor(r() * pool.length);
    const core = (CORE[type] || []).filter(t => more.includes(t));
    let [A, B] = pickN(more, 2, r); if (core.length && !core.includes(A) && !core.includes(B)) A = pick(core.filter(t => t !== B), r);
    if (A.slice(0, 2) === B.slice(0, 2) || A.slice(-2) === B.slice(-2) && A.slice(-2) !== '短剧') continue; // 「日韩剧集与日韩电影」「最新作品全部作品」这种不要
    const x = pick(xs.length ? xs : ['合集'], r);
    if ([...Array(Math.max(0, x.length - 1)).keys()].some(i => (A + B).includes(x.slice(i, i + 2)))) continue; // 「每日热瓜…每日更新」这种尾巴跟内容撞字不要
    if (/合集|全集|大全|图集|专区/.test(x) && /合集|全集|大全/.test(A + B)) continue;
    const t = pool[ti].replace('{kw}', kwT).replace('{A}', A).replace('{B}', B).replace('{x}', x), key = 'L' + (one ? 'o' : 't') + ti;
    if (avoid && (avoid.key === key || avoid.title === t)) continue;
    const n = L(t);
    if (n >= 15 && n <= 20) return { title: t, key };
    if (!best || Math.abs(n - 17.5) < Math.abs(L(best.title) - 17.5)) best = { title: t, key };
  }
  return best;
}
function shortTitle(type, kw, r, avoid) {
  const P = S[type] || S.视频;
  { const kwT0 = kw.replace(/\s*[-_|｜·]\s*/g, ' ').replace(/\s+/g, ' ').trim();
    if (L(kwT0) < 20 && r() < 0.5) { const x = shortTitleLT(type, kw, kwT0, r, avoid); if (x && L(x.title) >= 15 && L(x.title) <= 20) return x; } }
  const kwT = kw.replace(/\s*[-_|｜·]\s*/g, ' ').replace(/\s+/g, ' ').trim();
  const topics = P.topics.filter(t => !kw.includes(t) && !t.includes(kw));
  const ok = t => !(NOREAD.has(type) && /在线看|随时看/.test(t));
  let best = null;
  for (let g = 0; g < 80; g++) {
    const one = L(kwT) >= 12 || (g >= 50 && !best);
    const pool = (one ? ST1 : ST).filter(ok), ti = Math.floor(r() * pool.length);
    const [A, B] = pickN(topics, 2, r);
    const t = pool[ti].replace('{kw}', kwT).replace('{A}', A).replace('{B}', B);
    const key = (one ? 'o' : 't') + ti;
    if (/(合集|全集|大全|每日|更新|收录).*\1/.test(t.slice(kwT.length))) continue; // 「完整版合集…合集」这种撞字不要
    if (avoid && (avoid.key === key || avoid.title === t)) continue;   // @/www 句式和内容错开
    const n = L(t);
    if (n >= 15 && n <= 20) return { title: t, key };
    if (!best || Math.abs(n - 17.5) < Math.abs(L(best.title) - 17.5)) best = { title: t, key };
  }
  if (L(kwT) >= 20) return { title: kwT, key: 'kw' };   // 关键词本身就 20 字以上:只放关键词
  return best;
}
// 描述 50~70 字:关键词 + 一句「收录什么、怎么整理」 + 一个短收尾
function shortDesc(type, kw, r, avoid) {
  const P = S[type] || S.视频, F = S2[type] || S2.视频;
  let best = null;
  for (let g = 0; g < 60; g++) {
    const si = Math.floor(r() * P.s1.length);
    if (avoid && avoid.s1i === si && P.s1.length > 1) continue;
    const w = pickN(P.topics, 4, r);
    const one = kw + fill(P.s1[si], kw, w), body = one.slice(kw.length);
    const dup = x => { let c = 0; for (let i = 0; i + 2 <= x.length; i++) if (body.includes(x.slice(i, i + 2))) c++; for (let i = 0; i + 3 <= x.length; i++) if (body.includes(x.slice(i, i + 3))) return true; return c >= 2; }; // 碎片跟前一句撞 3 个字、或撞 2 处两字词就不用(防「完结作品一次读完…完结的能一口气读完」)
    const mids = F.mid.filter(x => !dup(x)), ends = F.end.filter(x => !dup(x));
    const parts = [one];
    if (ends.length) parts.push(one.replace(/。$/, '，') + pick(ends, r) + '。');
    if (ends.length && mids.length) parts.push(one.replace(/。$/, '，') + pick(mids, r) + '，' + pick(ends, r) + '。');
    for (const d of parts) {
      if (avoid && avoid.desc === d) continue;
      const n = L(d);
      if (n >= 55 && n <= 68) return { desc: d, s1i: si };        // 优先落在中间段
      if (n >= 50 && n <= 70 && (!best || L(best.desc) < 50 || L(best.desc) > 70)) best = { desc: d, s1i: si };
      if (!best || ((L(best.desc) < 50 || L(best.desc) > 70) && Math.abs(n - 60) < Math.abs(L(best.desc) - 60))) best = { desc: d, s1i: si };
    }
  }
  if (L(best.desc) > 70) best.desc = [...best.desc].slice(0, 69).join('').replace(/[，、]$/, '') + '。';
  return best;
}
module.exports.shortTitle = shortTitle;
module.exports.shortDesc = shortDesc;
