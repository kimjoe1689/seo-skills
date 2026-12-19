#!/usr/bin/env node
// 通用词库/来路工具（Node 18+，无第三方依赖）
//
//   node kwtools.mjs referrers <报表.csv|.tsv> [--min-ip 300] [--exclude a.com,b.com] [--out f]
//       解析统计后台导出的来路域名报表，筛 IP > 阈值，剔除搜索引擎/统计域名，按 IP 降序
//       输出: 域名\tIP
//   node kwtools.mjs titles <域名列表> [--concurrency 16] [--timeout 15] [--out f]
//       PC UA 抓首页 <title>，先 https 后 http，自动跟随跳转，识别 UTF-8/GBK
//       输出: 域名\t最终URL\t状态\t标题
//   node kwtools.mjs dedup <新词文件> --against <旧文件1,旧文件2,...> [--suffixes 全集,合集,...] [--out f]
//       按第一列关键词去重：完全重复、或去掉后缀后与旧词同根（旧词换后缀）都剔除
//       输出: 保留行原样；剔除明细写到 stderr
//   node kwtools.mjs homecheck <URL列表> [--concurrency 16] [--out f]
//       检查每个 URL 所在域名根路径是否是独立首页（根路径可访问、不跳到深层详情页、标题与详情页不同）
//       输出: URL\t首页状态\t说明
//
// 列表文件：每行一项，# 开头为注释，多列时取第一列（Tab 分隔）。

import fs from 'node:fs';

const PC_UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
const DEFAULT_EXCLUDE = [
  'baidu.com', 'so.com', 'sogou.com', 'sm.cn', 'bing.com', 'google.com', 'google.com.hk',
  'toutiao.com', 'yandex.ru', 'yahoo.com', 'duckduckgo.com', 'cnzz.com', 'umeng.com',
  'cnzz.net', 'hm.baidu.com', '51.la', 'la.com',
];
const DEFAULT_SUFFIXES = [
  '在线观看', '在线阅读', '最新地址', '作品集', '原创视频', '全集', '合集', '视频', 'vlog',
  '短剧', '韩漫', '漫画', '官网', '网站', '网',
];

// ---------- 通用 ----------
function parseArgs(argv) {
  const pos = [], opt = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const k = a.slice(2);
      const v = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true;
      opt[k] = v;
    } else pos.push(a);
  }
  return { pos, opt };
}
function readText(file) {
  const buf = fs.readFileSync(file);
  // 报表常见 UTF-8(带/不带BOM)、UTF-16LE、GBK
  if (buf[0] === 0xff && buf[1] === 0xfe) return new TextDecoder('utf-16le').decode(buf);
  try { return new TextDecoder('utf-8', { fatal: true }).decode(buf).replace(/^\uFEFF/, ''); }
  catch { return new TextDecoder('gbk').decode(buf); }
}
function readList(file) {
  return readText(file).split(/\r?\n/).map(l => l.trim()).filter(l => l && !l.startsWith('#'))
    .map(l => l.split('\t')[0].trim());
}
function emit(lines, out) {
  const text = lines.join('\n') + (lines.length ? '\n' : '');
  if (out && out !== true) { fs.writeFileSync(out, '\uFEFF' + text, 'utf8'); console.error(`已写入 ${out}（${lines.length} 行）`); }
  else process.stdout.write(text);
}
async function pool(items, n, fn) {
  const res = new Array(items.length); let i = 0;
  await Promise.all(Array.from({ length: Math.min(n, items.length) }, async () => {
    while (i < items.length) { const k = i++; res[k] = await fn(items[k], k); }
  }));
  return res;
}
function normDomain(s) {
  return s.trim().toLowerCase().replace(/^[a-z]+:\/\//, '').replace(/[\/?#].*$/, '').replace(/:\d+$/, '');
}
function isExcluded(d, list) {
  return list.some(x => d === x || d.endsWith('.' + x));
}

// ---------- referrers ----------
function splitRow(line, sep) {
  if (sep === '\t') return line.split('\t').map(s => s.trim());
  const out = []; let cur = '', q = false;
  for (let i = 0; i < line.length; i++) {
    const c = line[i];
    if (q) { if (c === '"') { if (line[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += c; }
    else if (c === '"') q = true;
    else if (c === ',') { out.push(cur.trim()); cur = ''; }
    else cur += c;
  }
  out.push(cur.trim()); return out;
}
function cmdReferrers(pos, opt) {
  const lines = readText(pos[0]).split(/\r?\n/).filter(l => l.trim());
  const sep = lines.some(l => l.includes('\t')) ? '\t' : ',';
  const rows = lines.map(l => splitRow(l, sep));
  const hi = rows.findIndex(r => r.some(c => /^ip(数)?$/i.test(c.replace(/\s/g, ''))));
  if (hi < 0) throw new Error('找不到 IP 列表头，请确认报表含 "IP" 列');
  const head = rows[hi];
  const ipCol = head.findIndex(c => /^ip(数)?$/i.test(c.replace(/\s/g, '')));
  let dCol = head.findIndex(c => /来路|来源|域名|referr|domain/i.test(c));
  if (dCol < 0) dCol = 0;
  const minIp = Number(opt['min-ip'] ?? 300);
  const exclude = DEFAULT_EXCLUDE.concat(opt.exclude && opt.exclude !== true ? opt.exclude.split(',').map(normDomain) : []);
  const agg = new Map();
  for (const r of rows.slice(hi + 1)) {
    const d = normDomain(r[dCol] || '');
    const ip = Number(String(r[ipCol] || '').replace(/[,\s]/g, ''));
    if (!d || !d.includes('.') || !Number.isFinite(ip)) continue;
    if (isExcluded(d, exclude)) continue;
    agg.set(d, (agg.get(d) || 0) + ip);
  }
  const out = [...agg].filter(([, ip]) => ip > minIp).sort((a, b) => b[1] - a[1]).map(([d, ip]) => `${d}\t${ip}`);
  emit(out, opt.out);
}

// ---------- titles ----------
function decodeHtml(buf, ctype) {
  let cs = (/charset=([\w-]+)/i.exec(ctype || '') || [])[1];
  if (!cs) {
    const head = new TextDecoder('latin1').decode(buf.subarray(0, 4096));
    cs = (/<meta[^>]+charset=["']?([\w-]+)/i.exec(head) || [])[1];
  }
  cs = (cs || 'utf-8').toLowerCase();
  if (cs === 'gb2312' || cs === 'gb18030') cs = 'gbk';
  try { return new TextDecoder(cs, { fatal: cs === 'utf-8' }).decode(buf); }
  catch { return new TextDecoder('gbk').decode(buf); }
}
function extractTitle(html) {
  const m = /<title[^>]*>([\s\S]*?)<\/title>/i.exec(html);
  if (!m) return '';
  return m[1].replace(/\s+/g, ' ').trim()
    .replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"')
    .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n)).replace(/&#x([\da-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16)));
}
async function fetchPage(url, timeoutSec) {
  const ctl = new AbortController(); const t = setTimeout(() => ctl.abort(), timeoutSec * 1000);
  try {
    const r = await fetch(url, { redirect: 'follow', signal: ctl.signal, headers: { 'User-Agent': PC_UA, 'Accept': 'text/html,*/*', 'Accept-Language': 'zh-CN,zh;q=0.9' } });
    const buf = new Uint8Array(await r.arrayBuffer());
    const html = decodeHtml(buf, r.headers.get('content-type'));
    return { ok: true, status: r.status, url: r.url, title: extractTitle(html) };
  } catch (e) { return { ok: false, status: 0, url, title: '', err: e.name === 'AbortError' ? 'timeout' : (e.cause?.code || e.message) }; }
  finally { clearTimeout(t); }
}
async function fetchHome(domain, timeoutSec) {
  let last;
  for (const scheme of ['https', 'http']) {
    last = await fetchPage(`${scheme}://${domain}/`, timeoutSec);
    if (last.ok && last.status < 400) return last;
  }
  return last;
}
async function cmdTitles(pos, opt) {
  const domains = [...new Set(readList(pos[0]).map(normDomain).filter(Boolean))];
  const conc = Number(opt.concurrency ?? 16), to = Number(opt.timeout ?? 15);
  let done = 0;
  const res = await pool(domains, conc, async d => {
    const r = await fetchHome(d, to);
    if (++done % 20 === 0) console.error(`… ${done}/${domains.length}`);
    return `${d}\t${r.url}\t${r.ok ? r.status : 'ERR:' + r.err}\t${r.title}`;
  });
  emit(res, opt.out);
}

// ---------- dedup ----------
function stem(kw, suffixes) {
  let s = kw.toLowerCase().replace(/\s+/g, '');
  let changed = true;
  while (changed) {
    changed = false;
    for (const suf of suffixes) {
      if (s.length > suf.length && s.endsWith(suf.toLowerCase())) { s = s.slice(0, -suf.length); changed = true; }
    }
  }
  return s;
}
function cmdDedup(pos, opt) {
  if (!opt.against || opt.against === true) throw new Error('需要 --against 旧词文件（逗号分隔）');
  const suffixes = (opt.suffixes && opt.suffixes !== true ? opt.suffixes.split(',') : DEFAULT_SUFFIXES)
    .sort((a, b) => b.length - a.length);
  const oldExact = new Map(), oldStem = new Map();
  for (const f of opt.against.split(',')) {
    for (const kw of readList(f)) { oldExact.set(kw, f); oldStem.set(stem(kw, suffixes), `${kw} @ ${f}`); }
  }
  const lines = readText(pos[0]).split(/\r?\n/).filter(l => l.trim() && !l.startsWith('#'));
  const keep = [], seenStem = new Map(); let nExact = 0, nSuffix = 0, nSelf = 0;
  for (const line of lines) {
    const kw = line.split('\t')[0].trim(); const st = stem(kw, suffixes);
    if (oldExact.has(kw)) { nExact++; console.error(`[重复] ${kw}  ← ${oldExact.get(kw)}`); continue; }
    if (oldStem.has(st)) { nSuffix++; console.error(`[换后缀] ${kw}  ← ${oldStem.get(st)}`); continue; }
    if (seenStem.has(st)) { nSelf++; console.error(`[本批同根] ${kw}  ← ${seenStem.get(st)}`); continue; }
    seenStem.set(st, kw); keep.push(line);
  }
  console.error(`共 ${lines.length}：保留 ${keep.length}，重复 ${nExact}，换后缀 ${nSuffix}，本批同根 ${nSelf}`);
  emit(keep, opt.out);
}

// ---------- homecheck ----------
async function cmdHomecheck(pos, opt) {
  const urls = readList(pos[0]).map(u => /^https?:\/\//i.test(u) ? u : `https://${u}`);
  const conc = Number(opt.concurrency ?? 16), to = Number(opt.timeout ?? 15);
  const res = await pool(urls, conc, async u => {
    const origin = new URL(u).host;
    const [home, detail] = await Promise.all([fetchHome(origin, to), fetchPage(u, to)]);
    if (!home.ok || home.status >= 400) return `${u}\t无首页\t根路径不可访问 (${home.ok ? home.status : home.err})`;
    const p = new URL(home.url).pathname.replace(/\/(index\.(html?|php))?$/i, '/');
    if (p !== '/' && p.split('/').filter(Boolean).length >= 1)
      return `${u}\t无独立首页\t根路径跳转到 ${home.url}`;
    if (detail.ok && home.title && home.title === detail.title && new URL(u).pathname !== '/')
      return `${u}\t无独立首页\t首页标题与详情页相同`;
    return `${u}\t有\t${home.title}`;
  });
  emit(res, opt.out);
}

// ---------- main ----------
const [cmd, ...rest] = process.argv.slice(2);
const { pos, opt } = parseArgs(rest);
const cmds = { referrers: cmdReferrers, titles: cmdTitles, dedup: cmdDedup, homecheck: cmdHomecheck };
if (!cmds[cmd] || !pos[0]) {
  console.error('用法: node kwtools.mjs <referrers|titles|dedup|homecheck> <文件> [选项]，详见文件头注释');
  process.exit(1);
}
Promise.resolve(cmds[cmd](pos, opt)).catch(e => { console.error('错误:', e.message); process.exit(1); });
