// SEO 标题/描述池 —— 接用户 8 类目库(赢家公式),〔KW〕=品牌,描述去掉(当前域名)
'use strict';
const fs = require('fs');
const DIR = require('path').join(__dirname, 'kw');
const FILES = { 视频: '视频类', 影院: '影院类', 动漫: '动漫与新番类', 漫画: '漫画专属主题', 短剧: '短剧与AI短剧类txt', 吃瓜: '吃瓜爆料', 图库: '图库与写真类', 综艺: '综艺与纪录片类' };

const CACHE = {};
function parse(cat) {
  const lines = fs.readFileSync(`${DIR}/${FILES[cat]}.txt`, 'utf8').split(/\r?\n/);
  let mode = null, seg = '';
  const titles = [], descs = [];
  for (const ln of lines) {
    const s = ln.trim();
    if (!s) continue;
    if (/^#{3,}/.test(s)) {
      if (/描述库/.test(s)) { mode = 'd'; }
      else if (/标题库/.test(s)) { mode = 't'; seg = (s.match(/标题库-?([^\s#]*)/) || ['', ''])[1]; }
      else mode = null;
      continue;
    }
    if (mode === 't') titles.push({ seg, text: s });
    else if (mode === 'd') descs.push(s);
  }
  return { titles, descs };
}
function load(cat) { return CACHE[cat] || (CACHE[cat] = parse(cat)); }

// 我的类型 + 品牌词 → 8 类目
function categoryFor(type, keyword) {
  if (type === '漫画') return '漫画';
  if (type === '动漫') return '动漫';
  if (type === '短剧') return '短剧';
  if (type === '吃瓜') return '吃瓜';
  if (type === '图库') return '图库';
  if (type === '综艺') return '综艺';
  // 视频/vlog/社区:按品牌词细分
  if (/影院|影视|剧场|剧院|放映厅|影业|传媒|院线|电影/.test(keyword)) return '影院';
  if (/吃瓜|黑料|爆料|瓜/.test(keyword)) return '吃瓜';
  return '视频';
}
const clean = (s, kw) => s.replace(/〔KW〕/g, kw).replace(/（当前域名）|\(当前域名\)/g, '');

// 取标题/描述(seed 轮选 + @/www 错开 avoid)
function pickSEO(type, keyword, r, avoid) {
  avoid = avoid || {};
  const cat = categoryFor(type, keyword);
  const pool = load(cat);
  // 短剧:品牌含 AI 用 AI短剧段,否则短剧段
  let titles = pool.titles;
  if (cat === '短剧') {
    const ai = /ai|AI|Ai/.test(keyword);
    const want = ai ? 'AI短剧' : '短剧';
    const sub = titles.filter(t => t.seg === want);
    if (sub.length) titles = sub;
  }
  const pickFrom = (arr, av) => {
    const avoidable = av != null && arr.length > 1;
    let v, g = 0;
    do { v = arr[Math.floor(r() * arr.length)]; } while (avoidable && v === av && ++g < 12);
    return v;
  };
  const title = clean(pickFrom(titles.map(t => t.text), avoid.title), keyword).trim();
  const desc = clean(pickFrom(pool.descs, avoid.desc), keyword).trim();
  return { cat, title, desc };
}

module.exports = { pickSEO, categoryFor, load };
