// 12-17 查重底库:线上所有页面(gen/build/live_zh.json,由 dup_client.dump 从 141 拉)→ 6 字片段集合;算法跟体检 gate.js 一样
'use strict';
const fs = require('fs'), path = require('path');
const vis = h => h.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');
const dec = x => x.replace(/&#x([0-9a-f]+);/gi, (m, g) => String.fromCodePoint(parseInt(g, 16))).replace(/&#(\d+);/g, (m, g) => String.fromCodePoint(+g));
const zh = (h, kw) => (vis(kw ? dec(h).split(kw).join(' ') : dec(h)).match(/[一-龥]/g) || []).join('');
const ng = s => { const x = new Set(); for (let i = 0; i + 6 <= s.length; i++) x.add(s.slice(i, i + 6)); return x; };
const jac = (a, b) => { const [s1, s2] = a.size < b.size ? [a, b] : [b, a]; let i = 0; for (const x of s1) if (s2.has(x)) i++; return i / (a.size + b.size - i || 1); };
function load(exclude) {
  const P = JSON.parse(fs.readFileSync(path.join(__dirname, 'build', 'live_zh.json'), 'utf8'));
  return Object.entries(P).filter(([h]) => !exclude || !exclude.has(h.replace(/^www\./, ''))).map(([host, t]) => ({ host, dom: host.replace(/^www\./, ''), V: ng(t) }));
}
function maxSim(V, base, dom) { let m = 0, who = ''; for (const o of base) { if (o.dom === dom) continue; const j = jac(V, o.V) * 100; if (j > m) { m = j; who = o.host; } } return { m, who }; }
module.exports = { zh, ng, jac, load, maxSim, pageV: (html, kw) => ng(zh(html, kw)) };
