#!/usr/bin/env node
// Publish-build for single-page landing: localize images -> webp, inline tailwind,
// inline SVG icons+logo, externalize JS, strip CDN/comments. Runs on 141.
const fs = require('fs');
const cp = require('child_process');
const crypto = require('crypto');
const path = require('path');

// ---- params ---- (node build_landing.js --domain=X --logo=QC --brand=#7c3aed)
const A = Object.fromEntries(process.argv.slice(2).map(s => { const [k, ...v] = s.replace(/^--/, '').split('='); return [k, v.join('=')]; }));
const DOMAIN = A.domain || 'example.cn';
const LOGO = A.logo || 'KN';
const BRAND = A.brand || '#1296db';
const TYPE = A.type || 'photo'; // photo | manga
const SITE = A.site || ('www.' + DOMAIN); // 本站主机名(用于 JSON-LD logo 网址):@站传裸域,www站传 www.域名
const COVERS = process.env.V2_COVERS || '/www/premium-build/landing/_covers'; // V2_* 环境变量只给本机预览用(gen/preview_local.js)
const ROOT = A.root || `/www/premium-build/landing/${DOMAIN}`; // 构建目录(@/www 分开传)
const IMGLIB = process.env.V2_IMGLIB || '/www/premium-build/images';
const XT = process.env.V2_XT || '/www/premium-build/landing/_xtasy';
const DIST = path.join(ROOT, 'dist');
const IDIR = path.join(DIST, 'i');
fs.rmSync(DIST, { recursive: true, force: true });
fs.mkdirSync(IDIR, { recursive: true });

let html = fs.readFileSync(path.join(ROOT, 'src.html'), 'utf8');
const twcss = fs.readFileSync(path.join(ROOT, 'tw.css'), 'utf8');

// ---------- 1. image localization ----------
// distinct picsum URLs in document order
const picRe = /https:\/\/picsum\.photos\/seed\/[a-zA-Z0-9\-]+\/(\d+)\/(\d+)/g;
const seen = [];
let m;
while ((m = picRe.exec(html)) !== null) {
  if (!seen.find(s => s.url === m[0])) seen.push({ url: m[0], w: +m[1], h: +m[2] });
}
console.log('distinct picsum imgs:', seen.length);

// whitelist pool (16 random)
let wl = fs.readFileSync(path.join(IMGLIB, '_wl_big.txt'), 'utf8').trim().split(/\r?\n/).filter(Boolean);
for (let i = wl.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [wl[i], wl[j]] = [wl[j], wl[i]]; }
// keep only sharp/high-res sources (drop tiny low-quality grabs)
const wlPick = [];
for (const f of wl) {
  if (wlPick.length >= 5000) break; // 全量参与(配合图片账本挑用得最少的)
  const full = path.join(IMGLIB, f);
  try { if (fs.statSync(full).size >= 120000) wlPick.push(full); } catch (e) {}
}
console.log('whitelist sharp picks:', wlPick.length);

// manga covers pool (portrait illustrations)
let coverPick = [];
if (TYPE === 'manga') {
  coverPick = fs.readdirSync(COVERS).filter(f => /\.(jpe?g|png|webp)$/i.test(f)).map(f => path.join(COVERS, f));
  for (let i = coverPick.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [coverPick[i], coverPick[j]] = [coverPick[j], coverPick[i]]; }
  console.log('manga covers available:', coverPick.length);
}
// 图片账本:记录每张源图被多少个站用过,新站优先挑用得最少的(同一批基本不撞图)
const IMG_LEDGER = process.env.V2_IMG_LEDGER || '/www/premium-build/landing/_img_ledger.json';
let imgUse = {};
try { imgUse = JSON.parse(fs.readFileSync(IMG_LEDGER, 'utf8')); } catch (e) {}
const leastUsed = arr => arr.slice().sort((a, b) => (imgUse[a] || 0) - (imgUse[b] || 0)); // 已随机打乱,稳定排序=同用量内随机
wlPick.splice(0, wlPick.length, ...leastUsed(wlPick));
coverPick = leastUsed(coverPick);
// 首屏横图只有 Xtasy 剧照(白名单全是竖图、宽<1000 放大会糊):按用量轮换 + 随机翻转/裁切位置
const XTS = leastUsed(fs.readdirSync(XT).filter(f => /\.(png|jpe?g|webp)$/i.test(f)).map(f => path.join(XT, f)).sort(() => Math.random() - 0.5));
// dimension-based assignment: photo -> hero=xtasy, updates/cards/thumbs=whitelist; manga -> every slot = cover
// 12-12:横版真人图库(Xtasy 生成 16:9,成年女性生活/旅拍)——横框优先用它,整张直接裁(不再模糊铺底);首屏也掺着用
const LAND = process.env.V2_LAND || '/www/premium-build/landing/_land';
let LANDS = []; try { LANDS = leastUsed(fs.readdirSync(LAND).filter(f => /\.(jpe?g|png|webp)$/i.test(f)).map(f => path.join(LAND, f)).sort(() => Math.random() - 0.5)); } catch (e) {}
console.log('landscape pool:', LANDS.length);
let wlc = 0, cvc = 0, xtc = 0, lac = 0;
const usedNow = [];
function srcFor(s) {
  let f;
  if (TYPE === 'manga') f = coverPick[cvc++ % coverPick.length];
  else if (s.w >= 1000) f = (LANDS.length && Math.random() < 0.5) ? LANDS[lac++ % LANDS.length] : XTS[xtc++ % XTS.length]; // hero:剧照/横版真人各半
  else if (LANDS.length && s.w / s.h >= 1.3) f = LANDS[lac++ % LANDS.length];        // 横框:横版真人图
  else f = wlPick.length ? wlPick[wlc++ % wlPick.length] : XTS[0];                 // 更新横幅/卡片/缩略
  usedNow.push(f);
  return f;
}

seen.forEach((s, i) => {
  const src = srcFor(s);
  const tmp = path.join(IDIR, '_tmp.webp');
  const isHeroX = TYPE !== 'manga' && s.w >= 1000;
  const yb = TYPE === 'manga' ? `(ih-${s.h})/2` : (isHeroX ? `(ih-${s.h})*${(0.1 + Math.random() * 0.5).toFixed(2)}` : `(ih-${s.h})*0.2`);
  const xb = isHeroX ? `(iw-${s.w})*${(0.2 + Math.random() * 0.6).toFixed(2)}` : `(iw-${s.w})/2`;
  const flip = isHeroX && Math.random() < 0.5 ? ',hflip' : '';
  const zoom = isHeroX ? (1 + Math.random() * 0.25).toFixed(2) : '1';
  // 12-11 用户:「有些显示的都是半张图」—— 白名单写真几乎全是竖图,横框(卡片/更新/大图版块)从中间裁一条只剩腿/身子。
  // 横框改成「整张图居中 + 两边用同一张图模糊铺底」,人一定完整;竖框/缩略图/首屏剧照照旧裁切
  const wide = TYPE !== 'manga' && !isHeroX && s.w / s.h >= 1.3 && !src.startsWith(LAND); // 横版图直接裁;只有竖图进横框才模糊铺底
  const vf = wide
    ? `split[a][b];[a]scale=${s.w}:${s.h}:force_original_aspect_ratio=increase,crop=${s.w}:${s.h},boxblur=18:2,eq=brightness=-0.06[bg];[b]scale=${s.w}:${s.h}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1`
    : `scale=${Math.round(s.w * zoom)}:${Math.round(s.h * zoom)}:force_original_aspect_ratio=increase,crop=${s.w}:${s.h}:${xb}:${yb}${flip},setsar=1`;
  cp.execFileSync('ffmpeg', ['-y', '-i', src, '-map_metadata', '-1', '-vf', vf, '-c:v', 'libwebp', '-quality', '72', '-compression_level', '6', '-frames:v', '1', tmp], { stdio: 'ignore' });
  const buf = fs.readFileSync(tmp);
  const hash = crypto.createHash('sha1').update(buf).digest('hex').slice(0, 12);
  const name = hash + '.webp';
  fs.renameSync(tmp, path.join(IDIR, name));
  const kb = (buf.length / 1024).toFixed(0);
  // replace ALL occurrences of this URL (hero appears in preload/og/twitter/img)
  html = html.split(s.url).join('/i/' + name);
  console.log(`img ${i} ${s.w}x${s.h} <- ${path.basename(src)} -> ${name} (${kb}KB)`);
});

// 记账:本站用过的源图各 +1(同一站内重复用的只记一次)
for (const f of new Set(usedNow)) imgUse[f] = (imgUse[f] || 0) + 1;
fs.writeFileSync(IMG_LEDGER, JSON.stringify(imgUse));
console.log('img ledger updated:', new Set(usedNow).size, 'sources');

// ---------- 2. logo placehold imgs -> inline SVG ----------
function logoSvg(cls) {
  return `<svg class="${cls}" width="48" height="48" viewBox="0 0 48 48" role="img" aria-label="${DOMAIN}标志"><rect width="48" height="48" rx="12" fill="${BRAND}"/><text x="24" y="31" font-size="18" font-weight="700" fill="#fff" text-anchor="middle" font-family="PingFang SC,Microsoft YaHei,sans-serif">${LOGO}</text></svg>`;
}
// nav logo (w-10 h-10 ...,圆角类随风格变)
html = html.replace(/<img src="https:\/\/placehold\.co\/48x48[^"]*"[^>]*class="w-10 h-10[^"]*">/, logoSvg('w-10 h-10 rounded-xl'));
// footer logo (w-8 h-8 ...)
html = html.replace(/<img src="https:\/\/placehold\.co\/40x40[^"]*"[^>]*class="w-8 h-8[^"]*">/, logoSvg('w-8 h-8 rounded-lg'));
// 外壳里其它位置的 Logo(侧边栏/App 首屏图标/杂志页脚等,尺寸类名各不相同):一律换成内嵌 SVG,沿用原 class
html = html.replace(/<img src="https:\/\/placehold\.co\/\d+x\d+[^"]*"[^>]*?class="([^"]*)"[^>]*>/g, (m, cls) => logoSvg(cls));

// ---------- 3. FontAwesome <i> -> inline SVG ----------
const ICON = {
  'fa-bars': '<path d="M4 6h16M4 12h16M4 18h16"/>|stroke',
  'fa-circle-dot': '<circle cx="12" cy="12" r="5"/>|fill',
  'fa-video': '<rect x="3" y="6" width="13" height="12" rx="2"/><path d="M16 10l5-3v10l-5-3z"/>|stroke',
  'fa-comments': '<path d="M4 5h16v10H9l-4 4V15H4z" stroke-linejoin="round"/>|stroke',
  'fa-bolt': '<path d="M13 2L4 14h6l-1 8 9-12h-6z"/>|fill',
  'fa-tower-cell': '<path d="M12 11v9"/><path d="M8.5 8.5a5 5 0 017 0"/><path d="M5.5 5.5a9 9 0 0113 0"/>|stroke',
  'fa-mobile-screen': '<rect x="6" y="2" width="12" height="20" rx="2"/><path d="M10.5 18.5h3"/>|stroke',
  'fa-wand-magic-sparkles': '<path d="M12 3l1.7 4 4 1.7-4 1.7L12 14l-1.7-3.6-4-1.7 4-1.7z"/>|fill',
  'fa-bell': '<path d="M6 9a6 6 0 1112 0c0 4.5 2 5.5 2 5.5H4S6 13.5 6 9z"/><path d="M10 19a2 2 0 004 0"/>|stroke',
  'fa-laptop-mobile': '<rect x="2" y="5" width="13" height="9" rx="1"/><path d="M1 18h15"/><rect x="16.5" y="9" width="5.5" height="9" rx="1"/>|stroke',
  'fa-book-open': '<path d="M12 6c-2-1.3-5-1.3-7 0v11c2-1.3 5-1.3 7 0 2-1.3 5-1.3 7 0V6c-2-1.3-5-1.3-7 0z"/><path d="M12 6v11"/>|stroke',
  'fa-bookmark': '<path d="M6 3h12v18l-6-4-6 4z"/>|fill',
  'fa-layer-group': '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>|stroke',
  'fa-download': '<path d="M12 3v12M7 11l5 4 5-4M5 20h14"/>|stroke',
  'fa-star': '<path d="M12 3l2.6 6.3 6.8.5-5.2 4.4 1.6 6.6L12 17.8 6.2 21.3l1.6-6.6L2.6 9.8l6.8-.5z"/>|fill',
  'fa-heart': '<path d="M12 20s-7-4.5-7-10a4 4 0 017-2.6A4 4 0 0119 10c0 5.5-7 10-7 10z"/>|fill',
  'fa-masks-theater': '<path d="M3 5h8v6a4 4 0 01-8 0z"/><path d="M13 9h8v6a4 4 0 01-8 0z"/>|stroke',
  'fa-clapperboard': '<path d="M3 8h18v11a1 1 0 01-1 1H4a1 1 0 01-1-1z"/><path d="M3 8l2-4 4 2-2 4M11 6l4 2-2 4"/>|stroke'
};
html = html.replace(/<i class="fa-solid (fa-[a-z\-]+)([^"]*)"[^>]*><\/i>/g, (full, icon, rest) => {
  const def = ICON[icon];
  if (!def) return full;
  const [body, mode] = def.split('|');
  const extra = (rest || '').trim(); // e.g. text-accent / text-xl
  const paint = mode === 'fill'
    ? 'fill="currentColor"'
    : 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"';
  return `<svg class="${extra}" style="width:1em;height:1em;display:inline-block;vertical-align:-0.125em" viewBox="0 0 24 24" ${paint} aria-hidden="true">${body}</svg>`;
});

// ---------- 4. favicon -> data URI svg ----------
const fav = `data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 48 48'><rect width='48' height='48' rx='12' fill='${BRAND.replace('#', '%23')}'/><text x='24' y='32' font-size='20' font-weight='700' fill='white' text-anchor='middle' font-family='sans-serif'>${LOGO}</text></svg>`;
html = html.replace(/<link rel="icon" href="https:\/\/placehold\.co[^"]*">/, `<link rel="icon" href="${fav}">`);

// ---------- 5. remove external CDN (tailwind cdn, FA, preconnects) ----------
html = html.replace(/<script src="https:\/\/cdn\.tailwindcss\.com"><\/script>\s*/, '');
html = html.replace(/<script>\s*tailwind\.config[\s\S]*?<\/script>\s*/, '');
html = html.replace(/<link rel="stylesheet" href="https:\/\/cdnjs\.cloudflare\.com[^>]*>\s*/, '');
html = html.replace(/<noscript><link rel="stylesheet" href="https:\/\/cdnjs\.cloudflare\.com[^>]*><\/noscript>\s*/, '');
html = html.replace(/<link rel="preconnect"[^>]*>\s*/g, '');

// ---------- 6. inline compiled tailwind before custom <style> ----------
// 12-12 事故:页面样式开头不是 :root 时这里匹配不上 → 整页没 Tailwind(第15~23批全乱)。加兜底 + 插不上直接报错退出
if (/<style>\s*:root\{--/.test(html)) html = html.replace(/<style>(\s*:root\{--)/, `<style>${twcss}</style>\n<style>$1`);
else html = html.replace('<style>', `<style>${twcss}</style>\n<style>`);
if (!html.includes(twcss.slice(0, 80))) { console.error('TAILWIND_NOT_INJECTED ' + DOMAIN); process.exit(3); }

// ---------- 7. externalize the menu IIFE script ----------
// 菜单脚本有三种写法轮换(IIFE / DOMContentLoaded / (w,d)),凡是不带 type 的业务脚本都外置
const jsRe = /<script>\s*((?:\(function|document\.addEventListener)[\s\S]*?)\s*<\/script>/;
const jm = html.match(jsRe);
if (jm) {
  const js = jm[1];
  const jhash = crypto.createHash('sha1').update(js).digest('hex').slice(0, 12);
  fs.writeFileSync(path.join(IDIR, 'app.' + jhash + '.js'), js);
  html = html.replace(jsRe, `<script defer src="/i/app.${jhash}.js"></script>`);
  console.log('externalized js -> app.' + jhash + '.js');
}

// ---------- 7b. org logo png (192) for JSON-LD, point to own domain ----------
(function () {
  const fonts = ['/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf'];
  const font = fonts.find(f => fs.existsSync(f));
  const out = path.join(IDIR, 'logo.png');
  const col = '0x' + BRAND.replace('#', '');          // 用本站主色
  const txt = (LOGO || 'ST').replace(/[^A-Za-z0-9]/g, '').slice(0, 2) || 'ST'; // 用本站字母
  try {
    if (font) {
      cp.execFileSync('ffmpeg', ['-y', '-f', 'lavfi', '-i', `color=c=${col}:s=192x192`,
        '-vf', `drawtext=fontfile=${font}:text=${txt}:fontcolor=white:fontsize=96:x=(w-text_w)/2:y=(h-text_h)/2-6`,
        '-frames:v', '1', out], { stdio: 'ignore' });
    } else {
      cp.execFileSync('ffmpeg', ['-y', '-f', 'lavfi', '-i', `color=c=${col}:s=192x192`, '-frames:v', '1', out], { stdio: 'ignore' });
    }
  } catch (e) {
    cp.execFileSync('ffmpeg', ['-y', '-f', 'lavfi', '-i', `color=c=${col}:s=192x192`, '-frames:v', '1', out], { stdio: 'ignore' });
  }
  console.log('logo.png generated (font=' + (font || 'none') + ', col=' + col + ', txt=' + txt + ')');
})();
html = html.replace(/"logo":"https:\/\/placehold\.co[^"]*"/, `"logo":"https://${SITE}/i/logo.png"`);

// ---------- 8. strip HTML comments + CSS license comments ----------
html = html.replace(/<!--[\s\S]*?-->/g, '');
html = html.replace(/\/\*![\s\S]*?\*\//g, ''); // tailwind license banner (no request, just tidy)

// ---------- write ----------
fs.writeFileSync(path.join(DIST, 'index.html'), html);
// leftover checks
const bad = [];
if (/picsum\.photos|placehold\.co|cdn\.tailwindcss\.com|cdnjs\.cloudflare/.test(html)) bad.push('external CDN leftover');
if (/fa-solid|<i class="fa-/.test(html)) bad.push('FA <i> leftover');
if (/<!--/.test(html)) bad.push('comment leftover');
console.log('--- dist/index.html bytes:', fs.statSync(path.join(DIST, 'index.html')).size);
console.log('--- leftover issues:', bad.length ? bad.join(', ') : 'none');
console.log('--- /i files:', fs.readdirSync(IDIR).length);
