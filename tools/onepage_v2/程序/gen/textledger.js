// 句子账本 —— 记录每个已上线站用过的句子(去品牌词),生成新站时挑跟已上线站重复最少的版本
// 用法: node gen/textledger.js seed       从计划表里所有已上线域名(@+www)抓线上页面建账
//       node gen/textledger.js stat       看账本里被最多站用过的句子
'use strict';
const fs = require('fs');
const path = require('path');
const FILE = path.join(__dirname, 'text_ledger.json');

const visible = h => h.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<style[\s\S]*?<\/style>/g, ' ').replace(/<head[\s\S]*?<\/head>/, ' ');
// 拆句:按标签边界和句末标点切开;去品牌词、数字、空白;只留 ≥8 个汉字的句子
function sentences(html, keyword) {
  const out = new Set();
  for (let seg of visible(html).split(/<[^>]+>|[。!！?？;；\n]/)) {
    seg = seg.replace(/&[a-z#0-9]+;/gi, '');
    if (keyword) seg = seg.split(keyword).join('');
    seg = seg.replace(/[0-9０-９.\-:%★+]/g, '').replace(/\s+/g, '').replace(/^[,，、:：·]+|[,，、:：·]+$/g, '');
    if ((seg.match(/[一-龥]/g) || []).length >= 8) out.add(seg);
  }
  return [...out];
}

let DB = null;
function load() { if (DB) return DB; try { DB = JSON.parse(fs.readFileSync(FILE, 'utf8')); } catch (e) { DB = { sites: {}, count: {} }; } return DB; }
function save() { fs.writeFileSync(FILE, JSON.stringify(DB)); }

// 重复分:这页里有多少句已经被 ≥1 个别的站用过(越小越好)
function reuse(html, keyword, selfHost) {
  const db = load(); let n = 0, worst = 0;
  for (const s of sentences(html, keyword)) {
    let c = db.count[s] || 0;
    if (selfHost && db.sites[selfHost] && db.sites[selfHost].includes(s)) c--; // 重建同一站时不算自己
    if (c > 0) n++;
    if (c > worst) worst = c;
  }
  return { n, worst };
}
// 记账:某个站(host)上线后的句子;同一 host 重记会先扣掉旧账
function commit(host, html, keyword) {
  const db = load();
  for (const s of db.sites[host] || []) { db.count[s] = (db.count[s] || 1) - 1; if (db.count[s] <= 0) delete db.count[s]; }
  const ss = sentences(html, keyword);
  db.sites[host] = ss;
  for (const s of ss) db.count[s] = (db.count[s] || 0) + 1;
}

module.exports = { sentences, reuse, commit, load, save, FILE };

if (require.main === module) {
  const cmd = process.argv[2];
  if (cmd === 'seed') {
    const https = require('https');
    const PLAN = path.join(__dirname, '..', 'batch_plan.tsv');
    const rows = fs.readFileSync(PLAN, 'utf8').trim().split(/\r?\n/).slice(1).map(l => l.split('\t'));
    const get = u => new Promise(r => https.get(u, { headers: { 'User-Agent': 'Mozilla/5.0' }, timeout: 20000 }, s => { let d = ''; s.setEncoding('utf8'); s.on('data', x => d += x); /* 12-12 不设编码会把被分块切开的汉字解成乱码 */ s.on('end', () => r(s.statusCode === 200 ? d : '')); }).on('error', () => r('')));
    const dec = x => x.replace(/&#x([0-9a-f]+);/gi, (m, g) => String.fromCodePoint(parseInt(g, 16))).replace(/&#(\d+);/g, (m, g) => String.fromCodePoint(+g));
    (async () => {
      DB = { sites: {}, count: {} };
      const jobs = []; for (const c of rows) { if (!/^(new|atonly|done)$/.test(c[6]) && !/^\d+$/.test(c[7])) continue; jobs.push(['www.' + c[1], c[2]], [c[1], c[2]]); }
      let i = 0, ok = 0;
      await Promise.all(Array.from({ length: 6 }, async () => { while (i < jobs.length) { const [h, kw] = jobs[i++]; const html = dec(await get('https://' + h + '/')); if (html) { commit(h, html, kw); ok++; } } }));
      save(); console.log('建账完成:', ok, '页,', Object.keys(DB.count).length, '种句子');
    })();
  } else if (cmd === 'stat') {
    const db = load(); const top = Object.entries(db.count).sort((a, b) => b[1] - a[1]).slice(0, 25);
    console.log('页数', Object.keys(db.sites).length, '句子', Object.keys(db.count).length); top.forEach(([s, c]) => console.log(String(c).padStart(4), s.slice(0, 50)));
  } else console.log('用法: node gen/textledger.js seed|stat');
}
