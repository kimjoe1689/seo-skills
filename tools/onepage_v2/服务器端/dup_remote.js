// 12-16 在 141 服务器上直接读网页文件比重复(不再把 1100 多个页面从 https 拉回本机,快很多)
// 输入(stdin JSON): { mine:[{host,root,kw}], old:[{host,root,kw}], th }   输出: { mineFound, oldFound, missing:[host], pairs:[[a,b,s]] }(s>=th)
// 算法跟 gate.js 完全一样:实体解码 → 去 script/style/标签 → 去品牌词 → 只留汉字 → 6 字片段 → Jaccard
'use strict';
const fs = require('fs');
const dec = x => x.replace(/&#x([0-9a-f]+);/gi, (m, g) => String.fromCodePoint(parseInt(g, 16))).replace(/&#(\d+);/g, (m, g) => String.fromCodePoint(+g));
const vis = h => h.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');
const zh = (h, kw) => (vis(kw ? h.split(kw).join(' ') : h).match(/[一-龥]/g) || []).join('');
const ng = (s, n) => { const x = new Set(); for (let i = 0; i + n <= s.length; i++) x.add(s.slice(i, i + n)); return x; };
const jac = (a, b) => { let i = 0; for (const x of a) if (b.has(x)) i++; return i / (a.size + b.size - i || 1); };
const inp = JSON.parse(fs.readFileSync(0, 'utf8')), th = inp.th || 0, missing = [];
// 按 nginx 配置找每个 host 实际的网站目录(跟访客/蜘蛛看到的是同一个文件)
const VH = '/www/server/panel/vhost/nginx', ROOT = {};
for (const f of fs.readdirSync(VH).filter(f => f.endsWith('.conf'))) {
  for (const blk of fs.readFileSync(VH + '/' + f, 'utf8').split(/\bserver\s*\{/)) {
    const sn = ((blk.match(/server_name\s+([^;]+);/) || [, ''])[1]).trim().split(/\s+/).filter(Boolean);
    const rt = [...blk.matchAll(/^\s*root\s+([^;]+);/gm)].map(m => m[1].trim()).find(r => !/acme/.test(r));
    if (rt) for (const h of sn) if (!ROOT[h]) ROOT[h] = rt;
  }
}
const load = list => list.map(p => { try { if (!ROOT[p.host]) throw 0; return { host: p.host, dom: p.dom, V: ng(zh(dec(fs.readFileSync(ROOT[p.host] + '/index.html', 'utf8')), p.kw), 6) }; } catch (e) { missing.push(p.host); return null; } }).filter(Boolean);
if (inp.dump) { // 12-17 生成时用:把所有线上页面「去品牌词后的汉字串」整份给本机,本机自己比(跟体检同一算法)
  const out = {}; for (const p of inp.old) { try { if (!ROOT[p.host]) throw 0; out[p.host] = zh(dec(fs.readFileSync(ROOT[p.host] + '/index.html', 'utf8')), p.kw); } catch (e) { missing.push(p.host); } }
  fs.writeSync(1, JSON.stringify({ pages: out, missing })); process.exit(0); // 用同步写:管道下 stdout.write 后直接 exit 会被截断
}
const mine = load(inp.mine), old = load(inp.old), pairs = [];
for (let i = 0; i < mine.length; i++) for (const b of mine.slice(i + 1).concat(old)) {
  const s = jac(mine[i].V, b.V) * 100; if (s >= th) pairs.push([mine[i].host, b.host, +s.toFixed(2)]);
}
const hashes = {}; if (inp.hashes) for (const p of mine.concat(old)) hashes[p.host] = require("crypto").createHash("md5").update([...p.V].sort().join("")).digest("hex");
process.stdout.write(JSON.stringify({ mineFound: mine.length, oldFound: old.length, missing, pairs, hashes }));
