// 渲染器 —— 把零件按骨架/版式拼成一页《建站指令》合规 HTML(供 build_landing.js 收尾)
'use strict';
const C = require('./config');
const P = require('./pools');

const LATIN = { 视频: 'VIDEO', 短剧: 'DRAMA', vlog: 'VLOG', 社区: 'COMMUNITY', 动漫: 'ANIME', 漫画: 'COMICS', 吃瓜: 'BUZZ', 图库: 'GALLERY' };
const L = s => [...String(s)].length;                       // 全角字数
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
function hashAlpha(seed, n) { let s = 2166136261 >>> 0; for (const c of String(seed)) { s ^= c.charCodeAt(0); s = Math.imul(s, 16777619) >>> 0; } let o = ''; for (let i = 0; i < n; i++) { o += String.fromCharCode(97 + (s % 26)); s = Math.imul(s, 16777619) >>> 0; } return o; }
const rid = r => Math.random ? hashAlpha(r() * 1e9, 4) : 'abcd';

// 图片槽位 → 尺寸(尺寸决定 build_landing 分哪类图;photo 大图=hero剧照,h270=更新剧照,其余=写真白名单;manga 全部=封面居中裁)
function dims(slot, img) {
  const P_ = img === 'manga';
  const m = {
    hero: [1600, 900], card: P_ ? [360, 480] : [480, 300], update: P_ ? [360, 480] : [480, 270],
    thumb: [80, 80], featured: P_ ? [600, 800] : [800, 450], shelf: P_ ? [300, 420] : [300, 400],
  };
  return m[slot] || [480, 300];
}
function imed(ctx, slot, alt, cls, extra) {
  const [w, h] = dims(slot, ctx.img);
  const url = `https://picsum.photos/seed/${ctx.prefix}-${slot[0]}${rid(ctx.r)}/${w}/${h}`;
  return `<img src="${url}" width="${w}" height="${h}" ${slot === 'hero' ? 'fetchpriority="high"' : 'loading="lazy" decoding="async"'} alt="${esc(alt)}" class="${cls}">`;
}

// ---------- head ----------
function head(ctx) {
  const og = ctx.ogImage;
  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta http-equiv="Cache-Control" content="no-transform">
<meta name="applicable-device" content="pc,mobile">
<meta name="format-detection" content="telephone=no">
<title>${esc(ctx.title)}</title>
<meta name="description" content="${esc(ctx.desc)}">
<meta name="keywords" content="${esc(ctx.keywords)}">
<link rel="preconnect" href="https://fastly.picsum.photos" crossorigin>
<link rel="preconnect" href="https://placehold.co">
<link rel="preconnect" href="https://cdnjs.cloudflare.com" crossorigin>
<link rel="preload" as="image" href="${og}" fetchpriority="high">
<link rel="canonical" href="${ctx.base}">
<meta property="og:type" content="website">
<meta property="og:locale" content="zh_CN">
<meta property="og:site_name" content="${esc(ctx.keyword)}">
<meta property="og:title" content="${esc(ctx.title)}">
<meta property="og:description" content="${esc(ctx.ogDesc)}">
<meta property="og:image" content="${og}">
<meta property="og:image:width" content="${ctx.img === 'manga' ? 600 : 1600}">
<meta property="og:image:height" content="${ctx.img === 'manga' ? 800 : 900}">
<meta property="og:image:alt" content="${esc(ctx.keyword)}配图">
<meta property="og:url" content="${ctx.base}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="${esc(ctx.title)}">
<meta name="twitter:description" content="${esc(ctx.twDesc)}">
<meta name="twitter:image" content="${og}">
<link rel="icon" href="https://placehold.co/48x48/${ctx.colors.brand.slice(1)}/white?text=${ctx.logoText}">
<script src="https://cdn.tailwindcss.com"></script>
<script>
tailwind.config = { theme: { extend: { colors: { brand: '${ctx.colors.brand}', accent: '${ctx.colors.accent}' } } } };
</script>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css" media="print" onload="this.media='all'">
<noscript><link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css"></noscript>
<style>
${css(ctx)}
</style>
</head>`;
}

function css(ctx) {
  const p = ctx.prefix, b = ctx.colors.brand, a = ctx.colors.accent, st = ctx.style;
  const titleFam = ctx.titleFont ? `.${p}-title{font-family:${ctx.titleFont};}` : '';
  // 12-11:标题长(新标题格式 24~42 字)首屏大字会排三四行 → 按长度把首屏 H1 字号压小
  const tl = L(ctx.title), h1fix = tl > 30 ? `#${p}-top h1{font-size:1.5rem!important;line-height:1.3!important;}@media(min-width:768px){#${p}-top h1{font-size:2.1rem!important;}}` : tl > 22 ? `#${p}-top h1{font-size:1.65rem!important;line-height:1.3!important;}@media(min-width:768px){#${p}-top h1{font-size:2.5rem!important;}}` : '';
  return `:root{--${p}-brand:${b};--${p}-accent:${a};--${p}-rad:${st.radius};}
*{scroll-behavior:smooth;}
body{font-family:${ctx.font};color:#17141c;background:#fff;}
.${p}-soft{background:${hexA(b, .07)};}
.${p}-tag{background:${hexA(b, .1)};color:var(--${p}-brand);}
.${p}-shadow{box-shadow:0 24px 60px -24px rgba(0,0,0,.55);}
.${p}-eyebrow{color:var(--${p}-brand);letter-spacing:.2em;}
.${p}-nav{transition:background .3s,box-shadow .3s;}
.${p}-nav.${p}-stuck{background:rgba(255,255,255,.95);box-shadow:0 6px 22px rgba(20,12,40,.1);backdrop-filter:blur(10px);}
.${p}-nav.${p}-stuck .${p}-nl{color:#322a3a;}
.${p}-nav.${p}-stuck .${p}-bt{color:#17141c;}
.${p}-grad{background:linear-gradient(120deg,var(--${p}-brand),var(--${p}-accent));}
.${p}-card{transition:transform .25s,box-shadow .25s;border-radius:var(--${p}-rad);}
.${p}-card:hover{transform:translateY(-5px);box-shadow:${st.shadow === 'none' ? '0 10px 24px rgba(20,12,40,.12)' : st.shadow};}
.${p}-iw{overflow:hidden;}
.${p}-iw img{transition:transform .5s;}
.${p}-card:hover .${p}-iw img{transform:scale(1.05);}
.${p}-rad{border-radius:var(--${p}-rad);}
.${p}-herobg{filter:brightness(.6) saturate(1.05);}
.${p}-mask{background:linear-gradient(90deg,rgba(14,10,22,.92),rgba(14,10,22,.7) 42%,rgba(14,10,22,.25));}
.${p}-hgrad{${heroBgCss(p, b, a, ctx.heroBg)}}
${titleFam}
.grid>*{min-width:0;}
html,body{max-width:100%;overflow-x:hidden;}
.overflow-x-auto{scrollbar-width:none;}
.overflow-x-auto::-webkit-scrollbar{display:none;}
::selection{background:${hexA(b, .2)};color:${b};}
${h1fix}`; // h1fix 放最后:build_landing 靠「<style>:root{--」定位插 Tailwind,放前面会导致整页没样式(12-12 第15~23批事故)
}
function hexA(hex, al) { const n = parseInt(hex.slice(1), 16); return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${al})`; }
// 首屏背景氛围(四种,各站一眼不同;文字保持白色,零风险)
function heroBgCss(p, b, a, mood) {
  switch (mood) {
    case 'cinema': // 影院深色 + 品牌辉光
      return `background:radial-gradient(900px 440px at 80% -5%,${hexA(a, .45)},transparent),radial-gradient(700px 380px at 0% 10%,${hexA(b, .5)},transparent),linear-gradient(160deg,#17121f,#0b0910);`;
    case 'blobs': // 柔和光斑
      return `background:radial-gradient(600px 600px at 12% 20%,${hexA(a, .55)},transparent),radial-gradient(640px 520px at 88% 70%,${hexA(b, .55)},transparent),linear-gradient(120deg,var(--${p}-brand),var(--${p}-accent));`;
    case 'sweep': // 斜向扫光
      return `background:linear-gradient(115deg,var(--${p}-brand) 0%,var(--${p}-accent) 55%,${hexA(b, .85)} 100%),radial-gradient(500px 300px at 70% 0%,rgba(255,255,255,.18),transparent);background-blend-mode:screen;`;
    default: // aurora(原极光渐变)
      return `background:radial-gradient(1200px 520px at 15% -10%,${hexA(a, .4)},transparent),linear-gradient(135deg,var(--${p}-brand),var(--${p}-accent));`;
  }
}

// ---------- nav ----------
function nav(ctx) {
  const p = ctx.prefix;
  const links = ctx.navSections.map(s => `<a href="#${p}-${s.id}" class="${p}-nl text-white/85 hover:text-accent transition text-[15px]">${s.label}</a>`).join('\n      ');
  const mlinks = ctx.navSections.map(s => `<a href="#${p}-${s.id}" class="text-white/85 py-1">${s.label}</a>`).join('\n      ');
  return `<nav class="${p}-nav fixed inset-x-0 top-0 z-50">
  <div class="max-w-[1280px] mx-auto px-5 h-[72px] flex items-center justify-between">
    <a href="#${p}-top" class="flex items-center gap-3">
      <img src="https://placehold.co/48x48/${ctx.colors.brand.slice(1)}/white?text=${ctx.logoText}" width="48" height="48" alt="${esc(ctx.keyword)}标志" class="w-10 h-10 ${p}-rad">
      <span class="leading-tight">
        <span class="${p}-bt block text-white font-extrabold text-lg">${esc(ctx.keyword)}</span>
        <span class="block text-white/55 text-[11px] tracking-[0.18em]">${ctx.brandSub}</span>
      </span>
    </a>
    <div class="hidden lg:flex items-center gap-7">
      ${links}
    </div>
    <div class="flex items-center gap-3">
      <a href="#${p}-cta" class="hidden sm:inline-flex items-center px-5 py-2.5 rounded-full ${p}-grad text-white text-sm font-semibold hover:opacity-90 transition">${ctx.btnPrimary}</a>
      <button id="${p}-burger" class="lg:hidden text-white px-2" aria-label="展开菜单"><i class="fa-solid fa-bars text-xl" aria-hidden="true"></i></button>
    </div>
  </div>
  <div id="${p}-menu" class="hidden lg:hidden bg-[#140816] border-t border-white/10">
    <div class="px-5 py-4 flex flex-col gap-3">
      ${mlinks}
    </div>
  </div>
</nav>`;
}

// H1 文字=标题原文(规则:大标题=标签页标题);带「 | 」的长标题,后半句换行用小一号字,竖线只给读屏/蜘蛛不显示
function h1t(ctx) {
  const t = ctx.title, m = t.match(/^(.*?) ([|｜]) (.+)$/);
  if (!m) return esc(t);
  return `${esc(m[1])}<span class="sr-only"> ${m[2]} </span><span class="block mt-3 text-[0.5em] leading-snug font-semibold opacity-80">${esc(m[3])}</span>`;
}
module.exports = { h1t, head, nav, css, imed, esc, L, LATIN, hashAlpha, hexA, dims };
