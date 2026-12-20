#!/usr/bin/env node
// 自动排计划:从域名名单里挑出还没做的,按关键词判类型,10 个一批排进计划表
// 用法: node gen/plan_next.js <名单txt> [--from=6] [--size=10] [--write]
//   不带 --write 只打印预览;带 --write 才追加进 batch_plan.tsv
'use strict';
const fs = require('fs');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const PLAN = path.join(ROOT, 'batch_plan.tsv');

const argv = process.argv.slice(2);
const src = argv.find(a => !a.startsWith('--'));
const opt = k => (argv.find(a => a.startsWith('--' + k + '=')) || '').split('=')[1];
if (!src) { console.error('用法: node gen/plan_next.js <名单txt> [--from=6] [--size=10] [--write]'); process.exit(1); }
const SIZE = +(opt('size') || 10);

// 不建的域名/品牌(涉未成年等,硬拒)
const BLOCK = /幼|萝|学生|校园|未成年|童|少女|(^|[^0-9])1[0-7]\s*[-~到至]\s*1[0-9]([^0-9]|$)|1[0-7]岁|未满/; // 12-11:年龄段「16-18」也拦
const unblock = s => s.replace(/菠萝/g, ''); // 菠萝是水果不算「萝」(用户 12-11 确认糖心菠萝/菠萝TV 要建);域名里的 boluo 不含「萝」字不受影响

// 像人名/博主名的词(用户 12-11:我自己判断,出计划时标出来给他看)
const PERSON = /姐姐|妹妹|小姐姐|女神|御姐|宝贝|宝宝|老师|主播|博主|网红|酱$|学姐|哥哥/;
// 类型判定(按建站指令顺序,补了几条之前定过的口径):
// 社区/论坛明写 → 吃瓜/黑料/爆料 → "大赛"类投稿站算社区 → 动漫/番/次元 → 漫剧/短剧 → 漫画/漫 → 图库/写真 → vlog → 其余算视频
function typeOf(kw) {
  const k = kw.toLowerCase();
  if (/社区|论坛|贴吧|圈子/.test(kw)) return '社区';
  if (/吃瓜|黑料|爆料|51cg/.test(k)) return '吃瓜';
  if (/大赛/.test(kw)) return '社区';
  if (/动漫|番|次元/.test(kw)) return '动漫';
  if (/漫剧|短剧/.test(kw)) return '短剧';
  if (/漫画|漫|绘/.test(kw)) return '漫画';
  if (/图库|写真|图集|壁纸/.test(kw)) return '图库';
  if (/vlog|logo/.test(k)) return 'vlog';
  if (PERSON.test(kw)) return '博主'; // 12-11:人名/博主名(玩偶姐姐)→ 内容写「她的作品合集」,出计划时标出来给用户确认
  return '视频';
}
// 判得不太准、建议人看一眼的
const unsure = kw => /大赛|绘|cg|动漫.*漫画|漫画.*动漫|短视频.*大赛/.test(kw.toLowerCase());

const planTxt = fs.readFileSync(PLAN, 'utf8').replace(/^﻿/, '');
const planRows = planTxt.trim().split(/\r?\n/).slice(1).map(l => l.split('\t'));
const done = new Set(planRows.map(c => c[1]));
let idx = Math.max(0, ...planRows.map(c => +c[0] || 0));
let batch = +(opt('from') || (Math.max(0, ...planRows.map(c => +c[7] || 0)) + 1));

const lines = fs.readFileSync(src, 'utf8').replace(/^﻿/, '').split(/\r?\n/);
const out = [], skipped = [];
for (const l of lines) {
  const c = l.split('\t').map(x => x.trim());
  const di = c.findIndex(x => /^[a-z0-9-]+\.[a-z.]+$/i.test(x));
  if (di < 1) continue;
  const domain = c[di].toLowerCase(), ip = c.find(x => /^\d+\.\d+\.\d+\.\d+$/.test(x)) || '';
  // 用户人工指定(gen/plan_override.json  域名 → {kw 换关键词, type 指定类型})
  const ov = (() => { try { return JSON.parse(fs.readFileSync(path.join(__dirname, 'plan_override.json'), 'utf8'))[domain] || {}; } catch (e) { return {}; } })();
  const kw = ov.kw || c[0];
  if (done.has(domain)) continue;
  if (BLOCK.test(unblock(kw)) || BLOCK.test(domain.replace(/\.cn$/, ''))) { skipped.push(`${domain}(${kw}) 涉未成年/敏感,不建`); continue; }
  const type = ov.type || typeOf(kw);
  out.push({ domain, kw, ip, type, img: (type === '动漫' || type === '漫画') ? 'manga' : 'photo', unsure: unsure(kw) });
}
out.forEach((r, i) => { r.idx = ++idx; r.batch = batch + Math.floor(i / SIZE); });

console.log(`还没做的: ${out.length} 条,排成 ${Math.ceil(out.length / SIZE)} 批(第 ${batch} ~ ${batch + Math.ceil(out.length / SIZE) - 1} 批)`);
for (const r of out) console.log(`  第${r.batch}批  ${r.domain.padEnd(18)} ${r.type.padEnd(4)} ${r.kw}${r.type === '博主' ? '   ← 像人名/博主名,按「作品合集」写,请确认' : r.unsure ? '   ← 类型请确认' : ''}`);
if (skipped.length) { console.log('跳过不建:'); skipped.forEach(s => console.log('  ' + s)); }
const cnt = {}; out.forEach(r => cnt[r.type] = (cnt[r.type] || 0) + 1); console.log('类型分布:', JSON.stringify(cnt));

if (argv.includes('--write')) {
  const add = out.map(r => [r.idx, r.domain, r.kw, r.ip, r.type, r.img, 'new', r.batch].join('\t')).join('\n');
  fs.writeFileSync(PLAN + '.bak_' + Date.now(), planTxt);
  fs.writeFileSync(PLAN, planTxt.replace(/\s*$/, '\n') + add + '\n');
  console.log(`已写入计划表(原表已备份): ${PLAN}`);
} else console.log('(预览;确认后加 --write 写入计划表)');
