#!/usr/bin/env node
// 本机预览:不连服务器,按正式流程出成品页(Tailwind 编译 + build_landing 图片本地化/内联样式),用来出样站给人看
// 用法: node gen/preview_local.js --out <目录> --portrait <竖图目录,…> --land <横图目录,…> [--covers <漫画封面目录>] 域名:关键词:类型 …
//   每个域名出 <out>/<域名>/www/index.html 和 <out>/<域名>/at/index.html(图片路径改成相对,直接起静态服务就能看)
//   注意:漫画/动漫要漫画封面图库(--covers),没有时用竖图代替,只能看版式
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const ROOT = path.resolve(__dirname, '..');
const { buildPair, render } = require('./assemble');
const argv = process.argv.slice(2);
const opt = k => { const i = argv.indexOf('--' + k); return i >= 0 ? argv[i + 1] : ''; };
const OUT = path.resolve(opt('out') || path.join(__dirname, 'build', 'preview'));
const dirs = v => (v || '').split(',').filter(Boolean).map(d => path.resolve(d));
const PORT = dirs(opt('portrait')), LANDD = dirs(opt('land')), COV = dirs(opt('covers'));
const skip = new Set(['--out', '--portrait', '--land', '--covers'].flatMap(k => [k, opt(k.slice(2))]));
const sites = argv.filter(a => !skip.has(a) && a.includes(':')).map(a => { const [dom, kw, type] = a.split(':'); return { dom, kw, type: type || '视频' }; });
if (!sites.length || !PORT.length) { console.error('用法: node gen/preview_local.js --out 目录 --portrait 竖图目录 --land 横图目录 域名:关键词:类型 …'); process.exit(1); }
process.env.CC_TDK_V2 = '1'; // 标题/描述按 V2 规则

// 把多个素材目录摊平成 build_landing 认识的目录结构(硬链接/复制,不改原素材)
const IMG = /\.(jpe?g|png|webp)$/i;
const list = ds => ds.flatMap(d => { const out = []; (function walk(x) { for (const e of fs.readdirSync(x, { withFileTypes: true })) { const p = path.join(x, e.name); if (e.isDirectory()) walk(p); else if (IMG.test(e.name)) out.push(p); } })(d); return out; });
const POOL = path.join(OUT, '_pool');
function stage(name, files) {
  const d = path.join(POOL, name); fs.rmSync(d, { recursive: true, force: true }); fs.mkdirSync(d, { recursive: true });
  files.forEach((f, i) => { const t = path.join(d, String(i).padStart(4, '0') + path.extname(f).toLowerCase()); try { fs.linkSync(f, t); } catch (e) { fs.copyFileSync(f, t); } });
  return d;
}
const portraits = list(PORT), lands = list(LANDD), covers = COV.length ? list(COV) : portraits;
const wlDir = stage('images', portraits);
fs.writeFileSync(path.join(wlDir, '_wl_big.txt'), fs.readdirSync(wlDir).filter(f => IMG.test(f)).join('\n'));
const env = { ...process.env, V2_IMGLIB: wlDir, V2_LAND: stage('land', lands), V2_XT: stage('xt', lands.length ? lands : portraits),
  V2_COVERS: stage('covers', covers), V2_IMG_LEDGER: path.join(POOL, '_img_ledger.json') };
console.log(`素材: 竖图 ${portraits.length} 横图 ${lands.length} 漫画封面 ${COV.length ? covers.length : '无(用竖图代替)'}`);

function compileTw(dir, brand, accent) {
  const cfg = path.join(dir, 'tw.config.js'), out = path.join(dir, 'tw.css');
  fs.writeFileSync(cfg, `module.exports={content:[${JSON.stringify(path.join(dir, 'src.html').replace(/\\/g, '/'))}],theme:{extend:{colors:{brand:${JSON.stringify(brand)},accent:${JSON.stringify(accent)}}}}}`);
  cp.execFileSync('npx', ['-y', 'tailwindcss@3.4.17', '-c', `"${cfg}"`, '-i', `"${path.join(ROOT, 'input.css')}"`, '-o', `"${out}"`, '--minify'], { stdio: 'ignore', cwd: ROOT, shell: true });
  if (!fs.existsSync(out) || fs.statSync(out).size < 500) throw new Error('Tailwind 编译失败 ' + dir);
}

for (const s of sites) {
  const pair = buildPair(s.dom, s.kw, s.type, 0);
  for (const [h, ctx] of [['www', pair.www], ['at', pair.at]]) {
    const dir = path.join(OUT, s.dom, h);
    fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    fs.writeFileSync(path.join(dir, 'src.html'), render(ctx));
    compileTw(dir, ctx.colors.brand, ctx.colors.accent);
    const img = (s.type === '动漫' || s.type === '漫画') ? 'manga' : 'photo';
    const r = cp.spawnSync('node', [path.join(ROOT, 'build_landing.js'), `--domain=${s.dom}`, `--root=${dir}`, `--site=${h === 'at' ? s.dom : 'www.' + s.dom}`, `--logo=${ctx.logoText}`, `--brand=${ctx.colors.brand}`, `--type=${img}`], { env, encoding: 'utf8' });
    if (r.status !== 0) { console.error(`FAIL ${h}.${s.dom}\n${(r.stdout || '') + (r.stderr || '')}`); process.exitCode = 1; continue; }
    // 预览用相对路径,成品 dist 原样保留(正式部署由 run_batch 在服务器上构建)
    const dist = path.join(dir, 'dist'); let html = fs.readFileSync(path.join(dist, 'index.html'), 'utf8');
    fs.cpSync(path.join(dist, 'i'), path.join(dir, 'i'), { recursive: true });
    fs.writeFileSync(path.join(dir, 'index.html'), html.replace(/(["'(])\/i\//g, '$1i/'));
    console.log(`OK ${h === 'at' ? '' : 'www.'}${s.dom}  ${ctx.title}  [${ctx.shell || ''} ${ctx.colors.brand}]  → ${path.join(dir, 'index.html')}`);
  }
}
