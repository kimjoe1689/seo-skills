// 碎片拼句 —— 导语/好评/问答 由前后半句随机重组,几十条碎片拼出成千上万种句子,降低跨站同句
'use strict';
const P = require('./pools');
const { pick, pickN } = require('./config');

// 版块导语:前半句(各类型场景) + 后半句(通用好处)
const LEAD_A = {
  视频: ['挑出来的都是看过不亏的', '新片老片混着放', '按口味排好了', '片单是一部部筛过的', '热播的和冷门的都备着', '高分和口碑片放在一起', '周末想补的片都在这排着', '院线新片和老剧集都有', '想看哪类直接点开', '下饭剧和烧脑片都备齐了'],
  短剧: ['一集一个爽点', '追更党的常驻地', '节奏快、反转多', '甜宠逆袭悬疑各有一摞', '单集几分钟', '完结的连载的都排好了', '竖屏单手就能刷', '每一部都挑过剧情', '睡前刷两集刚刚好', '通勤路上正好追一段'],
  vlog: ['都是慢节奏的日常', '不吵不闹的生活片段', '像翻朋友的相册', '镜头很稳、画面很干净', '城市和乡野的日常都有', '一段几分钟', '真实不摆样子的记录', '美食旅行居家都按时段排好', '安静的片段放在一起', '每一段都是普通人的一天'],
  社区: ['大家正在聊的都在这', '干货和闲聊都有', '氛围友好', '精华帖按热度排好', '同好都在这扎堆', '新帖旧帖分得清清楚楚', '资源和讨论放在一处', '每个板块都有人在回', '高赞的回答都置顶了', '新人老哥都能聊得起来'],
  动漫: ['当季跟播加经典补番', '新番老番混着放', '画质跟播都稳', '按季度排得清清楚楚', '国创日番都备着', '剧场版和TV版放在一起', '高分番一部部挑过', '热血治愈各有一摞', '完结番能一口气补完', '补番清单直接照着看'],
  漫画: ['整套已完结、话数管够', '日更连载不断档', '画风剧情都挑过', '日漫韩漫国漫分好了类', '全彩条漫放在一起', '下拉式看着最顺手', '高分作品排在前面', '连载和完结分得很清楚', '人气榜上的都在这', '书架里常驻的都备齐了'],
  吃瓜: ['今日最热的都汇在这', '话题按热度排好', '持续更新', '来龙去脉都整理好了', '热议的和新冒头的都有', '时间线理得很清楚', '投稿的新料随时补进来', '一条条按热度排着', '多方说法都放在一起', '刚发酵的话题也在这'],
  图库: ['新上的主题合集都在这', '色调风格都挑过', '每天准点上新', '清晰度拉满', '成套的组图放在一起', '风格按调性分好了', '人气合集排在前面', '一张张都挑过构图', '高清原图直接翻', '主题特辑按周更新'],
};
const LEAD_B = ['泡杯茶从头刷到尾', '想看哪类点哪类', '总有一部对你胃口', '点开就能看', '碎片时间就能看完一段', '收藏起来慢慢看', '随手点开都不踩雷', '画质干净不折腾', '看着很省心', '一口气看个过瘾', '不用东翻西找', '每天上来都有新的', '手机电脑都顺手', '看完一部接着下一部', '一页就能逛明白', '翻着翻着就停不下来'];

// 好评:把现有好评按逗号拆成碎片,再跨条重组
function clauses(type) {
  const src = [].concat(P.REVIEW_RICH[type] || [], P.REVIEW_EXTRA[type] || [], (P.BY_TYPE[type] || {}).review || []);
  const heads = [], tails = [];
  for (const s of src) {
    const parts = s.replace(/[。!！]$/, '').split(/[,，]/).map(x => x.trim()).filter(x => x.length >= 3);
    if (!parts.length) continue;
    heads.push(parts[0]);
    for (const x of parts.slice(1)) tails.push(x);
    if (parts.length === 1) tails.push(parts[0]);
  }
  return { heads: [...new Set(heads)], tails: [...new Set(tails)] };
}
const RV_OPEN = ['', '', '', '用了一阵子,', '说实话,', '朋友推荐来的,', '收藏很久了,', '老用户了,', '本来随便看看,', '试了几次,'];
const RV_CLOSE = ['', '', '', '推荐。', '会一直用下去。', '已经安利给朋友了。', '值得收藏。', '体验挺好。', '没什么可挑的。', '比之前用的顺手多了。'];
const CACHE = {};
const k5 = x => x.replace(/[了的啊呀吧]$/, '').slice(0, 5);
function review(type, r, used) {
  const c = CACHE[type] || (CACHE[type] = clauses(type));
  used = used || new Set();
  const free = x => !used.has(k5(x));
  for (let g = 0; g < 30; g++) {
    const h = pick(c.heads, r), t = pick(c.tails, r);
    if (!free(h) || !free(t) || k5(t) === k5(h)) continue;
    let t2 = r() > 0.55 ? pick(c.tails, r) : null;
    if (t2 && (!free(t2) || k5(t2) === k5(t) || k5(t2) === k5(h))) t2 = null;
    let s = pick(RV_OPEN, r) + h + ',' + t + (t2 ? ',' + t2 : '');
    let close = pick(RV_CLOSE, r); if (close && used.has('C:' + close)) close = '';
    const open = s.match(/^[^,]*,/); if (open && RV_OPEN.includes(open[0]) && used.has('O:' + open[0])) s = s.slice(open[0].length);
    s = s + (close ? ',' + close.replace(/。$/, '') : '') + '。';
    const n = [...s].length;
    if (n >= 16 && n <= 52) { [h, t, t2].filter(Boolean).forEach(x => used.add(k5(x))); if (close) used.add('C:' + close); if (open) used.add('O:' + open[0]); return s; }
  }
  return pick(P.REVIEW_RICH[type] || P.REVIEW_RICH.视频, r);
}
function reviews(type, n, r, avoid) {
  const out = [], seen = new Set(avoid || []), used = new Set();
  for (let g = 0; out.length < n && g < n * 6; g++) { const s = review(type, r, used); if (!seen.has(s)) { seen.add(s); out.push(s); } }
  return out;
}

const OLD_LEADS = new Set([].concat(...Object.values(P.SECTSUB)));
function lead(type, r) {
  for (let g = 0; g < 10; g++) {
    const s = pick(LEAD_A[type] || LEAD_A.视频, r) + ',' + pick(LEAD_B, r) + '。';
    if (!OLD_LEADS.has(s)) return s; // 别拼回老站用过的原句
  }
  return pick(LEAD_A[type] || LEAD_A.视频, r) + ',' + pick(LEAD_B, r) + '。';
}
function leads(type, n, r) {
  const out = [], seen = new Set();
  for (let g = 0; out.length < n && g < n * 8; g++) { const s = lead(type, r); const k = s.split(',')[0]; if (!seen.has(k)) { seen.add(k); out.push(s); } }
  while (out.length < n) out.push(lead(type, r));
  return out;
}

// 问答:问法前缀 + 答案结尾随机(问和答在页面与 JSON-LD 里同步,只在生成时变)
const Q_PRE = ['', '', '请问', '想问一下,', '常有人问:', '新来的问下,', '经常被问到:', '问:', '有人问,'];
const A_TAIL = ['', '', '', '具体以页面显示为准。', '有变化会在页面上同步说明。', '有问题可以随时反馈。', '大部分情况下点开就能用。', '体验会一直优化。', '放心用就行。', '这点可以放心。', '用过的都说方便。', '基本不用操心。'];
const FAQ_ALT = require('./faq_alt');
function faq(pair, r) {
  let [q, a] = pair;
  const alts = FAQ_ALT[q]; if (alts) a = pick(alts, r); // 不再用老站用过的原句
  const pre = pick(Q_PRE, r);
  if (pre && !/^(怎么|如何|请问)/.test(q)) q = pre + q;
  const tail = pick(A_TAIL, r);
  if (tail && !a.includes(tail.replace(/。$/, ''))) a = a.replace(/。$/, '') + ',' + tail; // 接在同一句里,不单独成句
  return [q, a];
}

// 小句池(页脚节奏/标签墙/分类导航等原来写死的副标题)
const MINI = {
  rhythm: ['更新节奏:每日 09:00、21:00 两批上新', '更新节奏:每天中午与晚间各上新一批', '更新节奏:工作日每日多次上新', '更新节奏:每日早晚各一批', '更新节奏:随时补新,热门当天上', '更新节奏:每天固定时段上新', '更新节奏:周末加更,平日稳定上新', '更新节奏:新内容整理好就上', '更新节奏:每天两轮整理上新', '更新节奏:跟着热度随时补'],
  tagSub: ['挑一个标签,直接进对应内容', '按标签一键直达想看的', '热门方向都在这,点标签就走', '点哪个标签就看哪类', '按标签找,比翻页快多了', '常用标签都放这了', '大家最常点的几个标签', '想看什么,点对应的标签', '标签按热度排好了', '一点就到,不用翻找'],
  catSub: ['按分类快速进入,不用翻页找', '所有栏目入口都在这,点一下就到', '常逛的栏目一键直达', '所有栏目一屏看全', '想看哪类直接点', '分类都在这,一点就到', '栏目分得很细,好找', '从这里直接进对应栏目', '常用分类放在最前面', '不知道看什么就从这挑'],
  copy: ['内容整理与页面维护', '本页内容持续维护', '站内内容每日整理', '页面持续更新中', '内容按日整理', '', '', 'All rights reserved', '保留所有权利'],
  footNote: ['内容每日整理更新', '每天都有新内容', '持续更新中', '每日整理上新', '内容按日补充', '天天有更新', '新内容随时补上', '每天准时上新'],
  featTail: ['用着省心', '看着舒服', '手机上也一样', '不用来回找', '一点就到', '随时都能用', '这点很加分', '用过都说好', '省时间', '体验更顺', '不折腾', '常用的都在'],
  bandTitle: ['正在热播', '本期主打', '编辑力荐在看', '热度最高的一部', '今天先看这部', '先从这一部开始', '这部最近很火', '编辑挑的一部', '热播中', '大家都在追这部'],
  bandSub: ['挑了一部高热的先给你,点开即看', '最近讨论最多的一部,直接开看', '不知道看什么,就从这部开始', '编辑挑的,点开就能播', '热度最高的放在最前面', '先看这部,后面还有一大排', '口碑不错的一部,先放这里', '点一下就能开始看'],
  revEyebrow: ['REVIEWS', 'VOICES', 'FEEDBACK', 'COMMENTS', 'USER SAY', '', ''],
};
const mini = (k, r) => pick(MINI[k], r);

// 关键词问答多答法(问法和答法都随机,同词不同站不撞)
function kwFaqs(k) {
  return [
    [[`${k}需要注册或下载吗?`, `${k}需要先注册吗?`, `用${k}要下载APP吗?`], [`不用,${k}打开网页就能看,注册只是方便收藏。`, `${k}网页直接用,不装APP也行,手机电脑都能打开。`]],
    [[`${k}是免费的吗?`, `${k}收费吗?`, `在${k}看要花钱吗?`], [`大部分内容免费,${k}不设复杂门槛,点开就能看。`, `基本免费,${k}的主要内容直接就能看。`]],
    [[`怎么在${k}找到想看的?`, `${k}内容这么多,怎么找?`, `在${k}怎么快速找内容?`], [`${k}按分类和标签排好了,点进对应栏目就能找到。`, `直接用${k}的搜索,或者从热门标签点进去,很快。`]],
    [[`${k}支持手机看吗?`, `手机能打开${k}吗?`, `${k}在手机上好用吗?`], [`可以,${k}对手机做了适配,竖屏横屏都顺手。`, `手机浏览器直接打开${k}就行,用起来和电脑一样顺。`]],
    [[`${k}多久更新一次?`, `${k}更新快吗?`, `${k}会经常上新吗?`], [`${k}每天都会整理上新,热门内容更新得更勤。`, `更新很勤,${k}基本每天都有新东西。`]],
  ];
}

module.exports = { kwFaqs, review, reviews, lead, leads, faq, mini, MINI, LEAD_A, LEAD_B };
