#!/usr/bin/env node
// 12-14 用户:「你自己每做一批自己全面的检查好」→ ship 之外再独立复查一遍线上(不信 ship 自己的结论)
// 用法: node gen/bcheck.js <批次>
// 查:https 200 / http→https 301 / 证书域名 / 统计号对 / 标题 H1 存在 / 无 undefined NaN / 有 Tailwind / 禁用字眼
//     版面家族分布(@≠www) / 141 上免转名单 + 永不推送黑名单 + 不在推送名单 + 不会被分流
'use strict';
const fs = require('fs'), path = require('path'), https = require('https'), http = require('http'), tls = require('tls'), cp = require('child_process');
const ROOT = path.resolve(__dirname, '..');
const b = process.argv[2];
const plan = fs.readFileSync(path.join(ROOT, 'batch_plan.tsv'), 'utf8').replace(/^\uFEFF/, '').trim().split(/\r?\n/).slice(1).map(l => l.split('\t'));
const doms = plan.filter(c => c[7] === String(b)).map(c => c[1]);
if (!doms.length) { console.log('第', b, '批没有域名'); process.exit(1); }
const TJ = JSON.parse(fs.readFileSync(path.join(__dirname, 'tongji_map.json'), 'utf8'));
const HOLD = (() => { try { return JSON.parse(fs.readFileSync(path.join(__dirname, 'tongji_hold.json'), 'utf8')); } catch (e) { return {}; } })();
const OLDB = (() => { try { return fs.readFileSync(path.join(__dirname, 'old_batches.txt'), 'utf8').split(/\s+/).includes(String(b)); } catch (e) { return false; } })(); // 12-16 老程序批次
const PAIRP = true; // 分发包:默认 V2
const SAMEP = (() => { try { return fs.readFileSync(path.join(__dirname, 'same_page_batches.txt'), 'utf8').split(/\s+/).includes(String(b)); } catch (e) { return false; } })(); // 12-17 @ 和 www 同一页的批次
const BAN = /预警|深夜|幼|萝|学生|校园|未成年|少女|仙侠|玄幻|摆拍|福利/;
const get = (u, mod) => new Promise(res => { const q = mod.get(u, { timeout: 20000, headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36' } }, s => { let d = ''; s.setEncoding('utf8'); s.on('data', x => d += x); s.on('end', () => res({ code: s.statusCode, loc: s.headers.location || '', body: d })); }); q.on('timeout', () => q.destroy(new Error('timeout'))); q.on('error', e => res({ code: 0, err: e.message, body: '' })); });
const cert = h => new Promise(res => { const s = tls.connect(443, h, { servername: h, timeout: 15000 }, () => { const c = s.getPeerCertificate(); s.end(); const alt = String(c.subjectaltname || ''); res({ ok: alt.includes('DNS:' + h), days: Math.round((new Date(c.valid_to) - Date.now()) / 864e5) }); }); s.on('error', e => res({ ok: false, err: e.message })); s.on('timeout', () => { s.destroy(); res({ ok: false, err: 'timeout' }); }); });
(async () => {
  const probs = [], fam = {};
  for (const d of doms) {
    for (const h of [d, 'www.' + d]) {
      let r = await get(`https://${h}/`, https); if (r.code !== 200) { await new Promise(z => setTimeout(z, 1500)); r = await get(`https://${h}/`, https); }
      if (r.code !== 200) { probs.push(`${h} https 打不开(${r.code || r.err})`); continue; }
      const html = r.body, f = (html.match(/antialiased c\w+-x c\w+-(\w+)/) || [])[1] || 'card';
      fam[h] = f;
      if (HOLD[d]) { if (/hm\.js\?/.test(html)) probs.push(`${h} 用户说先不挂统计,但挂上了`); } // 12-16 第65~69批:等用户发话再挂
      else if ((TJ[d] || require('./pkg_config').TONGJI_DEFAULT) && !html.includes('hm.js?' + (TJ[d] || require('./pkg_config').TONGJI_DEFAULT))) probs.push(`${h} 统计号不对/没挂`);
      if ((html.match(/hm\.js\?/g) || []).length > 1) probs.push(`${h} 统计挂了不止一个`);
      if (!/<title>[^<]{6,}<\/title>/.test(html)) probs.push(`${h} 没有标题`);
      if (!/<h1[\s>]/.test(html)) probs.push(`${h} 没有 H1`);
      if (!/--tw-/.test(html)) probs.push(`${h} 没有 Tailwind 样式`);
      { const rt = (html.match(/<title>([^<]*)<\/title>/) || [, ''])[1], rm = [...html.matchAll(/<meta\s+name="(?:keywords|description)"\s+content="([^"]*)"/gi)].map(m => m[1]);
        if (PAIRP) { const HAN = /[\u4e00-\u9fff\u3400-\u4dbf]/; let n = 0, e = 0; for (const v of [rt, ...rm]) { for (const ch of v.replace(/&#\d+;/g, '')) if (HAN.test(ch)) n++; for (const m of v.matchAll(/&#(\d+);/g)) if (HAN.test(String.fromCodePoint(+m[1]))) { n++; e++; } }
          const p = n ? e / n * 100 : 0; if (p < 45 || p > 65) probs.push(`${h} TDK转码比例${p.toFixed(1)}%(要45~65%)`);
          const dt = rt.replace(/&#(\d+);/g, (m, x) => String.fromCodePoint(+x)), dd = ((html.match(/<meta\s+name="description"\s+content="([^"]*)"/i) || [, ''])[1]).replace(/&#(\d+);/g, (m, x) => String.fromCodePoint(+x));
          if ([...dt].length < 15 || [...dt].length > 20) probs.push(`${h} 标题${[...dt].length}字(要15~20)`); if ([...dd].length < 50 || [...dd].length > 70) probs.push(`${h} 描述${[...dd].length}字(要50~70)`); }
        else if ([rt, ...rm].some(s => /[^\x00-\x7f]/.test(s))) probs.push(`${h} TDK没转码`); } // 12-14 用户:TDK 必须转码
      const txt = html.replace(/&#(\d+);/g, (m, n) => String.fromCodePoint(+n)).replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');
      if (/undefined|NaN|\[object/.test(txt)) probs.push(`${h} 页面里有 undefined/NaN`);
      const bw = (txt.match(new RegExp(BAN.source, 'g')) || []).filter(w => !(w === '萝' && /菠萝/.test(txt)));
      if (bw.length) probs.push(`${h} 禁用字眼:${[...new Set(bw)].join(',')}`);
      const hz = (txt.match(/[\u4e00-\u9fa5]/g) || []).length; if (!OLDB && hz < 1800) probs.push(`${h} 汉字偏少 ${hz}`);
      const h80 = await get(`http://${h}/`, http); if (!(h80.code === 301 && h80.loc.startsWith('https://'))) probs.push(`${h} http 没 301 到 https(${h80.code})`);
      const c = await cert(h); if (!c.ok) probs.push(`${h} 证书不对(${c.err || '域名不匹配'})`); else if (c.days < 60) probs.push(`${h} 证书只剩 ${c.days} 天`);
    }
    if (!OLDB && !SAMEP && fam[d] && fam[d] === fam['www.' + d]) probs.push(`${d} @ 和 www 用了同一套版面(${fam[d]})`);
  }
  // 蜘蛛池三查(config.json spiderPool=true 才查)
  const hosts = doms.flatMap(d => [d, 'www.' + d]);
  if (require('./pkg_config').SPIDER_POOL) {
  const py = `import json,sqlite3,sys
sys.path.insert(0,'/www/server/spider-monitor')
hs=sys.argv[1:]
ex=set(json.load(open('/www/server/spider-monitor/data/flow-policy.json'))['excluded_hosts'])
nv=set(open('/www/server/spider-monitor/data/cc_never_target.txt').read().split())
c=sqlite3.connect('file:/www/server/spider-monitor/data/pool.db?mode=ro',uri=True)
tg=' '.join(str(x) for x in c.execute('select * from settings').fetchone())
import pool_policy as P
print('NOEX',[h for h in hs if h not in ex]);print('NONV',[h for h in hs if h not in nv]);print('INTG',[h for h in hs if '//'+h+'/' in tg]);print('DIV',[h for h in hs if P.source_class(h) is not None])`;
  const r = cp.spawnSync('ssh', ['-i', require('./pkg_config').KEY, '-p', require('./pkg_config').PORT, '-o', 'ConnectTimeout=20', require('./pkg_config').HOST, `cd /www/server/spider-monitor && python3 - ${hosts.join(' ')}`], { input: py, encoding: 'utf8', timeout: 120000 });
  const out = r.stdout || '';
  const lst = k => { const m = out.match(new RegExp(k + ' \\[(.*)\\]')); return m ? m[1] : null; };
  for (const [k, msg] of [['NOEX', '不在免转名单'], ['NONV', '不在永不推送黑名单'], ['INTG', '在推送名单里(不允许!)'], ['DIV', '会被蜘蛛池分流']]) { const v = lst(k); if (v === null) probs.push('蜘蛛池检查没跑成:' + (r.stderr || out).slice(-200)); else if (v.trim()) probs.push(`${msg}:${v}`); }
  }
  const cnt = {}; Object.values(fam).forEach(f => cnt[f] = (cnt[f] || 0) + 1);
  console.log(`BCHECK 第${b}批 ${doms.length}域 ${hosts.length}页 | 版面:${JSON.stringify(cnt)} | 问题 ${[...new Set(probs)].length}`);
  [...new Set(probs)].forEach(x => console.log('  ✗ ' + x));
  process.exit(probs.length ? 1 : 0);
})();
