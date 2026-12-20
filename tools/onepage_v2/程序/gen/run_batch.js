#!/usr/bin/env node
// 批量部署器 —— 本地生成+编译 → 上传 141 → build_landing 收尾 → 部署双站(@/www 不跳转) → nginx校验reload → 查重
// 用法: node gen/run_batch.js <批次号> [--only=域名,域名] [--nodeploy]
'use strict';
const fs = require('fs');
const path = require('path');
const cp = require('child_process');
const { buildCtx, buildPair, render, fingerprint, saveStyles, commitStyle } = require('./assemble');
const CFG = require('./config');
const TL = require('./textledger');   // 句子账本:挑跟已上线站重复最少的版本

const ROOT = path.resolve(__dirname, '..');            // landing-drafts
const PLAN = process.env.CC_PLAN || path.join(ROOT, 'batch_plan.tsv'); // CC_PLAN:本地试跑用别的计划表
const LEDGER = path.join(ROOT, 'gen', 'used_combos.json'); // 跨站结构指纹账本(A:同类型不撞同组合)
const PKGC = require("./pkg_config"); const KEY = PKGC.KEY, HOST = PKGC.HOST, PORT = PKGC.PORT;
const RLAND = '/www/premium-build/landing';            // 141 landing 根
const SSH = (cmd) => cp.execFileSync('ssh', ['-i', KEY, '-p', PORT, '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=20', HOST, cmd], { encoding: 'utf8', maxBuffer: 1 << 26 });
const SCP = (local, remote) => cp.execFileSync('scp', ['-i', KEY, '-P', PORT, '-o', 'BatchMode=yes', '-r', local, HOST + ':' + remote], { stdio: 'inherit' });

const argv = process.argv.slice(2);
const batchNo = argv.find(a => /^\d+$/.test(a));
const onlyArg = (argv.find(a => a.startsWith('--only=')) || '').replace('--only=', '');
const noDeploy = argv.includes('--nodeploy');
const noVhost = argv.includes('--novhost');  // 只重出内容,不动已有 vhost(保留 https)
const only = onlyArg ? onlyArg.split(',').map(s => s.trim()) : null;
if (!batchNo) { console.error('用法: node gen/run_batch.js <批次号> [--only=域名] [--nodeploy]'); process.exit(1); }

// ---- 读计划 ----
const rows = fs.readFileSync(PLAN, 'utf8').trim().split(/\r?\n/).slice(1).map(l => {
  const [idx, domain, keyword, ip, type, img, status, batch] = l.split('\t');
  return { idx, domain, keyword, ip, type, img, status, batch };
}).filter(r => only ? only.includes(r.domain) : r.batch === batchNo);
if (!rows.length) { console.error('该批次没有匹配的域名'); process.exit(1); }
console.log(`批次 ${batchNo}: ${rows.length} 域名`);

// ---- 本地暂存 ----
const STAGE = path.join(ROOT, 'gen', 'build', 'b' + batchNo);
fs.rmSync(STAGE, { recursive: true, force: true });
fs.mkdirSync(STAGE, { recursive: true });

const INPUTCSS = path.join(ROOT, 'input.css');
const sites = [];   // {domain, host, sitehost, type, img, logo, brand, builddir, docroot, title}

function compileTw(siteDir, srcRel, brand, accent) {
  const cfg = path.join(siteDir, 'tw.config.js');
  fs.writeFileSync(cfg, `module.exports={content:[${JSON.stringify(srcRel)}],theme:{extend:{colors:{brand:${JSON.stringify(brand)},accent:${JSON.stringify(accent)}}}}}`);
  const out = path.join(siteDir, 'tw.css');
  // Tailwind/npx 偶发 SIGABRT(status 134)等环境性崩溃 → 重试至多 3 次,别让单站拖垮整批
  let lastErr;
  for (let attempt = 1; attempt <= 3; attempt++) {
    try {
      cp.execFileSync('npx', ['-y', 'tailwindcss@3.4.17', '-c', `"${cfg}"`, '-i', `"${INPUTCSS}"`, '-o', `"${out}"`, '--minify'], { stdio: 'ignore', cwd: ROOT, shell: true });
      if (fs.existsSync(out) && fs.statSync(out).size > 500) return; // 成功
      throw new Error('tw.css 产出为空');
    } catch (e) {
      lastErr = e;
      console.log(`  ⚠ Tailwind 编译失败(第${attempt}次)status=${e.status || '?'},重试...`);
      try { cp.execSync('timeout /t 2 >nul 2>&1 || true', { shell: true }); } catch (_) {}
    }
  }
  throw new Error('Tailwind 编译 3 次仍失败 @ ' + siteDir + ' :: ' + (lastErr && lastErr.message));
}

// A:跨站结构指纹账本 —— 同类型不撞同组合
let ledger = {};
try { ledger = JSON.parse(fs.readFileSync(LEDGER, 'utf8')); } catch (e) {}
const usedSet = t => new Set(ledger[t] || []);
function reserve(t, fp) { (ledger[t] = ledger[t] || []).push(fp); }

// 擦边/暧昧营销词(文案池不许带;品牌关键词由用户指定不在此限)
const SUGGESTIVE = ['仙侠', '玄幻', '修仙', '校园', '学生', '少女', '少年', '萝莉', '幼女', '未成年', '私密', '激情', '深夜剧场', '福利', '诱惑', '情色', '大尺度', '限制级', '擦边', '劲爆', '销魂', '裸聊', '约炮', '偷拍', '偷窥', '爆乳', '情趣', '香艳', '猎艳'];
function banScan(html, where) {
  const body = html.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '');
  const hit = [...CFG.BAN_WORDS, ...SUGGESTIVE].filter(w => body.includes(w));
  if (hit.length) throw new Error(`禁用/擦边词出现在 ${where}: ${hit.join(',')} —— 已拦截不部署,请改文案池`);
}

function stageSite(ctx, domain, host, type, img, htmlIn) {
  const builddir = host === '@' ? `${domain}__at` : domain;
  const sitehost = host === '@' ? domain : 'www.' + domain;
  const docroot = host === '@' ? `/www/wwwroot/${domain}_at` : `/www/wwwroot/${domain}`;
  const dir = path.join(STAGE, builddir);
  fs.mkdirSync(dir, { recursive: true });
  const src = path.join(dir, 'src.html');
  const html = htmlIn || render(ctx);
  banScan(html, sitehost);                 // 构建兜底:禁用词零容忍
  fs.writeFileSync(src, html);
  compileTw(dir, './gen/build/b' + batchNo + '/' + builddir + '/src.html', ctx.colors.brand, ctx.colors.accent);
  sites.push({ domain, host, sitehost, type, img, logo: ctx.logoText, brand: ctx.colors.brand, builddir, docroot, title: ctx.title });
  console.log(`  暂存 ${sitehost}  [${ctx.skeleton.length}块 ${ctx.heroVariant}/${ctx.cardVariant} ${ctx.colors.brand} ${ctx.title}]`);
}

// 候选打分:跟已上线站(含本批已选的)重复的句子越少越好
const CANDS = 10;
// 12-12 第26批 example.cn 跟老站 example.cn 文字重 20.6% 被体检拦下 → 选候选时就跟所有已上线页面(本地 gen/build/b*/站/src.html)比 6 字片段,≥17% 的候选不要
const SIM_MAX = 17;
const zh6 = (h, kw) => { const t = ((kw ? h.split(kw).join(' ') : h).replace(/<head[\s\S]*?<\/head>/, '').replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ').match(/[一-龥]/g) || []).join(''); const x = new Set(); for (let i = 0; i + 6 <= t.length; i++) x.add(t.slice(i, i + 6)); return x; };
const jac = (a, b) => { const [s1, s2] = a.size < b.size ? [a, b] : [b, a]; let i = 0; for (const x of s1) if (s2.has(x)) i++; return i / (a.size + b.size - i || 1); };
const PLANKW = {}; fs.readFileSync(PLAN, 'utf8').replace(/^\uFEFF/, '').trim().split(/\r?\n/).slice(1).forEach(l => { const c = l.split('\t'); PLANKW[c[1]] = c[2]; });
const OLDP = []; // {host, dom, V}
for (const bd of fs.readdirSync(path.join(ROOT, 'gen', 'build'))) {
  if (!/^b\d+$/.test(bd) || bd === 'b' + batchNo) continue;
  for (const sd of fs.readdirSync(path.join(ROOT, 'gen', 'build', bd))) {
    const fp = path.join(ROOT, 'gen', 'build', bd, sd, 'src.html'); if (!fs.existsSync(fp)) continue;
    const dom = sd.replace(/__at$/, ''); OLDP.push({ host: sd.endsWith('__at') ? dom : 'www.' + dom, dom, V: zh6(fs.readFileSync(fp, 'utf8'), PLANKW[dom]) });
  }
}
console.log('查重底库:已上线页面 ' + OLDP.length + ' 个');
// 12-12 品牌词密度(跟 gate.js 同一算法:可见文字里完整关键词出现次数×字数/汉字总数),新站要求 2%~5%,选候选时 >4.8% 的不要
const DENS_MAX = 4.8;
function brandDens(ctx) { const t = render(ctx).replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' '); const z = (t.match(/[一-龥]/g) || []).length; if (!z) return 0;
  const d = w => w ? (t.split(w).length - 1) * (String(w).match(/[一-龥]/g) || []).length / z * 100 : 0;
  const sb = require('./title_style').shortBrand(ctx.keyword); // 12-15 用户:新站站内关键词密度不要过高 → 短品牌也算,取两者高的
  return Math.max(d(ctx.keyword), sb && sb !== ctx.keyword ? d(sb) : 0); }
function maxSim(ctx, dom) { const V = zh6(render(ctx), ctx.keyword); let m = 0, who = ''; for (const o of OLDP) { if (o.dom === dom) continue; const j = jac(V, o.V) * 100; if (j > m) { m = j; who = o.host; } } return { m, who }; }
function score(ctx, hostName) { const u = TL.reuse(render(ctx), ctx.keyword, hostName); return u.n + (u.worst >= 10 ? 8 : 0); }
// 12-17 用户(某分组 起):①@和www同一个页面(不跳转)②重复度跟服务器上所有已上线页面比,低于 10%;压不到就用最低的上线并标出来 ③不挂统计、其他不变
const SAME = (() => { try { return fs.readFileSync(path.join(__dirname, 'same_page_batches.txt'), 'utf8').split(/\s+/).includes(batchNo); } catch (e) { return false; } })();
// 12-20 用户(V2):新程序 + @ 和 www 两套不同内容(长相/颜色/文字都不同),每页跟线上全部页面比 <10%、@↔www 之间也 <10%;标题 15~20 字、描述 50~70 字;TDK 按域名部分转码 45~65%
const PAIR = !SAME; // 分发包:默认所有批次都按 V2(@/www 两套+短标题+部分转码)
if (PAIR) process.env.CC_TDK_V2 = '1';
let LIVE = null; const SIM10 = 10, SIM_STOP = 6.5;
const RP = require('./rephrase'), LBASE = require('./livebase'), SBR = require('./title_style').shortBrand;
if (SAME || PAIR) {
  // 线上页面文字缓存 gen/build/live_zh.json:只向 141 补拉缓存里没有的(上一批新上线的),比全量重拉快
  const all = fs.readFileSync(PLAN, 'utf8').replace(/^\uFEFF/, '').trim().split(/\r?\n/).slice(1).map(l => l.split('\t')).map(c => ({ dom: c[1], kw: c[2], st: c[6], batch: c[7] }))
    .filter(r => /^\d+$/.test(r.batch) && r.batch !== batchNo && !rows.some(x => x.domain === r.dom));
  const CF = path.join(ROOT, 'gen', 'build', 'live_zh.json'); let cache = {}; try { cache = JSON.parse(fs.readFileSync(CF, 'utf8')); } catch (e) {}
  const need = all.filter(r => (r.st === 'atonly' ? [r.dom] : ['www.' + r.dom, r.dom]).some(h => !(h in cache)));
  if (need.length) { const D = require('./dup_client').dump(need); Object.assign(cache, D.pages); fs.writeFileSync(CF, JSON.stringify(cache)); console.log('线上页面缓存补拉 ' + Object.keys(D.pages).length + ' 页' + (D.missing.length ? ',没找到 ' + D.missing.length + ' 页(还没上线的跳过)' : '')); }
  for (const r of rows) { delete cache[r.domain]; delete cache['www.' + r.domain]; } // 本批自己的旧版本不算
  LIVE = Object.entries(cache).map(([host, t]) => ({ host, dom: host.replace(/^www\./, ''), V: LBASE.ng(t) }));
  console.log((PAIR ? '查重底库(@/www 双站模式,线上全量):' : '查重底库(单页模式,线上全量):') + LIVE.length + ' 页;目标 <' + SIM10 + '%');
}
function densOf(html, kw) { const t = html.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' '); const z = (t.match(/[一-龥]/g) || []).length; if (!z) return { hi: 0, lo: 0 };
  const d = w => w ? (t.split(w).length - 1) * (String(w).match(/[一-龥]/g) || []).length / z * 100 : 0; const sb = SBR(kw); const a = d(kw), b = sb && sb !== kw ? d(sb) : 0; return { hi: Math.max(a, b), lo: Math.max(a, b) }; } // 12-17 下限也按「完整词/短品牌取高」(跟原新程序 brandDens 一致;第75批 黑料网社区 正文多用短名,只算完整词会全判过低)
const over10 = [];
const failed = [];
for (const r of rows) {
  console.log(`\n【${r.idx}】${r.domain} (${r.keyword} / ${r.type} / ${r.status})`);
  try {
    const used = usedSet(r.type);
    if (r.status === 'atonly') {
      // 只新建 @ 站(www 保持不动):结构指纹本类型未用过的候选里,挑句子重复最少的
      let best = null, seen = 0;
      for (let salt = 0; salt < 120 && seen < CANDS; salt++) {
        const ctx = buildCtx(r.domain, r.keyword, r.type, '@', null, salt);
        if (used.has(fingerprint(ctx))) continue; seen++;
        const sc = score(ctx, r.domain); if (!best || sc < best.sc) best = { ctx, sc };
      }
      reserve(r.type, fingerprint(best.ctx));
      console.log(`  选中候选:句子重复分 ${best.sc}(${seen} 个候选)`);
      commitStyle(best.ctx);
      stageSite(best.ctx, r.domain, '@', r.type, r.img);
      TL.commit(r.domain, render(best.ctx), r.keyword);
    } else if (SAME) {
      const kwP = [r.keyword, SBR(r.keyword)], noDens = /[-_|｜·\s]/.test(r.keyword);
      let best = null, tried = 0;
      for (let salt = 0; salt < 400 && tried < 200; salt++) {
        const ctx = buildCtx(r.domain, r.keyword, r.type, 'www', null, salt), fp = fingerprint(ctx);
        if (used.has(fp)) continue;
        const html = RP.trimBrand(RP.apply(render(ctx), r.domain + '#' + salt, kwP), r.keyword, SBR(r.keyword), 4.3), dn = densOf(html, r.keyword);
        if (dn.hi > DENS_MAX || (!noDens && dn.lo < 2.0)) continue;
        tried++;
        const m = LBASE.maxSim(LBASE.pageV(html, r.keyword), LIVE, r.domain);
        if (!best || m.m < best.m.m) best = { ctx, fp, html, m, salt, dn };
        if (m.m < SIM_STOP) break;
      }
      if (!best) throw new Error('没有过密度/结构指纹的候选');
      console.log(`  密度 ${best.dn.hi.toFixed(1)}% | 重复最高 ${best.m.m.toFixed(1)}%(${best.m.who}) (候选 ${best.salt},试了${tried}个) | @ 和 www 同一页${best.m.m >= SIM10 ? ' ⚠没压到10%以下,用最低的这个' : ''}`);
      if (best.m.m >= SIM10) over10.push(`${r.domain} ${best.m.m.toFixed(1)}%(最像 ${best.m.who})`);
      LIVE.push({ host: 'www.' + r.domain, dom: r.domain, V: LBASE.pageV(best.html, r.keyword) }); // 本批后面的站也要跟它比
      reserve(r.type, best.fp); commitStyle(best.ctx);
      stageSite(best.ctx, r.domain, 'www', r.type, r.img, best.html);
      TL.commit('www.' + r.domain, best.html, r.keyword);
    } else if (PAIR) {
      // 12-20 双站:每个候选 = 一对(@,www);两页都跟线上全量比、两页之间也比,取三者最高值最小的那对
      const kwP = [r.keyword, SBR(r.keyword)], noDens = /[-_|｜·\s]/.test(r.keyword);
      const fin = c => RP.trimBrand(RP.apply(render(c), r.domain + '#' + c.host + '#' + c.salt, kwP), r.keyword, SBR(r.keyword), 4.3);
      let best = null, tried = 0;
      for (let salt = 0; salt < 400 && tried < 120; salt++) {
        const pair = buildPair(r.domain, r.keyword, r.type, salt); const f1 = fingerprint(pair.at), f2 = fingerprint(pair.www);
        if (used.has(f1) || used.has(f2) || f1 === f2) continue;
        pair.at.salt = salt; pair.www.salt = salt;
        const hA = fin(pair.at), hW = fin(pair.www), dA = densOf(hA, r.keyword), dW = densOf(hW, r.keyword);
        if (Math.max(dA.hi, dW.hi) > DENS_MAX || (!noDens && Math.min(dA.lo, dW.lo) < 2.0)) continue;
        tried++;
        const vA = LBASE.pageV(hA, r.keyword), vW = LBASE.pageV(hW, r.keyword);
        const mA = LBASE.maxSim(vA, LIVE, r.domain), mW = LBASE.maxSim(vW, LIVE, r.domain), x = LBASE.jac(vA, vW) * 100;
        const top = Math.max(mA.m, mW.m, x), who = x >= Math.max(mA.m, mW.m) ? '@↔www' : (mA.m > mW.m ? mA.who : mW.who);
        if (!best || top < best.top) best = { pair, f1, f2, hA, hW, vA, vW, top, who, mA, mW, x, salt, dn: Math.max(dA.hi, dW.hi) };
        if (top < SIM_STOP) break;
      }
      if (!best) throw new Error('没有过密度/结构指纹的候选');
      console.log(`  密度 ${best.dn.toFixed(1)}% | @ 重复 ${best.mA.m.toFixed(1)}% | www 重复 ${best.mW.m.toFixed(1)}% | @↔www ${best.x.toFixed(1)}% (候选 ${best.salt},试了${tried}个)${best.top >= SIM10 ? ' ⚠没压到10%以下,用最低的这个' : ''}`);
      console.log(`  标题 @:${best.pair.at.title} | www:${best.pair.www.title}`);
      if (best.top >= SIM10) over10.push(`${r.domain} ${best.top.toFixed(1)}%(最像 ${best.who})`);
      LIVE.push({ host: r.domain, dom: r.domain, V: best.vA }, { host: 'www.' + r.domain, dom: r.domain, V: best.vW }); // 本批后面的站也要跟它比
      reserve(r.type, best.f1); reserve(r.type, best.f2); commitStyle(best.pair.at); commitStyle(best.pair.www);
      stageSite(best.pair.at, r.domain, '@', r.type, r.img, best.hA);
      stageSite(best.pair.www, r.domain, 'www', r.type, r.img, best.hW);
      TL.commit(r.domain, best.hA, r.keyword); TL.commit('www.' + r.domain, best.hW, r.keyword);
    } else {
      let best = null, seen = 0, fallback = null;
      for (let salt = 0; salt < 120 && seen < CANDS; salt++) {
        const pair = buildPair(r.domain, r.keyword, r.type, salt); const f1 = fingerprint(pair.at), f2 = fingerprint(pair.www);
        if (used.has(f1) || used.has(f2) || f1 === f2) continue;
        const ms1 = maxSim(pair.at, r.domain), ms2 = maxSim(pair.www, r.domain), msx = Math.max(ms1.m, ms2.m), dx = Math.max(brandDens(pair.at), brandDens(pair.www));
        const dn = Math.min(brandDens(pair.at), brandDens(pair.www)), noDens = /[-_|｜·\s]/.test(r.keyword); // 12-12 也要 ≥2%(带分隔符的长短语关键词不算)
        const low = !noDens && dn < 2.0;
        const bad = msx / SIM_MAX + dx / DENS_MAX + (low ? (2.0 - dn) : 0);
        if (!fallback || bad < fallback.bad) fallback = { pair, f1, f2, sc: 999, msx, dx, bad, who: ms1.m > ms2.m ? ms1.who : ms2.who };
        if (msx >= SIM_MAX || dx > DENS_MAX || low) continue; seen++;
        const sa = TL.sentences(render(pair.at), r.keyword), sw = new Set(TL.sentences(render(pair.www), r.keyword));
        const cross = sa.filter(x => sw.has(x)).length;   // @ 和 www 之间也别同句
        const sc = score(pair.at, r.domain) + score(pair.www, 'www.' + r.domain) + cross * 2;
        if (!best || sc < best.sc) best = { pair, f1, f2, sc };
      }
      if (!best) { best = fallback; console.log(`  ⚠ 所有候选都没同时满足 重复<${SIM_MAX}% 和 品牌密度≤${DENS_MAX}%,用最接近的那个(重复${best.msx.toFixed(1)}% vs ${best.who},品牌密度${best.dx.toFixed(1)}%),体检会再把关`); }
      reserve(r.type, best.f1); reserve(r.type, best.f2);
      OLDP.push({ host: r.domain, dom: r.domain, V: zh6(render(best.pair.at), r.keyword) }, { host: 'www.' + r.domain, dom: r.domain, V: zh6(render(best.pair.www), r.keyword) }); // 本批后面的站也要跟它比
      console.log(`  选中候选:句子重复分 ${best.sc}(${seen} 个候选)`);
      commitStyle(best.pair.at); commitStyle(best.pair.www); // 本批后面的站避开这套外壳/首屏/皮肤/配色
      stageSite(best.pair.at, r.domain, '@', r.type, r.img);
      stageSite(best.pair.www, r.domain, 'www', r.type, r.img);
      TL.commit(r.domain, render(best.pair.at), r.keyword);            // 先记进内存账本,本批后面的站会避开
      TL.commit('www.' + r.domain, render(best.pair.www), r.keyword);
    }
  } catch (e) {
    failed.push(r.domain + ': ' + e.message);
    console.log('  ✖ 本域名跳过:', e.message);
    for (let i = sites.length - 1; i >= 0; i--) if (sites[i].domain === r.domain) sites.splice(i, 1);
  }
}
if (failed.length) fs.writeFileSync(path.join(STAGE, 'failed.txt'), failed.join('\n'));
if (!sites.length) { console.error('本批全部失败:', failed); process.exit(3); }
if (!noDeploy) { fs.writeFileSync(LEDGER, JSON.stringify(ledger, null, 0)); console.log('\n结构指纹账本已更新:', LEDGER); } // 12-17 试跑(--nodeploy)不写账本

// ---- vhost 模板(两个服务块,均不跳转)----
function serveBlock(sn, root, logname) {
  return `server {
    listen 80;
    server_name ${sn};
    root ${root};
    index index.html;
    charset utf-8;
    gzip on; gzip_vary on; gzip_min_length 256; gzip_comp_level 5;
    gzip_types text/css application/javascript image/svg+xml application/json;
    location = /robots.txt { return 404; }
    location = /sitemap.xml { return 404; }
    location ~* \\.(?:webp|avif|png|jpe?g|svg|gif|ico|css|js)$ { expires 10m; access_log off; try_files $uri =404; }
    location / { expires 10m; try_files $uri $uri/ /index.html; }
    access_log /www/wwwlogs/${logname}.log combined buffer=32k flush=10s;
    error_log /www/wwwlogs/${logname}.error.log;
}`;
}
function vhost(domain) {
  const today = new Date().toISOString().slice(0, 10);
  return `# CC141-LANDING ${domain} (dual @+www no-301, ${today})
${serveBlock(domain, `/www/wwwroot/${domain}_at`, domain)}
${serveBlock('www.' + domain, `/www/wwwroot/${domain}`, 'www.' + domain)}
`;
}
const vdir = path.join(STAGE, '_vhost');
fs.mkdirSync(vdir, { recursive: true });
const okRows = rows.filter(r => sites.some(s => s.domain === r.domain));
for (const r of okRows) fs.writeFileSync(path.join(vdir, r.domain + '.conf'), vhost(r.domain));

// ---- 远端执行脚本 ----
const REMOTE = `${RLAND}/_stage_b${batchNo}`;
let sh = `#!/bin/bash
STAMP=$(date +%Y%m%d_%H%M%S)
VBAK=/root/cc_landing_vhost_bak_$STAMP; mkdir -p $VBAK
echo "=== 构建+部署 ${sites.length} 站 ==="
`;
for (const s of sites) {
  const rroot = `${RLAND}/${s.builddir}`;
  sh += `
echo "--- ${s.sitehost} ---"
mkdir -p ${rroot}
cp -f ${REMOTE}/${s.builddir}/src.html ${rroot}/src.html
cp -f ${REMOTE}/${s.builddir}/tw.css ${rroot}/tw.css
if node ${RLAND}/build_landing.js --domain=${s.domain} --root=${rroot} --site=${s.sitehost} --logo=${s.logo} --brand=${s.brand} --type=${s.img} && [ -s ${rroot}/dist/index.html ]; then
  rm -rf ${s.docroot}; mkdir -p ${s.docroot}; cp -a ${rroot}/dist/. ${s.docroot}/
  ${SAME && s.host === 'www' ? `rm -rf /www/wwwroot/${s.domain}_at; mkdir -p /www/wwwroot/${s.domain}_at; cp -a ${s.docroot}/. /www/wwwroot/${s.domain}_at/   # 12-17 @ 和 www 同一页` : ''}
else
  echo "SITE_FAIL ${s.sitehost}"
fi
`;
}
if (!noVhost) {
  sh += `\necho "=== 写 vhost(先备份)==="\n`;
  for (const r of okRows) {
    sh += `[ -f /www/server/panel/vhost/nginx/${r.domain}.conf ] && cp -f /www/server/panel/vhost/nginx/${r.domain}.conf $VBAK/\n`;
    // 已经上了 https 的域名不覆盖(否则证书配置会被改回 http)
    sh += `if grep -q 'listen 443' /www/server/panel/vhost/nginx/${r.domain}.conf 2>/dev/null; then echo "KEEP_HTTPS ${r.domain}"; else cp -f ${REMOTE}/_vhost/${r.domain}.conf /www/server/panel/vhost/nginx/${r.domain}.conf; fi\n`;
  }
} else {
  sh += `\necho "=== --novhost:保留现有 vhost(不改 https)==="\n`;
}
sh += `
echo "=== nginx -t ==="
if nginx -t 2>&1; then
  nginx -s reload && echo "RELOAD_OK"
else
  echo "NGINX_TEST_FAILED 回滚vhost"; cp -f $VBAK/*.conf /www/server/panel/vhost/nginx/ 2>/dev/null; nginx -s reload 2>/dev/null; exit 2
fi
echo "VBAK=$VBAK"
`;
fs.writeFileSync(path.join(STAGE, 'build_batch.sh'), sh);

console.log(`\n本地暂存完成: ${STAGE}`);
console.log(`站点数: ${sites.length}  vhost数: ${rows.length}`);
if (noDeploy) { console.log('(--nodeploy:不上传不部署,仅本地暂存)'); process.exit(0); }

// ---- 上传 + 远端执行 ----
console.log(`\n上传到服务器:${REMOTE} ...`);
SSH(`rm -rf ${REMOTE}; mkdir -p ${REMOTE}`);
SCP(STAGE + '/.', REMOTE);
console.log('远端构建+部署...');
const out = SSH(`bash ${REMOTE}/build_batch.sh`);
console.log(out);
if (!/RELOAD_OK/.test(out)) { console.error('⚠️ 部署未成功 reload,检查输出'); process.exit(2); }
if (/ENC_FAIL/.test(out)) console.error('⚠️ TDK 转码失败(体检会拦下):' + (out.match(/ENC_FAIL \S+/g) || []).join(' '));
// 部署成功才把句子账本写盘;141 上构建失败的站从账本里撤掉
const siteFails = (out.match(/SITE_FAIL \S+/g) || []).map(x => x.slice(10));
{ const d = TL.load(); for (const h of siteFails) { for (const x of d.sites[h] || []) { d.count[x]--; if (d.count[x] <= 0) delete d.count[x]; } delete d.sites[h]; } }
TL.save();
saveStyles(); // 12-11 样式账本:这批用过的外壳/首屏/皮肤/配色记下来,下一批避开
if (siteFails.length || failed.length) fs.writeFileSync(path.join(STAGE, 'failed.txt'), failed.concat(siteFails.map(h => h + ': 服务器构建失败')).join('\n'));
console.log('句子账本已更新;失败站数:', failed.length + siteFails.length);

// ---- 部署的 docroot 清单(供随后 crosscheck)----
const roots = sites.map(s => s.docroot).join(' ');
fs.writeFileSync(path.join(STAGE, 'deployed_roots.txt'), sites.map(s => `${s.sitehost}\t${s.docroot}`).join('\n'));
console.log('\n已部署 docroot:');
sites.forEach(s => console.log('  ' + s.sitehost + '  -> ' + s.docroot));
if (SAME || PAIR) { fs.writeFileSync(path.join(STAGE, 'over10.txt'), over10.join('\n')); console.log(over10.length ? '⚠ 没压到 10% 以下的(用了最低的版本):\n  ' + over10.join('\n  ') : '✓ 本批每个站重复都低于 10%'); }
console.log('\n✅ 批次', batchNo, '部署完成。随后跑: node gen/gate.js ' + batchNo);
