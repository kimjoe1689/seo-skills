#!/usr/bin/env node
// 体检闸门 —— 每批上线后按访客/蜘蛛实际看到的页面检查;有"问题"就不放行(退出码 1),只有"提醒"照常放行
// 用法: node gen/gate.js <批次号>[,批次号...]   结果另存 gen/build/gate_<批次>.json
'use strict';
const fs = require('fs'), tls = require('tls'), http = require('http'), https = require('https'), path = require('path');
const PLAN = path.join(__dirname, '..', 'batch_plan.tsv');
const BATCHES = String(process.argv[2] || '').split(',').filter(Boolean);
if (!BATCHES.length) { console.error('用法: node gen/gate.js <批次号>'); process.exit(2); }

const all = fs.readFileSync(PLAN, 'utf8').replace(/^﻿/, '').trim().split(/\r?\n/).slice(1).map(l => l.split('\t'))
  .map(c => ({ dom: c[1], kw: c[2], type: c[4], st: c[6], batch: c[7] }));
const rows = all.filter(r => BATCHES.includes(r.batch));
const others = all.filter(r => !BATCHES.includes(r.batch) && /^\d+$/.test(r.batch) && (+r.batch < Math.min(...BATCHES.map(Number)) || (r.batch === '98' && +BATCHES[0] < 98))); // 12-17 第98批(样板,已上线)也算线上老站

const UA = {
  pc: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
  mob: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
  spider: 'Mozilla/5.0 (compatible; Baiduspider/2.0; +http://www.baidu.com/search/spider.html)',
};
const BAN = ['深夜', '预警', '演绎', '摆拍', '虚构'];
const SENS = ['仙侠', '玄幻', '修仙', '校园', '学生', '少女', '少年', '萝莉', '幼女', '未成年', '私密', '激情', '深夜剧场', '福利', '诱惑', '情色', '大尺度', '限制级', '擦边', '劲爆', '销魂', '裸聊', '约炮', '偷拍', '偷窥', '爆乳', '情趣', '香艳', '猎艳'];
const VIDEO = new Set(['视频', '短剧', '动漫', 'vlog', '博主']);
const L = s => (String(s).match(/[一-龥]/g) || []).length; // 12-17 关键词密度只按汉字算(分母本来就只数汉字;「三姐妹美容店vlog」英文字母把密度虚高)
const SB = kw => { try { return require('./title_style').shortBrand(kw); } catch (e) { return ''; } };
// 12-16 用户:第65~69批用第1批老程序做(对比收录)→ 跨站重复/没播放器 只记提醒(老程序本来就这样);统计先不挂(tongji_hold.json),密度规矩照样卡
const OLDB = new Set((() => { try { return fs.readFileSync(path.join(__dirname, 'old_batches.txt'), 'utf8').split(/\s+/).filter(Boolean); } catch (e) { return []; } })());
// 12-17 @ 和 www 同一页的批次(gen/same_page_batches.txt):同域名不比重复;第 70 批起(某分组)重复 ≥10% 记提醒(用户:压不到就用最低的上线并标出来)、品牌密度超 5% 直接拦
const SAMEB = new Set((() => { try { return fs.readFileSync(path.join(__dirname, 'same_page_batches.txt'), 'utf8').split(/\s+/).filter(Boolean); } catch (e) { return []; } })());
// 12-20 @/www 两套不同内容的新批次(gen/pair_batches.txt):重复 ≥10% 记提醒(含 @↔www)、标题 15~20 字、描述 50~70 字、TDK 部分转码 45~65%
const PAIRB = { has: b => !SAMEB.has(b) }; // 分发包:默认所有批次按 V2 查
const TEN = b => (SAMEB.has(b) && +b >= 70 && +b < 98) || PAIRB.has(b);
const HOLD = (() => { try { return JSON.parse(fs.readFileSync(path.join(__dirname, 'tongji_hold.json'), 'utf8')); } catch (e) { return {}; } })();

// 12-14 第44批:内存紧时偶尔单个请求 20 秒超时(页面本身 3 秒能开)→ 超时/网络错误自动再试一次
async function req(url, ua, maxBytes = 3e6) {
  const r1 = await req1(url, ua, maxBytes);
  if (r1.code) return r1;
  await new Promise(r => setTimeout(r, 3000));
  return req1(url, ua, maxBytes);
}
function req1(url, ua, maxBytes = 3e6) {
  return new Promise(res => {
    const mod = url.startsWith('https') ? https : http;
    const r = mod.request(url, { headers: { 'User-Agent': ua, 'Accept-Encoding': 'identity' }, timeout: 20000 }, rs => {
      const ch = []; let n = 0;
      rs.on('data', d => { n += d.length; if (n <= maxBytes) ch.push(d); });
      rs.on('end', () => res({ code: rs.statusCode, loc: rs.headers.location || '', len: n, body: Buffer.concat(ch) }));
    });
    r.on('timeout', () => { r.destroy(); res({ code: 0, err: 'timeout' }); });
    r.on('error', e => res({ code: 0, err: e.code || e.message }));
    r.end();
  });
}
function cert(host) {
  return new Promise(res => {
    const s = tls.connect({ host, port: 443, servername: host, timeout: 15000 }, () => { const c = s.getPeerCertificate(); s.end(); res({ ok: s.authorized, err: s.authorizationError, until: c.valid_to }); });
    s.on('error', e => res({ ok: false, err: e.code || e.message })); s.on('timeout', () => { s.destroy(); res({ ok: false, err: 'timeout' }); });
  });
}
async function pool(items, n, fn) { const out = []; let i = 0; await Promise.all(Array.from({ length: n }, async () => { while (i < items.length) { const k = i++; out[k] = await fn(items[k]); } })); return out; }
const dec = x => x.replace(/&#x([0-9a-f]+);/gi, (m, g) => String.fromCodePoint(parseInt(g, 16))).replace(/&#(\d+);/g, (m, g) => String.fromCodePoint(+g));
const vis = h => h.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');
const zh = (h, kw) => (vis(kw ? h.split(kw).join(' ') : h).match(/[一-龥]/g) || []).join(''); // 比重复前先去掉品牌词
const ng = (s, n) => { const x = new Set(); for (let i = 0; i + n <= s.length; i++) x.add(s.slice(i, i + n)); return x; };
const jac = (a, b) => { let i = 0; for (const x of a) if (b.has(x)) i++; return i / (a.size + b.size - i || 1); };

async function check(row, host) {
  const base = `https://${host}/`, P = [], W = [];
  const [pc, mob, sp, h80, ct] = await Promise.all([req(base, UA.pc), req(base, UA.mob), req(base, UA.spider), req(`http://${host}/`, UA.pc), cert(host)]);
  if (pc.code !== 200) P.push(`电脑打不开(${pc.code || pc.err})`);
  if (mob.code !== 200) P.push(`手机打不开(${mob.code || mob.err})`);
  if (sp.code !== 200) P.push(`百度蜘蛛打不开(${sp.code || sp.err})`);
  if (!(h80.code === 301 && h80.loc.replace(/\/$/, '') === `https://${host}`)) P.push(`http没跳到自己的https(${h80.code} ${h80.loc})`);
  if (!ct.ok) P.push(`证书不对(${ct.err})`);
  const h = pc.code === 200 ? dec(pc.body.toString('utf8')) : '';
  if (!h) return { host, P, W, h: '' };
  { // 12-14 用户:TDK 必须转码 → 原始页面里 title/keywords/description 不许有明文中文
    const raw = pc.body.toString('utf8'), rt = (raw.match(/<title>([^<]*)<\/title>/) || [, ''])[1];
    const rm = [...raw.matchAll(/<meta\s+name="(?:keywords|description)"\s+content="([^"]*)"/gi)].map(m => m[1]);
    if (PAIRB.has(row.batch)) { // 12-20 部分转码:汉字里被转的占比要在 45%~65%
      const HAN = /[\u4e00-\u9fff\u3400-\u4dbf]/; let n = 0, e = 0;
      for (const v of [rt, ...rm]) { for (const ch of v.replace(/&#\d+;/g, '')) if (HAN.test(ch)) n++; for (const m of v.matchAll(/&#(\d+);/g)) if (HAN.test(String.fromCodePoint(+m[1]))) { n++; e++; } }
      const p = n ? e / n * 100 : 0; if (p < 45 || p > 65) P.push(`TDK转码比例${p.toFixed(1)}%(要45~65%)`);
    } else if ([rt, ...rm].some(s => /[^\x00-\x7f]/.test(s))) P.push('TDK没转码');
  }
  const hm = mob.code === 200 ? dec(mob.body.toString('utf8')) : '';
  if (/location\.(href|replace)\s*=|http-equiv=["']?refresh/i.test(hm)) P.push('手机端有跳转代码');
  const title = (h.match(/<title>([^<]*)</) || [, ''])[1].trim();
  const desc = (h.match(/name="description" content="([^"]*)"/) || [, ''])[1];
  const h1n = (h.match(/<h1[\s>]/g) || []).length;
  if (!title) P.push('没有标题'); else { { const nz = s => s.replace(/\s*[-_|｜·]\s*/g, ' ').replace(/\s+/g, ' ').trim(); if (!nz(title).startsWith(nz(row.kw))) P.push('标题品牌词没在最前'); } if (PAIRB.has(row.batch)) { const n = [...title].length; if (n < 14 || n > 21) W.push(`标题${n}字(要15~20)`); } else if (L(title) > 42) W.push(`标题${L(title)}字`); }
  if (!desc) P.push('没有描述'); else if (PAIRB.has(row.batch)) { const n = [...desc].length; if (n < 50 || n > 70) W.push(`描述${n}字(要50~70)`); } else if (L(desc) < 60 || L(desc) > 100) W.push(`描述${L(desc)}字`);
  if (h1n !== 1) P.push(`H1有${h1n}个`);
  const t = vis(h), all = t + title + desc;
  const ban = BAN.filter(w => all.includes(w)); if (ban.length) P.push('禁用词:' + ban.join(','));
  const sens = SENS.filter(w => all.includes(w) && !row.kw.includes(w)); if (sens.length) P.push('敏感词:' + sens.join(','));
  if (/ICP\s*备|公网安备/.test(t)) P.push('出现备案号');
  // 用户要求挂百度统计的域名 → gen/tongji_map.json(域名→统计号);在表里的必须挂对号,不在表里的不许挂(裸站)
  const TJ = (() => { try { return JSON.parse(fs.readFileSync(path.join(__dirname, 'tongji_map.json'), 'utf8')); } catch (e) { return {}; } })();
  const stats = /hm.baidu.com|zz.bdstatic|googletagmanager|google-analytics|51.la|cnzz/.test(h);
  const tid = TJ[host.replace(/^www./, '')] || require('./pkg_config').TONGJI_DEFAULT;
  if (tid) { if (!h.includes('hm.js?' + tid)) P.push('应挂的百度统计没挂上/号不对'); }
  else if (stats) P.push('挂了统计(要等引完蜘蛛)');
  if (/picsum\.photos|placehold\.co|cdn\.tailwindcss|cdnjs\.cloudflare/.test(h)) P.push('外链残留');
  if (!/--tw-border-spacing|\.flex\{display:flex\}/.test(h)) P.push('页面没有 Tailwind 样式(整页会乱)'); // 12-12 第15~23批事故后加:以前没查这项,整页没样式也放行了
  if (/<video|<iframe/i.test(h)) P.push('嵌了真视频/iframe');
  if (/\{\{|〔KW〕|undefined|NaN|\[object Object\]|（当前域名）/.test(all)) P.push('有模板残留/undefined');
  if (VIDEO.has(row.type) && !/选集|aria-label="播放"/.test(h)) (OLDB.has(row.batch) ? W : P).push('视频类站没有播放器');
  const G = TJ[row.dom] || HOLD[row.dom]; // 密度按分组卡(统计暂缓挂的也算本组)
  const empties = (h.match(/<img[^>]+src=""/g) || []).length; if (empties) P.push(`空图${empties}张`);
  const srcs = [...new Set([...h.matchAll(/(?:src|href)="(\/i\/[^"]+)"/g)].map(m => m[1]))];
  const bad = [];
  await pool(srcs, 8, async s => {
    const min = /\.js$/.test(s) ? 100 : 150; /* 80x80 白底小缩略图压出来可能只有四五百字节,不算坏图 */
    let r = await req(base.replace(/\/$/, '') + s, UA.pc, 1);
    if (r.code !== 200 || r.len < min) { await new Promise(z => setTimeout(z, 1500)); r = await req(base.replace(/\/$/, '') + s, UA.pc, 1); } // 并发多时偶尔超时,再试一次
    if (r.code !== 200 || r.len < min) bad.push(s);
  });
  if (bad.length) P.push(`资源打不开${bad.length}个`);
  const imgs = srcs.filter(s => /\.webp$/.test(s)).length; if (imgs < 15) W.push(`图偏少(${imgs})`);
  const z = zh(h, row.kw), zAll = zh(h), bn = t.split(row.kw).length - 1, dens = zAll.length ? bn * L(row.kw) / zAll.length * 100 : 0;
  if (G === 'GROUP_ID_UNUSED' && !/[-_|｜·\s]/.test(row.kw) && dens < 2.0) P.push(`品牌词密度${dens.toFixed(1)}%太低(要求2%~5%)`); // 12-12 加下限(关键词带分隔符的是长短语,不按密度算)
  else if (dens > 5.0 && G === 'GROUP_ID_UNUSED') P.push(`品牌词密度${dens.toFixed(1)}%超标(要求2%~5%)`); // 12-12 用户追问才发现新站密度偏高 → 某分组第二批起超 5.5% 直接拦
  else if (dens > 5.0 && G === 'GROUP_ID_UNUSED') P.push(`品牌词密度${dens.toFixed(1)}%超标(要求≤5%)`); // 12-15 用户:「新的话不要过高站内关键词密度」→ 某分组 起超 5% 直接拦
  else if (dens > 5.0 && TEN(row.batch)) P.push(`品牌词密度${dens.toFixed(1)}%超标(要求≤5%)`); // 12-17 某分组 跟 111 同样卡
  else if (dens > 5.5) W.push(`品牌词密度${dens.toFixed(1)}%偏高`);
  { // 12-15 短品牌(正文里实际用的短名)也量,新站超 5% 直接拦
    const sb = SB(row.kw), ns = sb && sb !== row.kw ? t.split(sb).length - 1 : 0, ds = zAll.length ? ns * L(sb) / zAll.length * 100 : 0;
    if (ds > 5.0 && ['GROUP_ID_UNUSED', 'GROUP_ID_UNUSED'].includes(G)) P.push(`短品牌「${sb}」密度${ds.toFixed(1)}%超标(要求≤5%)`);
  }
  return { host, P, W, h, z, title };
}

(async () => {
  console.log(`体检第 ${BATCHES.join(',')} 批:${rows.length} 个域名,对比已上线 ${others.length} 个域名`);
  const res = await pool(rows, 4, async row => {
    const hosts = row.st === 'atonly' ? [row.dom] : ['www.' + row.dom, row.dom];
    const pages = []; for (const h of hosts) pages.push(await check(row, h));
    return { row, pages };
  });
  // 12-16 先让 141 服务器直接读网页文件比重复(对照测试 320 页指纹跟线上一模一样,33 秒 vs 原来约 30 分钟);
  // 服务器那边失败/有页面找不到 → 自动退回原来从 https 拉的办法,保证一个不漏
  const R = require('./dup_client')(rows, others, 10);
  const mineOK = res.every(x => x.pages.every(p => p.h));
  if (R && !R.missing.length && mineOK) {
    console.log(`  比重复:服务器上直接比,新页面 ${R.mineFound} 个 × 老页面 ${R.oldFound} 个`);
    const ref = {}; res.forEach(x => x.pages.forEach(p => { ref[p.host] = p; }));
    const domOf = h => h.replace(/^www\./, '');
    for (const [a, b, s] of R.pairs) {
      if (domOf(a) === domOf(b) && SAMEB.has((rows.find(r => r.dom === domOf(a)) || {}).batch)) continue; // @ 和 www 同一页
      if (s >= 20 && ref[a]) ref[a].P.push(`跟 ${b} 文字重复${s.toFixed(1)}%`);
      else if (s >= 10 && ref[a] && TEN((rows.find(r => r.dom === domOf(a)) || {}).batch)) ref[a].W.push(`跟 ${b} 文字重复${s.toFixed(1)}%(超过10%)`);
    }
  } else {
  if (R) console.log(`  服务器上有 ${R.missing.length} 个页面没找到(${R.missing.slice(0, 5).join(' ')}),改回从网上拉`);
  // 已上线的老站(拿来比重复)
  const old = [];
  await pool(others.flatMap(r => (r.st === 'atonly' ? [r.dom] : ['www.' + r.dom, r.dom]).map(h => ({ h, r }))), 8, async ({ h, r }) => {
    const x = await req('https://' + h + '/', UA.pc); if (x.code === 200) old.push({ host: h, dom: r.dom, V: ng(zh(dec(x.body.toString('utf8')), r.kw), 6) });
  });
  const mine = res.flatMap(x => x.pages.filter(p => p.h).map(p => ({ host: p.host, dom: x.row.dom, V: ng(p.z, 6), ref: p })));
  for (let i = 0; i < mine.length; i++) {
    const a = mine[i];
    for (const b of mine.slice(i + 1).concat(old)) {
      const s = jac(a.V, b.V) * 100;
      if (a.dom === b.dom && SAMEB.has((rows.find(r => r.dom === a.dom) || {}).batch)) continue; // 12-16 用户:@ 和 www 统一成同一页 → 同域名不比
      if (s >= 20) a.ref.P.push(`跟 ${b.host} 文字重复${s.toFixed(1)}%`);
      else if (s >= 10 && TEN((rows.find(r => r.dom === a.dom) || {}).batch)) a.ref.W.push(`跟 ${b.host} 文字重复${s.toFixed(1)}%(超过10%)`); // 12-16 用户:「重复率一定要给我压低」→ 老程序批次也一样,超 20% 直接拦
    }
  }
  }
  let probs = 0, warns = 0;
  const lines = [];
  for (const x of res) for (const p of x.pages) {
    probs += p.P.length; warns += p.W.length;
    if (p.P.length || p.W.length) lines.push(`${p.P.length ? '❌' : '⚠️'} ${p.host}  ${p.P.concat(p.W.map(w => '(提醒)' + w)).join(' | ')}`);
  }
  const pageN = res.reduce((s, x) => s + x.pages.length, 0);
  fs.mkdirSync(path.join(__dirname, 'build'), { recursive: true });
  fs.writeFileSync(path.join(__dirname, 'build', `gate_${BATCHES.join('_')}.json`), JSON.stringify(res.map(x => ({ dom: x.row.dom, pages: x.pages.map(p => ({ host: p.host, title: p.title, P: p.P, W: p.W })) })), null, 1));
  console.log(lines.join('\n') || '  全部页面没有问题');
  console.log(`\n结论:${pageN} 个页面,问题 ${probs} 处,提醒 ${warns} 处 → ${probs ? '不放行' : '放行'}`);
  process.exit(probs ? 1 : 0);
})();
