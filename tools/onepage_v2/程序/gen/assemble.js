// 拼装器 —— buildCtx(种子→所有选择+预生成内容) + render(拼整页)
// CLI: node assemble.js <domain> <keyword> <type> <host:@|www> > out.html
'use strict';
const fs = require('fs');
const C = require('./config');
const P = require('./pools');
const R = require('./render');
const S = require('./sections');
const SEO = require('./seo_pool');
const G = require('./textgrammar');
const SH = require('./shells');
const SP = require('./shellparts');
const TB = require('./type_blogger');
const TS = require('./title_style');
const FT = require('./footer');
const CR = require('./content_rich'); // 12-12 内容加厚:品牌长文/图文介绍/版块说明/使用指南 // 新版页尾(先只给 title_override.json 里 footer_v2:true 的站用) // 12-11 用户指定:标题「品牌：一句话」+ 描述两句真人介绍(学 51吃瓜网 写法) // 博主类型(品牌词是人名时)
const PRO = require('./pro');
const PRO3 = require('./pro3'); // 12-14 某分组 再加 5 套(neon/wall/brutal/tvguide/mono)
const PRO2 = require('./pro2'); // 12-12 另外 4 套整页手法 // 12-12 参考站(example.cn)风格整页排版,只给 pro_domains.txt 里的新站用
const PRO_SET = (() => { try { return new Set(fs.readFileSync(require('path').join(__dirname, 'pro_domains.txt'), 'utf8').split(/\s+/).filter(Boolean)); } catch (e) { return new Set(); } })();
const pick = C.pick, pickN = C.pickN, L = R.L;

const BIGS = ['1.8万+', '2.6万+', '3.2万+', '4.5万+', '5600+', '9800+', '12万+', '6.8万+', '2.1万+', '38万+', '56万+', '7200+'];
// 短标题卖点短语(「卖点短语 + 品牌」风格,如:热门漫画在线免费阅读 抖漫网)
const TITLEP = {
  视频: ['高清影视在线观看', '海量影视免费观看', '热播电影剧集在线看', '全网影视免费在线看', '高清电影电视剧在线观看', '热门影视免费追看', '最新大片在线观看', '高清视频在线免费看'],
  短剧: ['热门短剧在线免费观看', '竖屏短剧在线追看', '全集短剧免费在线看', '高清短剧在线观看', '每日更新短剧免费看', '热播微短剧在线追', '甜宠逆袭短剧在线看', '短剧全集免费观看'],
  vlog: ['精彩vlog在线观看', '生活日常视频在线看', '高清vlog免费观看', '原创生活视频在线看', '治愈日常vlog在线看', '旅行美食vlog在线看', '真实生活记录在线看', '精选vlog每日更新'],
  社区: ['热门话题社区在线逛', '兴趣社区在线交流', '资源分享社区在线逛', '同好社区每日更新', '精华内容社区在线看', '热帖话题在线围观'],
  动漫: ['热门动漫在线观看', '高清动漫番剧免费看', '新番动漫在线免费观看', '日本动漫在线看', '全集动漫免费在线看', '热血新番在线追看', '动漫番剧每日更新', '高清新番免费观看'],
  漫画: ['热门漫画在线免费阅读', '高清漫画在线免费看', '日韩漫画在线阅读', '全彩条漫免费阅读', '下拉式漫画在线看', '完结漫画一次看全', '热门韩漫日漫在线读', '高清漫画每日更新'],
  博主: TB.TITLEP,
  吃瓜: ['每日热瓜在线围观', '全网热点爆料在线看', '明星八卦吃瓜现场', '最新爆料在线围观', '娱乐热搜实时速递', '网红黑料吃瓜在线看'],
  图库: ['高清写真在线观看', '精选写真图集在线看', '高清组图每日上新', '清新写真在线浏览', '明星写真高清图集', '精美壁纸高清下载'],
};
const SECT = {
  categories: ['精选好内容,挑着看', '按口味排好,想看就看', '热门分类一站逛', '挑一个开始看', '分门别类,好找好看'],
  featured: ['编辑重点推荐', '本期精选', '值得一看的一个', '这个别错过'],
  rank: ['大家都在看', '本周最热', '人气一路走高', '热度实时排', '热度榜', '最近最火的几部', '排行一览', '人气排行', '本周大家在追', '热门排行'],
  features: ['看得顺手,才用得久', '为什么选我们', '四大亮点', '用着省心的几点', '几个用着顺手的地方', '我们做得比较好的几点', '常被夸的几个点', '这些地方挺省心', '看过的人都说好在哪', '简单说说优点'],
  reviews: ['编辑点评', '看点速记', '编辑推荐', '这几部值得看', '编辑手记', '看点整理'],
  cta: ['想看的,点开就在', '现在就开始', '马上进入看看', '别等了,进来看'],
  gaps: ['碎片时间也能看完', '随时随地,想看就看', '零门槛,点开即看'],
};

// 每排张数:按外壳/版式的列数取整行(以前 3~4 张,电脑上一排只占一半)
function perRow(shell, rowMode, img, r) {
  const manga = img === 'manga';
  if (shell === 'cinema') return 7;                       // 横滑海报 w-48,7 张铺满 1400
  if (shell === 'portal') return manga ? 5 : 4;            // lg:grid-cols-4/5
  if (shell === 'magazine') return 5;                      // 一大图 + 4 条
  if (shell === 'app') return r() > 0.5 ? 6 : 4;           // 两列,取偶数
  if (rowMode === 'shelf') return 6 + Math.floor(r() * 2); // 横滑
  if (rowMode === 'list') return r() > 0.5 ? 6 : 4;        // 两列列表
  if (rowMode === 'landscape') return 4;                   // 两列横图
  return manga ? 4 : (r() > 0.5 ? 6 : 3);                  // grid:photo 三列 / manga 四列
}

// 避让助手:尽量选到与 av 不同的值 / 与 avList 不重叠的 N 个
function diff(arr, r, av) { if (arr.length < 2 || av == null) return pick(arr, r); let v, g = 0; const k = x => JSON.stringify(x); do { v = pick(arr, r); } while (k(v) === k(av) && ++g < 10); return v; }
function diffN(arr, n, r, avList) { const av = new Set((avList || []).map(x => JSON.stringify(x))); const pref = arr.filter(x => !av.has(JSON.stringify(x))); return pickN(pref.length >= n ? pref : arr, n, r); }

// ===== 样式账本(12-11):最近上线页面用过的 外壳/首屏/皮肤/配色,新站挑用得最少的组合,同批+相邻几批不重样 =====
const STYLE_FILE = require('path').join(__dirname, 'style_ledger.json');
const STYLE_RECENT = (() => { try { return JSON.parse(fs.readFileSync(STYLE_FILE, 'utf8')); } catch (e) { return []; } })();
const STYLE_BASE = STYLE_RECENT.length; // 本进程新加的从这里往后,run_batch 成功后 saveStyles() 落盘
function commitStyle(ctx) { if (ctx && ctx.styleRec) STYLE_RECENT.push(ctx.styleRec); }
function saveStyles() { fs.writeFileSync(STYLE_FILE, JSON.stringify(STYLE_RECENT.slice(-300))); }
const CLASSIC_HEROES = (type, img) => type === '短剧' ? ['playervert', 'carousel', 'rankfirst', 'gridhero']
  : ['视频', '动漫', 'vlog', '博主'].includes(type) ? ['player', 'carousel', 'rankfirst', 'gridhero', 'full']
    : img === 'manga' ? ['shelf', 'split', 'carousel', 'rankfirst', 'gridhero'] : ['full', 'split', 'shelf', 'carousel', 'rankfirst', 'gridhero'];
function pickStyle(r, heroVariant, avoid, type, img) {
  const rec = STYLE_RECENT, n = rec.length;
  const last = k => rec.slice(Math.max(0, n - k));
  const L10 = last(10), L20 = last(20), L60 = last(60);
  let best = null, bestS = 1e9;
  for (const shell of SH.SHELLS) {
    if (avoid.shell && shell === avoid.shell) continue;            // www 跟 @ 外壳不同
    const heroes = shell === 'classic' ? CLASSIC_HEROES(type, img) : [0, 1, 2];
    for (const hero of heroes) {
      if (avoid.shellHero != null && shell === avoid.shell && hero === avoid.shellHero) continue;
      for (const skin of SH.skinsFor(shell)) {
        if (avoid.skin && skin === avoid.skin) continue;
        for (const color of C.COLORS) {
          if (avoid.colors && color.brand === avoid.colors.brand) continue;
          let s = 0;
          for (const x of L60) if (x.shell === shell && x.hero === hero) s += 6;   // 同外壳同首屏:最忌讳
          for (const x of L20) if (x.shell === shell && x.hero === hero) s += 100; // 12-11:同批+上一批里同外壳同首屏直接不许(第14批出现两次手机在右)
          for (const x of L10) if (x.shell === shell) s += 3;
          for (const x of L20) { if (x.skin === skin) s += 2; if (x.shell === shell && x.skin === skin) s += 4; }
          for (const x of L10) if (x.color === color.brand) s += 2;
          s += r() * 0.9; // 同分随机
          if (s < bestS) { bestS = s; best = { shell, hero: shell === 'classic' ? 0 : hero, classicHero: shell === 'classic' ? hero : null, skin, color }; }
        }
      }
    }
  }
  return best;
}

// 12-12 用户:「颜色变了但一眼还是同一个手法」→ 5 套整页手法(家族)轮换:card=卡片风 stream=影视App风 editorial=杂志风 sidebar=侧边栏门户风 bento=便当格风
const PRO_FAMS = { card: [0, 1, 2, 3], stream: [0, 1], editorial: [0, 1], sidebar: [0, 1], bento: [0, 1], neon: [0, 1], wall: [0, 1], brutal: [0, 1], tvguide: [0, 1], mono: [0, 1] };
function pickPro(r, avoid) {
  const rec = STYLE_RECENT.filter(x => x.shell === 'pro'), n = rec.length, L4 = rec.slice(Math.max(0, n - 4)), L10 = rec.slice(Math.max(0, n - 10)), L20 = rec.slice(Math.max(0, n - 20));
  const fam = x => String(x.hero).split(':')[0];
  let best = null, bs = 1e9;
  for (const f in PRO_FAMS) for (const hero of PRO_FAMS[f]) for (const pal of PRO.PAL_KEYS) for (const hdr of ['dark', 'light']) {
    if (avoid.pro && (f === avoid.pro.fam || pal === avoid.pro.pal)) continue; // www 跟 @ 整页手法、配色都不同
    const key = f + ':' + hero;
    let s = 0;
    for (const x of L20) if (x.hero === key && x.color === pal) s += 100;
    for (const x of L4) if (fam(x) === f) s += 20;    // 紧挨着的几页不撞同一手法
    for (const x of L10) { if (fam(x) === f) s += 4; if (x.hero === key) s += 3; if (x.color === pal) s += 2; if (x.skin === hdr) s += 1; }
    s += r() * 0.9;
    if (s < bs) { bs = s; best = { fam: f, hero, pal, hdr }; }
  }
  return best;
}
function buildCtx(domain, keyword, type, host, avoid, salt) {
  avoid = avoid || {};
  const T = C.TYPES[type]; if (!T) throw new Error('未知类型 ' + type);
  const seed = host + '.' + domain + '|' + keyword + (salt ? '#s' + salt : '');
  const sb = TS.shortBrand(keyword); // 正文里用短品牌(12-11:长关键词全称在页尾/FAQ 堆到 10% 密度)
  const r = C.rng(seed);
  const prefix = 'c' + R.hashAlpha(seed, 6);
  const sld = domain.split('.')[0];
  const base = host === 'www' ? `https://www.${domain}/` : `https://${domain}/`;
  let colors = diff(C.COLORS, r, avoid.colors);
  const font = diff(C.FONTS, r, avoid.font);
  const style = diff(C.STYLES, r, avoid.style);
  const titleFont = C.TITLE_FONTS[style.titleFont] || null;
  let skeleton = diff(C.SKELETONS, r, avoid.skeleton);
  const img = T.img, flavor = type;
  const VIDEO = new Set(['视频', '短剧', '动漫', 'vlog', '博主']);
  // 首屏不再"视频全是播放器" —— 各类型都在多种首屏里轮换,一眼就不同
  let heroVariant;
  if (type === '短剧') heroVariant = diff(['playervert', 'carousel', 'rankfirst', 'gridhero'], r, avoid.heroVariant);
  else if (VIDEO.has(type)) heroVariant = diff(['player', 'carousel', 'rankfirst', 'gridhero', 'full'], r, avoid.heroVariant);
  else heroVariant = img === 'manga'
    ? diff(['shelf', 'split', 'carousel', 'rankfirst', 'gridhero'], r, avoid.heroVariant)
    : diff(['full', 'split', 'shelf', 'carousel', 'rankfirst', 'gridhero'], r, avoid.heroVariant);
  const heroBg = diff(['aurora', 'cinema', 'blobs', 'sweep'], r, avoid.heroBg); // 首屏底色氛围
  // 整站外壳(门户/深色影院/侧边栏/原版);CC_SHELL 环境变量可指定某个站用哪套(出样用)
  let FORCE = {}; try { FORCE = JSON.parse(process.env.CC_SHELL || '{}'); } catch (e) {}
  // 12-11 用户:「同一批和相邻几批里一眼看不重样」→ 外壳+首屏+皮肤+配色 按最近用过的记录挑用得最少的组合
  const pk = pickStyle(r, heroVariant, avoid, type, img);
  const proOn = PRO_SET.has(domain);
  const pro = proOn ? pickPro(r, avoid) : null;
  // 出样用:CC_PRO='{"域名":"neon:0","www.域名":"wall:1"}' 指定整页家族+首屏
  if (pro) { let FP = {}; try { FP = JSON.parse(process.env.CC_PRO || '{}'); } catch (e) {} const fp = FP[(host === 'www' ? 'www.' : '') + domain]; if (fp) { const [ff, hh] = fp.split(':'); pro.fam = ff; pro.hero = +hh || 0; } }
  if (pro) { pro.look = require('./pro_extra').pickLook(r); pro.rad = pick(['16px', '14px', '20px', '12px'], r); pro.eyes = pickN(['TRENDING NOW', 'EDITOR’S PICKS', 'NEW RELEASES', 'HOT COLLECTION', 'MUST WATCH', 'FEATURED', 'JUST UPDATED', 'DAILY PICKS', 'TOP RATED', 'FRESH DROPS'], 6, r); if (img === 'manga' && pro.fam === 'card' && pro.hero === 1) pro.hero = 0; }
  const shell = pro ? 'pro' : (FORCE[(host === 'www' ? 'www.' : '') + domain] || pk.shell);
  const shellHero = pk.hero, skin = SH.skinsFor(shell).includes(pk.skin) ? pk.skin : 'plain';
  if (pk.classicHero) heroVariant = pk.classicHero;
  if (pk.color) colors = pk.color;
  const styleRec = pro ? { shell: 'pro', hero: pro.fam + ':' + pro.hero, skin: pro.hdr, color: pro.pal } : { shell, hero: shell === 'classic' ? heroVariant : shellHero, skin, color: colors.brand }; // 选中后 run_batch 调 commitStyle 记账
  if (shell !== 'classic') heroVariant = 'shell';   // 外壳自带首屏;视频站没播放器首屏会自动补播放器版块
  const sideDark = r() > 0.5;
  // 整站版式:网格 / 横向书架 / 列表 / 左图右文(让同类站也不像一个模子)
  const rowMode = diff(['grid', 'shelf', 'list', 'landscape'], r, avoid.rowMode);
  const cardVariant = diff(C.VARIANTS.card, r, avoid.cardVariant);
  const rankVariant = diff(C.VARIANTS.rank, r, avoid.rankVariant);
  const statVariant = diff(C.VARIANTS.stats, r, avoid.statVariant);
  const faqVariant = diff(C.VARIANTS.faq, r, avoid.faqVariant);
  const featVariant = diff(['grid', 'lefticon'], r, avoid.featVariant);
  const reviewVariant = diff(['figure', 'stack'], r, avoid.reviewVariant);

  const cats = diffN(P.BY_TYPE[type].cats, 4, r, avoid.cats);
  const featsRaw = diffN(P.BY_TYPE[type].feats, 4, r, avoid.feats);
  const feats = featsRaw.map(f => { const t = G.mini('featTail', r); return [f[0], t ? f[1] + ',' + t : f[1]]; });
  const featIcons = pickN(S.ICONS, 4, r);
  const heroSub = r() < 0.2 ? diff(P.BY_TYPE[type].heroSub, r, avoid.heroSub) : G.lead(type, r).replace(/。$/, ''); // 一半用碎片拼句

  // 卡片/榜单/更新(碎片语法,文本唯一度高)
  const cards = []; for (let i = 0; i < 10; i++) cards.push(P.cardItem(flavor, r, pick));
  const rankItems = []; { const seen = {}; let g = 0; while (rankItems.length < 10 && g++ < 60) { const it = P.cardItem(flavor, r, pick); if (!seen[it.title]) { seen[it.title] = 1; rankItems.push({ title: it.title, score: it.tag, tag: it.tag, genre: it.genre, status: it.status }); } } }
  const uN = T.unit;
  const TODAY = new Date(Date.now() + 8 * 3600e3).toISOString().slice(0, 10); // 北京时间当天:真实发布日期,不回填
  const dates = [TODAY, TODAY, TODAY, TODAY];
  const updateItems = dates.map((d, i) => {
    const it = cards[i];
    return { date: d, title: it.title, text: `${it.title}${pick(['上线', '更新', '补新'], r)}:${it.blurb}`, status: it.status, genre: it.genre };
  });

  // 评价(6~7 条,名字+日期),用具体好评池 + 扩充池 + 避让 @ 已用过的
  const reviewPool = (P.REVIEW_RICH[type] || []).concat(P.REVIEW_EXTRA[type] || [], P.BY_TYPE[type].review);
  const rvCount = 6 + Math.floor(r() * 2);
  const rvRaw = G.reviews(type, rvCount, r, avoid.reviews); // 碎片重组,跨站基本不重句
  // 编辑口吻:去掉冒充用户的片段(老用户/用了一阵子/会一直用下去…)
  const USERV = /老用户|朋友推荐|用了一阵子|用了很久|一直用|会一直|试了几次|本来随便看看|收藏很久|比之前用的|之前用的|说实话|意外惊喜|推荐给|安利给|身边|我[^们]|没什么可挑/;
  const rvBodies = rvRaw.map(b => { const segs = b.replace(/[。！!]+$/, '').split(/[,，]/).map(x => x.trim()).filter(x => x && !USERV.test(x)); return segs.length ? segs.join('，') + '。' : ''; }).filter(Boolean);
  const nicks = rvBodies.map(() => pick(['编辑点评', '看点', '编辑推荐', '小编说'], r)); // 不编用户昵称
  const rvDates = rvBodies.map(() => TODAY);
  // 短品牌(2~4字)在正文里占比偏低:给部分好评自然带上品牌名,把密度拉进 2%~5%
  const kwLen = L(keyword), kwExtra = kwLen <= 2 ? 6 : kwLen === 3 ? 3 : 0; // 小标题/榜单已带品牌词(12-11),正文补的少一点
  const RV_KW = pickN([`在${sb}看了一阵子,`, `${sb}用了挺久,`, `一直在${sb}看,`, `${sb}收藏好久了,`, `朋友推荐的${sb},`, `第一次用${sb},`], 6, r);
  const strip = b => b.replace(/^(用了一阵子|说实话|朋友推荐来的|收藏很久了|老用户了|本来随便看看|试了几次),/, '');
  const reviews = rvBodies.map((b, i) => ({ body: (i < Math.ceil(kwExtra / 2) && !b.includes(sb)) ? RV_KW[i % RV_KW.length] + strip(b) : b, name: nicks[i], date: rvDates[i] }));

  const faqPool = P.BY_TYPE[type].faq.concat(P.FAQ_EXTRA[type] || []);
  // 关键词 FAQ 多模板(@/www、同词两站错开,降撞车)
  const KWFAQ = [
    [`${keyword}需要注册或下载吗?`, `在${keyword}大部分内容点开即看,无需下载;想参与互动再注册即可。`],
    [`${keyword}是免费的吗?`, `${keyword}绝大多数内容都免费在线看,没有复杂门槛。`],
    [`怎么在${keyword}找到想看的?`, `用${keyword}顶部的分类和搜索,按口味一筛,想看的马上就到。`],
    [`${keyword}支持手机看吗?`, `${keyword}电脑手机都适配,随时随地想看就看,进度还能多端同步。`],
    [`${keyword}多久更新一次?`, `${keyword}保持稳定上新,隔三差五就有新内容,收藏起来不断档。`],
  ];
  const kwFaqIdx = (typeof avoid.kwFaqIdx === 'number') ? (avoid.kwFaqIdx + 1 + Math.floor(r() * (KWFAQ.length - 1))) % KWFAQ.length : Math.floor(r() * KWFAQ.length);
  const kwFull = (sb !== keyword && !/[-_|｜·\s]/.test(keyword)) ? keyword : sb; // 正文里需要完整关键词的几处用它
  const kwV = G.kwFaqs(kwFull)[kwFaqIdx];
  const kwFaq = [pick(kwV[0], r), pick(kwV[1], r)]; // 问法/答法各随机
  const faqRaw = diffN(faqPool, 4 + Math.floor(r() * 2), r, avoid.faqs);
  const faqs = [kwFaq, ...faqRaw.map(f => G.faq(f, r))]; // 问法/答尾随机(页面与JSON-LD同源)

  const statData = [[pick(['1080P', '高清', '蓝光', '原图'], r), '画质'], [pick(['手机', '平板', '电脑', '多端'], r), '支持设备'], [pick(['0.5~2', '1~2', '0.75~2'], r) + '倍', '倍速'], [pick(['每日', '每周', '持续'], r), '更新节奏']]; // 只写能力,不编库存量和用户数

  const rating = '', ratingCount = '';
  const revNote = pick(['编辑看完后写的几句话', '编辑整理的看点', '看过之后的几条记录', '编辑挑出来的亮点'], r);
  const heroNote = pick(['每日更新', '持续收录', '按题材整理', '分类清楚'], r);

  const DM = P.DIM[type] || P.DIM.视频;
  // 热门关键词标签:真实维度词(日漫/韩漫/国产漫画…)+ 品牌词
  const tags = [...pickN(DM.tags, Math.min(8, DM.tags.length), r), sb];

  // 相关频道聚合:每组一个真实维度词 + 3 条长尾(韩漫高清在线免费看 / 蓝光日漫 / 韩漫在线观看)
  const chanWords = pickN(DM.chan, Math.min(6, DM.chan.length), r);
  const channelGroups = chanWords.map(w => {
    const sufs = pickN(P.CHAN_SUFFIX, 2, r);
    const pre = pick(P.CHAN_PREFIX, r);
    return { title: w, links: [w + sufs[0], pre + w, w + sufs[1]] };
  });

  // 6-8 个带图版块(真实维度名,每个一排封面卡,带题材/话数/状态/评分)
  const leadPool = P.SECTSUB[type] || P.SECTSUB.视频;
  const dimCount = 5 + Math.floor(r() * 2); // 5~6(少一点重复的海报排)
  const dimNames = pickN(DM.sections, Math.min(dimCount, DM.sections.length), r);
  const dimLeads = G.leads(type, dimNames.length, r); // 每个版块导语都不同(碎片拼)
  { const kl = L(keyword), ex = kl <= 2 ? 3 : kl === 3 ? 1 : 0; for (let i = 0; i < Math.min(ex, dimLeads.length); i++) { const j = (i * 2 + 1) % dimLeads.length; if (!dimLeads[j].includes(sb)) dimLeads[j] = pick([`在${sb},`, `${sb}里`], r) + dimLeads[j]; } }
  // 「大图+文字列表」版块位置随机(12-11:以前固定第3/第6个,每站一样),1~2 个
  const spotAt = new Set([1 + Math.floor(r() * 3)]); if (dimNames.length >= 6 && r() > 0.4) spotAt.add([...spotAt][0] >= 3 ? 5 : 4 + Math.floor(r() * 2));
  const dimRows = dimNames.map((name, i) => {
    const form = spotAt.has(i) ? 'spot' : 'row'; // 不全是一排排海报
    const per = form === 'spot' ? 5 : perRow(shell, rowMode, img, r); // 张数刚好铺满一整行(电脑上右边不留空)
    const rc = []; for (let k = 0; k < per; k++) rc.push(P.cardItem(flavor, r, pick));
    const variant = (i % 3 === 1) ? 'landscape' : 'cover';
    // 小标题带品牌词(第1、3个版块):「玩偶姐姐最新作品」而不是光秃秃的「最新作品」
    const nm = (i === 0 || (i === 2 && L(sb) <= 4)) && L(sb) <= 6 && !name.includes(sb) ? sb + name : name; // 长品牌(蝴蝶在线观看视频)少加,免得品牌词扎堆
    return { id: 'd' + i, name: nm, lead: dimLeads[i], variant, form, cards: rc };
  });
  dimRows.forEach((d, i) => { d.lead = (d.lead || '').replace(/[。.]?$/, '。') + CR.leadExtra({ r, type, sb, keyword }, d, i); }); // 每个版块多一段说明(前两段带品牌)
  // 骨架分区打散:早区(导航/播放器)→ 中区(榜单/数据/好评插在卡片之间)→ 晚区(标签墙/频道)→ 问答/CTA
  // 既每站不同、又读着顺,不露"乱排"马脚
  const shuffle = (arr, rr) => { const a = arr.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rr() * (i + 1));[a[i], a[j]] = [a[j], a[i]]; } return a; };
  const dimIds = dimRows.map(d => d.id);
  const OPT = ['stats', 'updates', 'features', 'channels', 'tagwall', 'catnav'];
  const optPick = diffN(OPT, 3 + Math.floor(r() * 3), r, avoid.optBlocks); // 可选大板块挑 3~5 个
  const hasCta = r() > 0.4;
  const isVideoType = VIDEO.has(type);
  const heroHasPlayer = heroVariant === 'player' || heroVariant === 'playervert';
  // 早区:分类导航(进门即见)+ 视频站没抽到播放器首屏则补一个播放器板块
  const early = [];
  if (optPick.includes('catnav')) early.push('catnav');
  if (isVideoType && !heroHasPlayer) early.push('playerband');
  // 中区:rank/好评必含 + 中区可选(数据/更新/特色),插在卡片行之间
  const midBlocks = shuffle(['rank', 'reviews', ...optPick.filter(x => ['stats', 'updates', 'features'].includes(x))], r);
  const mid = []; let si = 0, i = 0;
  while (i < dimIds.length) {
    const take = 1 + (r() > 0.45 ? 1 : 0);
    for (let k = 0; k < take && i < dimIds.length; k++, i++) mid.push(dimIds[i]);
    if (si < midBlocks.length) mid.push(midBlocks[si++]);
  }
  while (si < midBlocks.length) mid.push(midBlocks[si++]);
  // 晚区:标签墙 / 相关频道(偏页脚性质,放靠后)
  const late = shuffle(optPick.filter(x => ['tagwall', 'channels'].includes(x)), r);
  // 12-12 内容加厚:about 放进中区前段、showcase 随机插进中区、guide 放问答前
  { const k = Math.min(mid.length, 1 + Math.floor(r() * 2)); mid.splice(k, 0, 'about'); const k2 = Math.min(mid.length, 4 + Math.floor(r() * Math.max(1, mid.length - 4))); mid.splice(k2, 0, 'showcase'); }
  skeleton = ['hero', ...early, ...mid, ...late, 'guide', 'faq', ...(hasCta ? ['cta'] : [])];
  const optBlocks = optPick; // 供 @/www 避让 + 指纹

  const secTitles = {};
  for (const k in SECT) secTitles[k] = pick(SECT[k], r);
  // 内容版块用命名池(完结套本/连载更新/编辑推荐…),4 个互不相同
  const named = pickN(P.NAMEDSEC[type] || P.NAMEDSEC.视频, 4, r);
  secTitles.categories = named[0];
  secTitles.featured = named[1];
  secTitles.grid = named[2];
  secTitles.masonry = named[3];
  secTitles.intro = `关于${keyword}`;
  secTitles.rank = (L(sb) <= 4 ? sb : '') + pick(['热门排行', '人气排行', '本周排行', '热度排行'], r); // 榜单标题也带品牌词
  secTitles.channels = pick(P.COMMON.channelsName, r);

  // 标题:短标题(卖点+品牌[+网])与词库长标题 混用,@/www 错开
  const seo = SEO.pickSEO(type, keyword, r, { title: avoid.poolTitle, desc: avoid.poolDesc });
  const seoCat = seo.cat;
  // 品牌词一律最左 + 后接优化卖点;短标题(品牌_卖点)与词库长标题混用,@/www错开
  const bene = diff(TITLEP[type] || TITLEP.视频, r, avoid.titlePhrase);
  const shortTitle = `${keyword}${pick(['_', '·', ' | '], r)}${bene}`;
  let poolTitle = seo.title; // 8类目词库本就品牌打头
  if (L(poolTitle) > 30 || L(poolTitle) < 8 || poolTitle.indexOf(keyword) !== 0) poolTitle = shortTitle; // 极端/品牌不在最左则回退短标题
  // 只有有对口词库的类型才用长标题;社区/vlog 无对口库→一律用类型正确的短标题(避免标题与版块口径打架)
  const POOL_OK = new Set(['视频', '短剧', '动漫', '漫画', '吃瓜', '图库']);
  let titleStyle;
  if (!POOL_OK.has(type)) titleStyle = 1;
  else titleStyle = (typeof avoid.titleStyle === 'number') ? (1 - avoid.titleStyle) : (r() > 0.5 ? 1 : 0); // 1=短 0=词库;@/www错开
  let title = titleStyle ? shortTitle : poolTitle;
  // 12-11 用户嫌标题太简陋 → 「丰富标题」:品牌 + 卖点 + 具体题材/内容 + 动作(学 51吃瓜网 那种三段式,22~34 字,不堆下划线)
  {
    const tg = (P.DIM[type] || P.DIM.视频).tags.filter(t => !bene.includes(t) && !t.includes(keyword));
    const [tA, tB, tC] = pickN(tg, 3, r);
    const TXT = new Set(['社区', '吃瓜', '漫画', '图库']); // 不是看视频的站,不说「免费观看/高清在线看」
    const actA = pick(TXT.has(type) ? ['持续更新', '每日上新', '天天更新'] : ['持续更新', '高清在线看', '每日上新', '免费观看', '天天更新'], r), actB = pick(['一站看全', '随点随看', '全部收录', '一页逛完'], r);
    const tB2 = POOL_OK.has(type) ? !titleStyle : host === 'www'; // @/www 一个用「 - 」式一个用「·」式
    const cand = !tB2
      ? [`${keyword} - ${bene} | ${tA}与${tB}${actA}`]
      : [`${keyword}·${bene} | ${tA}、${tB}、${tC}${actB}`, `${keyword}·${bene} | ${tA}、${tB}${actB}`];
    const ok = cand.find(t => L(t) >= 20 && L(t) <= 34);
    if (ok) title = ok;
  }
  const titlePhrase = bene; // 兼容返回字段/避让
  // 描述:承接标题(品牌打头 + 标题卖点 + 真实维度词),结尾/句式打散(避免跨站一字不差)
  const dmTags3 = pickN((P.DIM[type] || P.DIM.视频).tags, 3, r);
  const Q1 = ['高清流畅不卡顿、手机电脑都能看', '画质高清、多端续看不卡', '清晰流畅、电脑手机都适配', '蓝光画质、随点随播', '加载快不卡、横竖屏都顺'];
  const Q2 = ['每日持续更新、追更不断档', '资源天天上新、追更不停', '新内容每天补、不断档', '更新够勤、随时有新货', '稳定上新、收藏不迷路'];
  const Q3 = ['点开即看无需下载', '随点随看、免注册', '打开就能看、零门槛', '想看就看、不用等', '一键直达、看个够'];
  const q1 = pick(['社区', '吃瓜'].includes(type) ? ['加载快不卡、手机电脑都顺手', '页面清爽、手机刷着顺', '打开快、横竖屏都顺'] : Q1, r), q2 = pick(Q2, r), q3 = pick(Q3.filter(x => !(q1.includes('随点') && x.includes('随点'))), r), d3 = dmTags3.join('、');
  const descTpls = [
    `${keyword}汇集${d3}等资源,${bene},${q1};${q2},${q3}。`,
    `${keyword}精选${d3}等内容,${bene},${q2},${q1},${q3}。`,
    `${keyword}每日上新${d3}等,${bene},${q1},${q3},${q2}。`,
    `${keyword}一站收录${d3}等,${bene},${q3},${q1},${q2}。`,
  ];
  let desc = pick(descTpls, r);
  const DESC_ID = {
    视频: [`专注高清影视的在线观看站`, `按题材和热度整理`, `热播新片上线当天补进片库`],
    短剧: [`热门短剧追剧站`, `按题材和完结状态整理`, `热门剧每天多更、新集不断档`],
    vlog: [`生活vlog视频站`, `按场景和时段整理`, `新的日常片段隔天就更`],
    社区: [`同好交流社区`, `按板块和热度整理`, `精华帖每天整理置顶`],
    动漫: [`新番与经典动漫番剧站`, `按季度和题材整理`, `新番按跟播节奏每周更新`],
    漫画: [`韩漫日漫国漫在线阅读站`, `按题材和连载状态整理`, `连载作品日更不断档`],
    吃瓜: [`全网热点爆料吃瓜站`, `按热度和时间线整理`, `新瓜随时补进时间线`],
    图库: [`高清写真图集站`, `按风格和主题整理`, `新合集每天准点上新`],
    博主: [`作品合集站`, `按发布时间从早到新整理`, `新作上线当天补进合集`],
  }[type];
  if (DESC_ID) {
    const rich = [
      `${keyword}是${DESC_ID[0]},${DESC_ID[1]},${d3}分类排好,${DESC_ID[2]},${q1},${q3}。`,
      `${keyword}${DESC_ID[0]}:${d3}${DESC_ID[1]},${DESC_ID[2]};${q1},${q3}。`,
    ].filter(x => L(x) >= 60 && L(x) <= 92);
    if (rich.length) desc = rich[host === 'www' ? rich.length - 1 : 0];
  }
  if (L(desc) > 92) desc = desc.slice(0, 90) + '。';
  // 最终用「一句话」标题和描述(用户 12-11 定:更喜欢这种);@/www 句式错开
  const ts = TS.make(type, keyword, r, avoid.ts);
  desc = ts.desc;
  // 12-11 用户最终定的标题:「品牌 长尾词 - 品牌网」(品牌必须左置),@/www 长尾错开
  const lt = TS.longTitle(type, keyword, r, avoid.lt);
  title = lt.title;
  // 12-20 用户(V2 新批次):标题 15~20 字、描述 50~70 字,@/www 错开;run_batch 对 gen/pair_batches.txt 里的批次设 CC_TDK_V2=1
  let st = null, sd = null;
  if (process.env.CC_TDK_V2 === '1') { st = TS.shortTitle(type, keyword, r, avoid.st); sd = TS.shortDesc(type, keyword, r, avoid.sd); title = st.title; desc = sd.desc; }
  let footerV2 = true; // 新版页尾,新站默认
  // 用户亲自指定的标题(gen/title_override.json:域名→{www,@}),优先于自动生成
  try { const ov = JSON.parse(fs.readFileSync(require('path').join(__dirname, 'title_override.json'), 'utf8'))[domain]; if (ov && ov[host]) title = ov[host]; if (ov && ov['desc_' + host]) desc = ov['desc_' + host]; if (ov && ov.footer_v2) footerV2 = true; } catch (e) {}
  const ogDesc = desc.slice(0, 55);
  const twDesc = desc.slice(0, 55);
  const keywords = [keyword, ...cats.slice(0, 2), ...T.native.slice(0, 2)].join(',');
  const footDesc = `${sb}把${cats.slice(0, 3).join('、')}按口味排好,${pick(T.native, r)}每日更新,随时随地想看就看。`;
  const footNote = G.mini('footNote', r) || '内容持续更新'; // 不再带品牌(品牌密度)

  // 导航:前几个带图维度版块 + 榜单 + 好评 + 常见问题
  const firstId = 'd0';
  const navCand = [
    ...dimRows.slice(0, 4).map(d => ({ id: d.id, label: d.name })),
    { id: 'rank', label: pick(P.COMMON.rankName, r) },
    { id: 'reviews', label: pick(['编辑点评', '看点'], r) },
    { id: 'faq', label: '常见问题' },
  ];
  const seenNav = {}; const navSections = navCand.filter(s => s.id && !seenNav[s.id] && (seenNav[s.id] = 1));

  const eyebrow = pick(P.COMMON.eyebrow, r), eyebrow2 = pick(P.COMMON.eyebrow, r);
  const badgeTail = pick(['每日更新', '持续更新', '今日已更新', '实时更新', '每天上新', '刚刚更新', '天天有新', '', ''], r);
  const ldOrder = 1 + Math.floor(r() * 3);
  const hasContact = r() > 0.5;

  return {
    domain, keyword, sb, kwFull, type, img, flavor, host, base, seed, r, prefix, sld, logoText: (sld.replace(/[^a-z]/gi, '').slice(0, 2) || 'ST').toUpperCase(),
    brandSub: (sld.toUpperCase().slice(0, 10)) + ' · ' + (R.LATIN[type] || 'SITE'),
    colors, font, titleFont, style, skeleton, optBlocks, heroVariant, heroBg, rowMode, cardVariant, rankVariant, statVariant, faqVariant, featVariant, reviewVariant,
    cats, feats, featsRaw, featIcons, heroSub, cards, rankItems, updateItems, reviews, faqs, faqRaw, statData, rating, ratingCount, revNote, heroNote, tags, channelGroups, dimRows,
    st, sd, secTitles, title, titlePhrase, titleStyle, kwFaqIdx, desc, ogDesc, twDesc, keywords, footDesc, footNote, firstId, navSections,
    eyebrow, eyebrow2, badgeTail, rankName: pick(P.COMMON.rankName, r), updatesName: pick(P.COMMON.updatesName, r),
    statsName: pick(P.COMMON.statsName, r), channelsName: secTitles.channels, btnPrimary: pick(P.COMMON.btnPrimary, r),
    ts: { ti: ts.ti, s1i: ts.s1i, s2i: ts.s2i }, lt: { lti: lt.lti, lt: lt.lt }, footerV2,
    pro, ldOrder, hasContact, shell, shellHero, skin, styleRec, sideDark, ...(() => {
      const big = (shell === 'pro' && img !== 'manga') || (shell === 'portal' || shell === 'cinema' || heroVariant === 'full' || heroVariant === 'split') && img !== 'manga';
      const [w, h] = (shell === 'app' || (shell === 'cinema' && shellHero === 1)) ? [600, 800] : big ? [1600, 900] : (img === 'manga' ? [600, 800] : [800, 450]); // App型手机框=竖图;杂志/侧边栏=中图(都不占Xtasy横图)
      return { ogImage: `https://picsum.photos/seed/${prefix}-hero/${w}/${h}`, ogW: w, ogH: h };
    })(),
  };
}

function render(ctx) {
  // 12-12 发现:pro 版面渲染时还在用 ctx.r 随机挑小标题/排法,同一个 ctx 每 render 一次出来都不一样 →
  // run_batch 量的查重/品牌密度跟最后部署的不是同一版(成年人快手vlog 量 5.1% 上线 5.9%)。每次渲染从同一个种子重开,保证同 ctx 永远同一页
  if (ctx.shell === 'pro') { ctx.r = C.rng(ctx.seed + '#render'); return ctx.pro.fam === 'card' ? PRO.render(ctx) : (PRO3[ctx.pro.fam] || PRO2[ctx.pro.fam])(ctx); }
  let softToggle = false;
  ctx._secN = 0;
  const shelled = ctx.shell && ctx.shell !== 'classic';
  const body = ctx.skeleton.map(name => {
    if (name === 'hero') return shelled ? SH.hero(ctx) : S.hero(ctx);
    if (/^d\d+$/.test(name)) { softToggle = !softToggle; const row = ctx.dimRows[+name.slice(1)]; return SP.section('dimrow', ctx, row) || S.dimrow(ctx, row, softToggle); }
    if (name === 'catnav' || name === 'reviews') { const x = SP.section(name, ctx); if (x !== null) return x; }
    softToggle = !softToggle;
    switch (name) {
      case 'categories': return S.categories(ctx, softToggle);
      case 'grid': return S.grid(ctx);
      case 'featured': return S.featured(ctx);
      case 'masonry': return S.masonry(ctx);
      case 'intro': return S.intro(ctx);
      case 'steps': return S.steps(ctx);
      case 'gaps': return S.gaps(ctx);
      case 'rank': return S.rank(ctx);
      case 'features': return S.features(ctx);
      case 'stats': return S.stats(ctx);
      case 'updates': return S.updates(ctx);
      case 'reviews': return S.reviews(ctx, softToggle);
      case 'faq': return S.faq(ctx);
      case 'cta': return S.cta(ctx);
      case 'channels': return S.channels(ctx);
      case 'tagwall': return S.tagwall(ctx);
      case 'catnav': return S.catnav(ctx);
      case 'playerband': return S.playerband(ctx);
      case 'about': return CR.about(ctx);
      case 'showcase': return CR.showcase(ctx);
      case 'guide': return CR.guide(ctx);
      default: return '';
    }
  }).join('\n\n');
  return `${R.head(ctx).replace('</style>', SH.css(ctx) + '\n</style>')}
<body class="antialiased ${SH.bodyClass(ctx)}">

${shelled ? SH.nav(ctx) : R.nav(ctx)}
${SH.mainOpen(ctx)}
${body}

${ctx.footerV2 ? FT.footer(ctx) : (SP.section('footer', ctx) || S.footer(ctx))}
${SH.mainClose(ctx)}

${S.menuScript(ctx)}

${S.jsonld(ctx)}
</body>
</html>`;
}

// 结构指纹(骨架顺序+各版式)—— 跨站轮换用
function fingerprint(ctx) {
  return [ctx.shell, ctx.shellHero, ctx.skin, ctx.skeleton.join(','), (ctx.optBlocks || []).join('+'), ctx.dimRows.map(d => d.name).join('>'), ctx.heroVariant, ctx.heroBg, ctx.rowMode, ctx.cardVariant, ctx.rankVariant, ctx.statVariant, ctx.faqVariant, ctx.featVariant, ctx.reviewVariant].join('|');
}

// 成对生成:www 强制避开 @ 的骨架/配色/各版式/字体/风格/文案
function buildPair(domain, keyword, type, salt) {
  const at = buildCtx(domain, keyword, type, '@', null, salt);
  const avoid = {
    pro: at.pro, shell: at.shell, skeleton: at.skeleton, optBlocks: at.optBlocks, colors: at.colors, heroVariant: at.heroVariant, heroBg: at.heroBg, rowMode: at.rowMode, cardVariant: at.cardVariant,
    rankVariant: at.rankVariant, statVariant: at.statVariant, faqVariant: at.faqVariant, featVariant: at.featVariant, reviewVariant: at.reviewVariant, style: at.style, font: at.font, skin: at.skin, shellHero: at.shellHero,
    reviews: at.reviews.map(x => x.body), faqs: at.faqRaw, feats: at.featsRaw, cats: at.cats, heroSub: at.heroSub,
    poolTitle: at.title, poolDesc: at.desc, st: at.st && { key: at.st.key, title: at.st.title }, sd: at.sd && { s1i: at.sd.s1i, desc: at.sd.desc }, ts: at.ts, lt: at.lt, titleStyle: at.titleStyle, titlePhrase: at.titlePhrase, kwFaqIdx: at.kwFaqIdx,
  };
  const www = buildCtx(domain, keyword, type, 'www', avoid, salt);
  return { at, www };
}

module.exports = { buildCtx, buildPair, render, fingerprint, saveStyles, commitStyle, STYLE_RECENT };

if (require.main === module) {
  const [domain, keyword, type, host] = process.argv.slice(2);
  process.stdout.write(render(buildCtx(domain, keyword, type, host || '@')));
}
