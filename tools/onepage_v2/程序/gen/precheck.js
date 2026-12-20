#!/usr/bin/env node
// 上线前预查:本地生成(不部署)→ 跟线上所有已上线页面比文字重复(6字片段,去品牌词)
// 用法: node gen/precheck.js <批次号>   (批次需已在计划表里)
'use strict';
const fs = require('fs'), https = require('https'), path = require('path');
const { buildPair, render } = require('./assemble');
const PLAN = path.join(__dirname, '..', 'batch_plan.tsv');
const B = process.argv[2];
const all = fs.readFileSync(PLAN, 'utf8').replace(/^﻿/, '').trim().split(/\r?\n/).slice(1).map(l => l.split('\t')).map(c => ({ dom: c[1], kw: c[2], type: c[4], st: c[6], batch: c[7] }));
const rows = all.filter(r => r.batch === B), old = all.filter(r => /^\d+$/.test(r.batch) && +r.batch < +B);
const dec = x => x.replace(/&#x([0-9a-f]+);/gi, (m, g) => String.fromCodePoint(parseInt(g, 16))).replace(/&#(\d+);/g, (m, g) => String.fromCodePoint(+g));
const vis = h => h.replace(/<head[\s\S]*?<\/head>/, '').replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');
const zh = (h, kw) => (vis(h.split(kw).join(' ')).match(/[一-龥]/g) || []).join('');
const ng = s => { const x = new Set(); for (let i = 0; i + 6 <= s.length; i++) x.add(s.slice(i, i + 6)); return x; };
const jac = (a, b) => { let i = 0; for (const x of a) if (b.has(x)) i++; return i / (a.size + b.size - i || 1); };
// 12-16:timeout 选项只发事件不掐连接,连接卡死会让整个预查永远挂住 → 加 30 秒硬上限,超时就掐断、按抓不到处理
const get = u => new Promise(r => { const req = https.get(u, { headers: { 'User-Agent': 'Mozilla/5.0' }, timeout: 20000 }, s => { let d = ''; s.setEncoding('utf8'); s.on('data', x => d += x); /* 12-12 不设编码会把被分块切开的汉字解成乱码 */ s.on('end', () => { clearTimeout(T); r(s.statusCode === 200 ? d : ''); }); s.on('error', () => r('')); }); const T = setTimeout(() => { r(''); req.destroy(); }, 30000); req.on('timeout', () => req.destroy()); req.on('error', () => { clearTimeout(T); r(''); }); });
(async () => {
  const O = []; let i = 0; const jobs = old.flatMap(r => (r.st === 'atonly' ? [r.dom] : ['www.' + r.dom, r.dom]).map(h => [h, r.kw]));
  await Promise.all(Array.from({ length: 8 }, async () => { while (i < jobs.length) { const [h, kw] = jobs[i++]; const t = await get('https://' + h + '/'); if (t) O.push({ h, V: ng(zh(dec(t), kw)) }); } }));
  const N = [];
  // 12-12:建站时 run_batch 会试多个版本、挑跟已上线页面(+本批前面的站)重复 <17% 的那版;预查也按同样方式挑,不然只看第 0 版会误拦(第28批 51看片↔51看片·在线版)
  for (const r of rows) {
    let pick = null;
    for (let salt = 0; salt < 30; salt++) {
      const p = buildPair(r.dom, r.kw, r.type, salt), A = ng(zh(render(p.at), r.kw)), W = ng(zh(render(p.www), r.kw));
      let m = 0; for (const o of O.concat(N)) { if (o.h === r.dom || o.h === 'www.' + r.dom) continue; m = Math.max(m, jac(A, o.V), jac(W, o.V)); }
      if (!pick || m < pick.m) pick = { m, A, W };
      if (m < 0.17) break;
    }
    N.push({ h: r.dom, V: pick.A }, { h: 'www.' + r.dom, V: pick.W });
  }
  let worst = 0, over = 0, sum = 0, n = 0;
  for (let a = 0; a < N.length; a++) for (const b of N.slice(a + 1).concat(O)) { const s = jac(N[a].V, b.V) * 100; sum += s; n++; if (s > worst) worst = s; if (s >= 20) { over++; if (over <= 8) console.log(`  ${s.toFixed(1)}%  ${N[a].h} ↔ ${b.h}`); } }
  console.log(`第${B}批预查:新页面 ${N.length} 个,对比老页面 ${O.length} 个;平均 ${(sum / n).toFixed(1)}%,最高 ${worst.toFixed(1)}%,超 20% 的 ${over} 对`);
})();
