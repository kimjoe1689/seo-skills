// 整站外壳 —— 同一套内容版块,套上完全不同的"外壳"(导航/首屏/整页底色/标题样式/页脚),让各站一眼气质不同
//   classic = 原来的(渐变大首屏 + 透明浮动导航)
//   portal  = 门户型:白色顶栏 + 搜索框 + 分类栏,打开直接是内容,整页浅灰底、版块是白色卡片
//   cinema  = 深色影院型:整页黑底,首屏一张铺满的大剧照 + 播放按钮
//   sidebar = 侧边栏型:左侧固定一列分类导航,右侧内容区
'use strict';
const R = require('./render');
const { pick } = require('./config');
const esc = R.esc, imed = R.imed;

const SHELLS = ['classic', 'portal', 'cinema', 'sidebar', 'magazine', 'app'];

// ---------- 风格皮肤(12-11:用户嫌「整体感觉都差不多」)—— 叠在外壳上面:底色/卡片形状/标题装饰/按钮 ----------
const SKINS = ['plain', 'soft', 'line', 'paper', 'tint', 'block', 'glass', 'pill'];
const SKIN_OK = { cinema: ['plain', 'soft', 'line', 'block', 'pill'], magazine: ['plain', 'line', 'paper', 'block'] };
const skinsFor = shell => SKIN_OK[shell] || SKINS;
function skinCss(ctx) {
  const p = ctx.prefix, b = ctx.colors.brand, a = ctx.colors.accent, k = ctx.skin || 'plain', dark = ctx.shell === 'cinema';
  const light = !dark && ctx.shell !== 'magazine';
  const T = `section:not(#${p}-top) .${p}-title`; // 首屏大标题不加装饰(压在图上看不清)
  if (k === 'soft') return `
.${p}-card,.${p}-rad{border-radius:22px!important;}
.${p}-card{box-shadow:0 18px 40px -22px ${R.hexA(b, .45)}!important;border-color:transparent!important;}
${T}:before{content:'';display:inline-block;width:.5em;height:.5em;border-radius:50%;background:${a};margin-right:.45em;vertical-align:.15em;}
${light ? `.${p}-soft{background:${R.hexA(b, .06)}!important;}` : ''}`;
  if (k === 'line') return `
.${p}-card,.${p}-rad{border-radius:0!important;}
.${p}-card{box-shadow:none!important;border:1px solid ${dark ? '#2a2a33' : '#d9dbe1'}!important;}
.shadow-lg,.shadow-xl,.shadow-2xl{box-shadow:none!important;}
${T}{display:inline-block;padding-bottom:6px;border-bottom:3px solid ${b};}
a.${p}-grad,.${p}-grad.rounded-full,.rounded-full.${p}-grad{border-radius:2px!important;}`;
  if (k === 'paper') return `
${light ? `body{background:#faf6ef!important;}.${p}-soft{background:#f3ede2!important;}` : ''}
.${p}-card{background:#fffdf8!important;border:1px solid #e8dfcf!important;box-shadow:none!important;}
${T}{letter-spacing:.02em;}
${T}:after{content:'';display:block;width:42px;height:2px;background:${b};margin-top:10px;}`;
  if (k === 'tint') return `
${light ? `body{background:${R.hexA(b, .05)}!important;}.${p}-soft{background:${R.hexA(a, .07)}!important;}` : ''}
.${p}-card{border:0!important;box-shadow:0 2px 0 ${R.hexA(b, .18)}!important;border-radius:14px!important;}
${T}{padding-left:14px;border-left:5px solid ${b};}`;
  if (k === 'block') return `
.${p}-card{border:2px solid ${dark ? '#e5e7eb' : '#111827'}!important;border-radius:6px!important;box-shadow:5px 5px 0 ${dark ? b : '#111827'}!important;}
.${p}-rad{border-radius:6px!important;}
${T}{display:inline;background:linear-gradient(transparent 58%,${R.hexA(b, dark ? .45 : .28)} 58%);}
a.${p}-grad{border:2px solid ${dark ? '#e5e7eb' : '#111827'};box-shadow:3px 3px 0 ${dark ? '#e5e7eb' : '#111827'};}`;
  if (k === 'glass') return `
body{background:linear-gradient(160deg,${R.hexA(b, .10)},${R.hexA(a, .08)} 45%,#f8fafc 80%)!important;background-attachment:fixed!important;}
section:not(.${p}-grad){background:transparent!important;}
.${p}-card{background:rgba(255,255,255,.72)!important;backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,.9)!important;box-shadow:0 10px 30px -16px rgba(15,23,42,.25)!important;border-radius:18px!important;}
${T}{background:linear-gradient(90deg,${b},${a});-webkit-background-clip:text;background-clip:text;color:transparent!important;}`;
  if (k === 'pill') return `
.${p}-card{border-radius:14px!important;border:1.5px solid ${R.hexA(b, .28)}!important;box-shadow:none!important;}
a.${p}-grad,.${p}-tag{border-radius:999px!important;}
a.${p}-grad{background:transparent!important;color:${b}!important;border:2px solid ${b};}
${T}{display:inline-block;padding:4px 16px;border-radius:999px;background:${R.hexA(b, dark ? .25 : .1)};}`;
  return '';
}

// ---------- 额外样式(写在 <style> 里,类名带本站前缀) ----------
function css(ctx) { return shellCss(ctx) + skinCss(ctx); }
function shellCss(ctx) {
  const p = ctx.prefix, b = ctx.colors.brand, s = ctx.shell;
  if (s === 'portal') return `
body.${p}-pt{background:#f3f4f6;}
.${p}-pt section:not(.${p}-ptop):not(.${p}-grad){padding-top:10px!important;padding-bottom:10px!important;background:transparent!important;}
.${p}-pt section:not(.${p}-ptop):not(.${p}-grad)>div{background:#fff;border-radius:14px;padding-top:22px;padding-bottom:24px;box-shadow:0 1px 3px rgba(15,23,42,.06);}
.${p}-pt .${p}-title{font-size:20px!important;line-height:1.35!important;padding-left:12px;border-left:4px solid ${b};}
.${p}-pt .${p}-eyebrow{display:none;}
.${p}-pt .mb-9,.${p}-pt .mb-10{margin-bottom:16px!important;}
.${p}-pt .shadow-lg,.${p}-pt .shadow-xl{box-shadow:none!important;}
.${p}-pt .${p}-card{border:1px solid #eef0f3;}
.${p}-pt footer{background:#fff!important;border-top:1px solid #e5e7eb;}
.${p}-pt footer *{color:#4b5563!important;}
.${p}-pt footer h3,.${p}-pt footer .font-bold{color:#111827!important;}
.${p}-pt footer .border-white\\/10{border-color:#e5e7eb!important;}
.${p}-pt footer .bg-white\\/10{background:#f3f4f6!important;}
.${p}-tab{position:relative;}
.${p}-tab:hover{color:${b};}
.${p}-tab.${p}-on{color:${b};font-weight:700;}
.${p}-tab.${p}-on:after{content:'';position:absolute;left:0;right:0;bottom:-11px;height:3px;border-radius:3px;background:${b};}`;
  if (s === 'cinema') return `
body.${p}-dk{background:#0c0c10;color:#e5e7eb;}
.${p}-dk section:not(.${p}-grad){background:transparent!important;}
.${p}-dk .bg-white{background:#17171f!important;}
.${p}-dk .${p}-soft{background:#121219!important;}
.${p}-dk .text-gray-900,.${p}-dk .text-gray-800{color:#f3f4f6!important;}
.${p}-dk .text-gray-700,.${p}-dk .text-gray-600{color:#c3c5ce!important;}
.${p}-dk .text-gray-500,.${p}-dk .text-gray-400{color:#8b8d98!important;}
.${p}-dk .border-gray-100,.${p}-dk .border-gray-200,.${p}-dk .border-t{border-color:#24242d!important;}
.${p}-dk .bg-gray-50,.${p}-dk .bg-gray-100{background:#1c1c25!important;}
.${p}-dk .bg-black\\/5{background:rgba(255,255,255,.08)!important;}
.${p}-dk .text-gray-700.bg-black\\/5,.${p}-dk a.bg-black\\/5{color:#d1d5db!important;}
.${p}-dk .shadow-lg,.${p}-dk .shadow-xl{box-shadow:0 14px 34px -14px rgba(0,0,0,.9)!important;}
.${p}-dk .${p}-card{border-color:#24242d!important;}
.${p}-dk .${p}-title{letter-spacing:.03em;}
.${p}-dk .${p}-nav.${p}-stuck{background:rgba(10,10,14,.94)!important;box-shadow:0 1px 0 #1f1f27!important;}
.${p}-dk .${p}-nav.${p}-stuck .${p}-nl,.${p}-dk .${p}-nav.${p}-stuck .${p}-bt{color:#fff!important;}
.${p}-dk footer{background:#08080b!important;}
.${p}-cfade{background:linear-gradient(to top,#0c0c10 0%,rgba(12,12,16,.75) 38%,rgba(12,12,16,.15) 70%,rgba(12,12,16,.35) 100%);}
.${p}-cside{background:linear-gradient(90deg,rgba(12,12,16,.92) 0%,rgba(12,12,16,.55) 40%,transparent 75%);}`;
  if (s === 'sidebar') {
    const dark = ctx.sideDark;
    return `
body.${p}-sb{background:${dark ? '#f7f7f9' : '#ffffff'};}
.${p}-side{background:${dark ? '#121218' : '#fafafa'};border-right:1px solid ${dark ? '#1f1f27' : '#ececf0'};}
.${p}-side .${p}-sl{color:${dark ? '#c9cad3' : '#3f3f46'};}
.${p}-side .${p}-sl:hover{background:${R.hexA(b, dark ? .22 : .1)};color:${dark ? '#fff' : b};}
.${p}-side .${p}-sh{color:${dark ? '#6b6d78' : '#9ca3af'};}
.${p}-side .${p}-sbr{color:${dark ? '#fff' : '#111827'};}
.${p}-sb .${p}-title{font-size:22px!important;}
.${p}-sb .${p}-eyebrow{opacity:.75;}
@media (min-width:1024px){.${p}-main{padding-left:16rem;}}`;
  }
  if (s === 'magazine') return `
body.${p}-mg{background:#fbfaf7;color:#1a1a1a;}
.${p}-serif{font-family:"Noto Serif SC","Source Han Serif SC","Songti SC","STSong","SimSun",serif;font-weight:600;}
.${p}-mono{font-family:ui-monospace,"SFMono-Regular",Menlo,Consolas,monospace;letter-spacing:.06em;}
.${p}-mg .${p}-title{font-family:"Noto Serif SC","Source Han Serif SC","Songti SC","STSong","SimSun",serif!important;font-weight:600!important;}
.${p}-mg section:not(.${p}-grad){background:transparent!important;}
.${p}-mg .${p}-eyebrow{display:none;}
.${p}-mg .shadow-lg,.${p}-mg .shadow-xl,.${p}-mg .shadow-2xl{box-shadow:none!important;}
.${p}-mg .${p}-card{border-radius:0!important;border:0!important;border-bottom:1px solid #e5e2dc!important;}
.${p}-mg .${p}-rad{border-radius:2px!important;}
.${p}-mg .${p}-grad{background:#1a1a1a!important;}
.${p}-mg .${p}-soft{background:#f3f1ec!important;}`;
  if (s === 'app') return `
body.${p}-ap{background:#f2f3f7;}
@media (max-width:767px){body.${p}-ap{padding-bottom:64px;}}
.${p}-ap section:not(.${p}-grad){background:transparent!important;}
.${p}-ap .${p}-rad{border-radius:18px!important;}
.${p}-ap .${p}-card{border:0!important;border-radius:18px!important;}
.${p}-ap .${p}-eyebrow{display:none;}
.${p}-ap .shadow-lg,.${p}-ap .shadow-xl{box-shadow:0 1px 3px rgba(15,23,42,.06)!important;}
.${p}-phone{border:10px solid #111;border-radius:2.6rem;box-shadow:0 30px 60px -20px rgba(15,23,42,.45);}`;
  return '';
}

const SEARCH = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>';
const BURGER = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>';
const logoImg = (ctx, cls) => `<img src="https://placehold.co/48x48/${ctx.colors.brand.slice(1)}/white?text=${ctx.logoText}" width="48" height="48" alt="${esc(ctx.keyword)}标志" class="${cls}">`;
const tabs = ctx => [{ id: 'top', label: '首页' }, ...ctx.dimRows.slice(0, 6).map(d => ({ id: d.id, label: d.name })), { id: 'rank', label: ctx.rankName }, { id: 'faq', label: '常见问题' }];

// ---------- 导航 ----------
function nav(ctx) {
  const p = ctx.prefix, s = ctx.shell;
  const mlinks = ctx.navSections.map(x => `<a href="#${p}-${x.id}" class="py-1.5">${esc(x.label)}</a>`).join('\n      ');
  if (s === 'portal') {
    const hint = ctx.tags.slice(0, 2).join(' / ');
    return `<header class="${p}-nav sticky top-0 z-50 bg-white border-b border-gray-200">
  <div class="max-w-[1280px] mx-auto px-4 h-16 flex items-center gap-4">
    <a href="#${p}-top" class="flex items-center gap-2.5 shrink-0">${logoImg(ctx, `w-9 h-9 ${p}-rad`)}<span class="${p}-bt font-extrabold text-gray-900 text-lg">${esc(ctx.keyword)}</span></a>
    <label class="hidden md:flex flex-1 max-w-xl items-center gap-2 bg-gray-100 rounded-full px-4 h-10 text-gray-500">${SEARCH}<input type="search" placeholder="搜 ${esc(hint)}" aria-label="站内搜索" class="bg-transparent flex-1 outline-none text-sm text-gray-700"></label>
    <a href="#${p}-faq" class="${p}-nl ml-auto hidden sm:inline text-sm text-gray-600 hover:text-gray-900">帮助</a>
    <a href="#${p}-${ctx.firstId}" class="hidden sm:inline-flex items-center px-4 h-9 rounded-full ${p}-grad text-white text-sm font-semibold">${esc(ctx.btnPrimary)}</a>
    <button id="${p}-burger" class="md:hidden ml-auto text-gray-700 p-1" aria-label="展开菜单">${BURGER}</button>
  </div>
  <div class="border-t border-gray-100 hidden md:block"><div class="max-w-[1280px] mx-auto px-4 h-11 flex items-center gap-7 overflow-x-auto text-[15px] text-gray-700 whitespace-nowrap">
    ${tabs(ctx).map((t, i) => `<a href="#${p}-${t.id}" class="${p}-tab${i === 0 ? ` ${p}-on` : ''}">${esc(t.label)}</a>`).join('\n    ')}
  </div></div>
  <div id="${p}-menu" class="hidden md:hidden border-t border-gray-100 bg-white"><div class="px-5 py-3 flex flex-col text-gray-700">
      ${mlinks}
  </div></div>
</header>`;
  }
  if (s === 'cinema') {
    return `<nav class="${p}-nav fixed inset-x-0 top-0 z-50 bg-gradient-to-b from-black/70 to-transparent">
  <div class="max-w-[1400px] mx-auto px-6 h-16 flex items-center gap-8">
    <a href="#${p}-top" class="flex items-center gap-2 shrink-0"><span class="w-2.5 h-2.5 rounded-full ${p}-grad"></span><span class="${p}-bt text-white font-black text-xl tracking-wide">${esc(ctx.keyword)}</span></a>
    <div class="hidden lg:flex items-center gap-6 text-sm">
      ${ctx.navSections.slice(0, 5).map(x => `<a href="#${p}-${x.id}" class="${p}-nl text-white/75 hover:text-white">${esc(x.label)}</a>`).join('\n      ')}
    </div>
    <div class="ml-auto flex items-center gap-4 text-white/85">
      <a href="#${p}-tagwall" class="hidden sm:inline" aria-label="找片">${SEARCH}</a>
      <a href="#${p}-rank" class="hidden sm:inline-flex items-center px-3.5 h-8 rounded text-sm bg-white/10 hover:bg-white/20">${esc(ctx.rankName)}</a>
      <button id="${p}-burger" class="lg:hidden p-1" aria-label="展开菜单">${BURGER}</button>
    </div>
  </div>
  <div id="${p}-menu" class="hidden lg:hidden bg-black/95"><div class="px-6 py-3 flex flex-col text-white/85">
      ${mlinks}
  </div></div>
</nav>`;
  }
  if (s === 'sidebar') {
    const items = ctx.dimRows.map((d, i) => `<a href="#${p}-${d.id}" class="${p}-sl flex items-center gap-3 px-3 py-2 rounded-lg text-sm"><span class="${p}-sh w-5 text-xs tabular-nums">${String(i + 1).padStart(2, '0')}</span>${esc(d.name)}</a>`).join('\n      ');
    return `<aside class="${p}-side hidden lg:flex fixed inset-y-0 left-0 w-64 flex-col z-40 overflow-y-auto">
  <a href="#${p}-top" class="flex items-center gap-3 px-5 h-20 shrink-0">${logoImg(ctx, `w-10 h-10 ${p}-rad`)}<span class="leading-tight"><span class="${p}-sbr block font-extrabold">${esc(ctx.keyword)}</span><span class="${p}-sh block text-[11px] tracking-[0.15em]">${esc(ctx.brandSub)}</span></span></a>
  <div class="px-4 pb-3"><a href="#${p}-tagwall" class="${p}-sl flex items-center gap-2 h-10 px-3 rounded-lg border border-gray-200/40 text-sm">${SEARCH}<span>找内容</span></a></div>
  <p class="${p}-sh px-5 pt-3 pb-2 text-[11px] tracking-[0.2em]">${esc(pick(['分类', '栏目', '浏览', '频道'], ctx.r))}</p>
  <div class="px-2 flex flex-col gap-0.5">
      ${items}
  </div>
  <p class="${p}-sh px-5 pt-5 pb-2 text-[11px] tracking-[0.2em]">${esc(pick(['更多', '其他', '常用'], ctx.r))}</p>
  <div class="px-2 flex flex-col gap-0.5">
      <a href="#${p}-rank" class="${p}-sl px-3 py-2 rounded-lg text-sm">${esc(ctx.rankName)}</a>
      <a href="#${p}-reviews" class="${p}-sl px-3 py-2 rounded-lg text-sm">编辑点评</a>
      <a href="#${p}-faq" class="${p}-sl px-3 py-2 rounded-lg text-sm">常见问题</a>
  </div>
  <div class="mt-auto p-4"><a href="#${p}-${ctx.firstId}" class="flex items-center justify-center h-11 rounded-lg ${p}-grad text-white text-sm font-semibold">${esc(ctx.btnPrimary)}</a></div>
</aside>
<nav class="${p}-nav lg:hidden sticky top-0 z-50 bg-white border-b border-gray-200">
  <div class="px-4 h-14 flex items-center justify-between">
    <a href="#${p}-top" class="flex items-center gap-2">${logoImg(ctx, `w-8 h-8 ${p}-rad`)}<span class="font-extrabold text-gray-900">${esc(ctx.keyword)}</span></a>
    <button id="${p}-burger" class="text-gray-700 p-1" aria-label="展开菜单">${BURGER}</button>
  </div>
  <div id="${p}-menu" class="hidden border-t border-gray-100"><div class="px-5 py-3 flex flex-col text-gray-700">
      ${mlinks}
  </div></div>
</nav>`;
  }
  if (s === 'magazine') {
    const d = new Date(); const date = `${d.getFullYear()}.${String(d.getMonth() + 1).padStart(2, '0')}.${String(d.getDate()).padStart(2, '0')}`;
    return `<header class="${p}-nav border-b border-gray-900 bg-[#fbfaf7]">
  <div class="max-w-[1280px] mx-auto px-5 flex items-center justify-between h-9 text-xs text-gray-500 ${p}-mono border-b border-gray-200"><span>${date}</span><span class="hidden sm:inline">${esc(pick(['每日更新', '本期精选', '今日导读'], ctx.r))}</span><button id="${p}-burger" class="md:hidden text-gray-700" aria-label="展开菜单">${BURGER}</button></div>
  <div class="max-w-[1280px] mx-auto px-5 py-6 text-center"><a href="#${p}-top" class="${p}-serif ${p}-bt text-4xl md:text-5xl text-gray-900 tracking-wide">${esc(ctx.keyword)}</a><p class="${p}-mono text-[11px] text-gray-500 mt-2">${esc(ctx.brandSub)}</p></div>
  <div class="hidden md:block border-t border-gray-200"><div class="max-w-[1280px] mx-auto px-5 h-11 flex items-center justify-center gap-8 text-sm text-gray-800">
    ${ctx.navSections.map(x => `<a href="#${p}-${x.id}" class="${p}-nl hover:underline underline-offset-4">${esc(x.label)}</a>`).join('\n    ')}
  </div></div>
  <div id="${p}-menu" class="hidden md:hidden border-t border-gray-200"><div class="px-5 py-3 flex flex-col text-gray-800">
      ${mlinks}
  </div></div>
</header>`;
  }
  if (s === 'app') {
    const tabsB = [{ id: 'top', l: '首页' }, { id: ctx.dimRows[0].id, l: pick(['发现', '推荐', '精选'], ctx.r) }, { id: 'rank', l: '排行' }, { id: 'faq', l: pick(['帮助', '我的', '更多'], ctx.r) }];
    return `<nav class="${p}-nav sticky top-0 z-50 bg-white/90 backdrop-blur border-b border-gray-200">
  <div class="max-w-[1280px] mx-auto px-5 h-14 flex items-center justify-between">
    <a href="#${p}-top" class="flex items-center gap-2">${logoImg(ctx, 'w-8 h-8 rounded-xl')}<span class="${p}-bt font-bold text-gray-900">${esc(ctx.keyword)}</span></a>
    <div class="hidden md:flex items-center gap-6 text-sm text-gray-600">${ctx.navSections.slice(0, 5).map(x => `<a href="#${p}-${x.id}" class="${p}-nl hover:text-gray-900">${esc(x.label)}</a>`).join('')}</div>
    <a href="#${p}-${ctx.firstId}" class="px-4 h-8 inline-flex items-center rounded-full ${p}-grad text-white text-sm font-semibold">${esc(pick(['打开', '立即体验', '马上用'], ctx.r))}</a>
    <button id="${p}-burger" class="hidden" aria-label="展开菜单">${BURGER}</button>
  </div>
  <div id="${p}-menu" class="hidden"></div>
</nav>
<div class="md:hidden fixed bottom-0 inset-x-0 z-50 bg-white border-t border-gray-200 h-16 flex justify-around items-center text-xs text-gray-600">${tabsB.map((t, i) => `<a href="#${p}-${t.id}" class="flex flex-col items-center gap-1 ${i === 0 ? 'text-accent' : ''}"><span class="w-5 h-5 rounded-md ${i === 0 ? `${p}-grad` : 'bg-gray-300'}"></span>${esc(t.l)}</a>`).join('')}</div>`;
  }
  return '';
}

// ---------- 每个外壳的第 2、3 种首屏(shellHero=1/2;返回 null 用原来那种) ----------
function heroAlt(ctx, ogImg, chips) {
  const p = ctx.prefix, s = ctx.shell, v = ctx.shellHero || 0, manga = ctx.img === 'manga';
  if (!v || s === 'classic') return null;
  const c = ctx.cards, to = `#${p}-${ctx.firstId}`;
  const ar = manga ? 'aspect-[3/4]' : 'aspect-video';
  const btn = (txt, cls) => `<a href="${to}" class="inline-flex items-center px-7 h-12 rounded-lg ${p}-grad text-white font-semibold ${cls || ''}" aria-label="播放">${esc(txt)}</a>`;
  const thumb = (x, kind, cls) => `<a href="${to}" class="block group">${imed(ctx, kind, x.title + '配图', `w-full ${cls} object-cover ${p}-rad group-hover:opacity-90`)}<span class="block mt-2 text-sm font-semibold text-gray-900 truncate">${esc(x.title)}</span><span class="block text-xs text-gray-500">${esc(x.status)}</span></a>`;
  if (s === 'portal' && v === 1) // 通栏大横幅 + 下面一排 4 个
    return `<section id="${p}-top" class="${p}-ptop bg-white">
  <div class="max-w-[1280px] mx-auto px-4 pt-5 pb-6">
    <a href="${to}" class="relative block overflow-hidden ${p}-rad" aria-label="播放">${ogImg(ctx.keyword + '横幅', `w-full ${manga ? 'aspect-[16/7]' : 'aspect-[21/8]'} object-cover`)}
      <span class="absolute inset-0 bg-gradient-to-r from-black/80 via-black/40 to-transparent"></span>
      <span class="absolute left-6 md:left-10 top-1/2 -translate-y-1/2 max-w-xl"><h1 class="text-2xl md:text-4xl font-black text-white leading-tight">${R.h1t(ctx)}</h1><span class="block text-white/80 mt-3 text-sm md:text-base">${esc(ctx.heroSub)}</span><span class="inline-flex mt-5 px-6 h-11 items-center rounded-full bg-white text-gray-900 font-semibold text-sm">${esc(ctx.btnPrimary)}</span></span></a>
    <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mt-5">${c.slice(1, 5).map(x => thumb(x, manga ? 'shelf' : 'card', ar)).join('')}</div>
  </div>
</section>`;
  if (s === 'portal' && v === 2) // 左边大字 + 右边 2x2 宫格
    return `<section id="${p}-top" class="${p}-ptop bg-white">
  <div class="max-w-[1280px] mx-auto px-4 py-8 grid lg:grid-cols-2 gap-8 items-center">
    <div><p class="text-sm font-semibold text-accent mb-3">${esc(ctx.eyebrow)}</p><h1 class="text-3xl md:text-4xl font-extrabold text-gray-900 leading-tight">${R.h1t(ctx)}</h1><p class="text-gray-600 mt-4 leading-relaxed">${esc(ctx.heroSub)}</p>
      <div class="flex flex-wrap gap-2 mt-5">${chips('px-3 py-1 rounded-md bg-gray-100 text-gray-700 text-sm')}</div><div class="mt-6">${btn(ctx.btnPrimary)}</div></div>
    <div class="grid grid-cols-2 gap-3"><a href="${to}" class="col-span-2 block overflow-hidden ${p}-rad">${ogImg(c[0].title + '推荐', `w-full ${manga ? 'aspect-[4/3]' : 'aspect-[2/1]'} object-cover`)}</a>${c.slice(1, 3).map(x => `<a href="${to}" class="block overflow-hidden ${p}-rad">${imed(ctx, manga ? 'shelf' : 'card', x.title + '配图', `w-full ${ar} object-cover`)}</a>`).join('')}</div>
  </div>
</section>`;
  if (s === 'cinema' && v === 1) // 左文右边一摞海报(不铺满)
    return `<header id="${p}-top" class="relative pt-28 pb-16 overflow-hidden">
  <div class="absolute inset-0 opacity-50 ${p}-hgrad"></div>
  <div class="relative max-w-[1400px] mx-auto px-6 grid md:grid-cols-2 gap-10 items-center">
    <div><p class="text-xs tracking-[0.35em] text-accent mb-4">${esc(ctx.eyebrow)}</p><h1 class="text-3xl md:text-5xl font-black text-white leading-tight">${R.h1t(ctx)}</h1><p class="text-white/75 mt-5 max-w-xl leading-relaxed">${esc(ctx.heroSub)}</p><div class="flex gap-3 mt-7 flex-wrap">${btn(pick(['立即播放', '开始观看', '马上看'], ctx.r), 'rounded-md')}<a href="#${p}-rank" class="inline-flex items-center px-6 h-12 rounded-md bg-white/10 text-white">${esc(ctx.rankName)}</a></div></div>
    <div class="grid grid-cols-3 gap-3"><div class="col-span-2 row-span-2 overflow-hidden ${p}-rad">${ogImg(c[0].title + '海报', 'w-full h-full object-cover aspect-[3/4]')}</div>${c.slice(1, 3).map(x => `<div class="overflow-hidden ${p}-rad">${imed(ctx, 'shelf', x.title + '海报', 'w-full aspect-[3/4] object-cover')}</div>`).join('')}</div>
  </div>
</header>`;
  if (s === 'cinema' && v === 2) // 居中大标题 + 底部一排海报条
    return `<header id="${p}-top" class="relative pt-32 pb-10 overflow-hidden text-center">
  ${ogImg(ctx.keyword + '背景', 'absolute inset-0 w-full h-full object-cover opacity-30')}
  <div class="absolute inset-0 bg-gradient-to-b from-black/40 via-[#0c0c10]/70 to-[#0c0c10]"></div>
  <div class="relative max-w-[1100px] mx-auto px-6"><p class="text-xs tracking-[0.35em] text-accent mb-4">${esc(ctx.eyebrow)}</p><h1 class="text-3xl md:text-5xl font-black text-white leading-tight">${R.h1t(ctx)}</h1><p class="text-white/75 mt-5 leading-relaxed">${esc(ctx.heroSub)}</p><div class="mt-7">${btn(ctx.btnPrimary, 'rounded-full')}</div></div>
  <div class="relative max-w-[1400px] mx-auto px-6 mt-12 flex gap-4 overflow-x-auto pb-2">${c.slice(1, 8).map(x => `<a href="${to}" class="shrink-0 w-36 md:w-44">${imed(ctx, 'shelf', x.title + '海报', `w-full aspect-[3/4] object-cover ${p}-rad`)}</a>`).join('')}</div>
</header>`;
  if (s === 'sidebar' && v === 1) // 一整张横幅,字压在图上
    return `<header id="${p}-top" class="px-5 lg:px-10 pt-7 pb-8">
  <a href="${to}" class="relative block overflow-hidden ${p}-rad" aria-label="播放">${ogImg(ctx.keyword + '横幅', `w-full ${manga ? 'aspect-[16/8]' : 'aspect-[16/7]'} object-cover`)}<span class="absolute inset-0 bg-gradient-to-t from-black/85 via-black/30 to-transparent"></span>
    <span class="absolute left-6 right-6 bottom-6"><h1 class="text-2xl md:text-4xl font-black text-white leading-tight max-w-3xl">${R.h1t(ctx)}</h1><span class="block text-white/80 mt-3 max-w-2xl">${esc(ctx.heroSub)}</span></span></a>
  <div class="flex flex-wrap gap-2 mt-5">${chips(`${p}-tag px-3 py-1 rounded-full text-sm`)}</div>
</header>`;
  if (s === 'sidebar' && v === 2) // 标题 + 带编号的今日 TOP5 列表
    return `<header id="${p}-top" class="px-5 lg:px-10 pt-8 pb-8 border-b border-gray-100 grid lg:grid-cols-5 gap-8">
  <div class="lg:col-span-3"><h1 class="text-2xl md:text-4xl font-extrabold text-gray-900 leading-tight">${R.h1t(ctx)}</h1><p class="text-gray-500 mt-4 leading-relaxed">${esc(ctx.heroSub)}</p><a href="${to}" class="block mt-6 overflow-hidden ${p}-rad">${ogImg(c[0].title + '推荐', `w-full ${manga ? 'aspect-[4/3]' : 'aspect-video'} object-cover`)}</a></div>
  <div class="lg:col-span-2"><p class="text-sm font-bold text-gray-900 mb-3">${esc(pick(['今日 TOP5', '大家都在看', '热度前五'], ctx.r))}</p><ol class="space-y-3">${c.slice(1, 6).map((x, i) => `<li><a href="${to}" class="flex gap-3 items-center"><span class="w-7 h-7 shrink-0 rounded-md ${i < 3 ? p + '-grad text-white' : 'bg-gray-100 text-gray-500'} text-sm font-bold flex items-center justify-center">${i + 1}</span>${imed(ctx, 'thumb', x.title + '配图', `w-16 ${manga ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover ${p}-rad shrink-0`)}<span class="min-w-0"><span class="block text-sm font-semibold text-gray-900 truncate">${esc(x.title)}</span><span class="block text-xs text-gray-500">${esc(x.status)} · ${x.tag}</span></span></a></li>`).join('')}</ol></div>
</header>`;
  if (s === 'magazine' && v === 1) // 封面式:超大居中标题 + 通栏图 + 三栏导读
    return `<section id="${p}-top" class="py-10">
  <div class="max-w-[1280px] mx-auto px-5 text-center"><p class="${p}-mono text-xs text-gray-500 mb-4">${esc(ctx.eyebrow)}</p><h1 class="${p}-serif text-3xl md:text-6xl text-gray-900 leading-tight max-w-5xl mx-auto">${R.h1t(ctx)}</h1><p class="text-gray-600 mt-5 max-w-2xl mx-auto">${esc(ctx.heroSub)}</p></div>
  <div class="max-w-[1280px] mx-auto px-5 mt-8"><a href="${to}" class="block">${ogImg(ctx.keyword + '封面', `w-full ${manga ? 'aspect-[16/8]' : 'aspect-[21/9]'} object-cover`)}</a>
    <div class="grid md:grid-cols-3 gap-8 mt-6 border-t border-gray-900 pt-5">${c.slice(1, 4).map((x, i) => `<a href="${to}" class="block"><span class="${p}-mono text-xs text-gray-400">${String(i + 1).padStart(2, '0')}</span><span class="${p}-serif block text-lg text-gray-900 mt-1">${esc(x.title)}</span><span class="block text-sm text-gray-500 mt-1">${esc(x.blurb)}</span></a>`).join('')}</div></div>
</section>`;
  if (s === 'magazine' && v === 2) // 左图右文
    return `<section id="${p}-top" class="py-10">
  <div class="max-w-[1280px] mx-auto px-5 grid md:grid-cols-2 gap-10 items-center">
    <a href="${to}" class="block">${ogImg(ctx.keyword + '头条配图', `w-full ${manga ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}</a>
    <div><p class="${p}-mono text-xs text-gray-500 border-b border-gray-900 pb-2 mb-5">${esc(pick(['本期头条', '编辑推荐', '今日要看'], ctx.r))}</p><h1 class="${p}-serif text-3xl md:text-5xl text-gray-900 leading-tight">${R.h1t(ctx)}</h1><p class="text-gray-600 mt-5 leading-relaxed">${esc(ctx.heroSub)}</p><a href="${to}" class="inline-block mt-6 ${p}-mono text-sm text-gray-900 border-b-2 border-gray-900 pb-1">${esc(ctx.btnPrimary)} →</a></div>
  </div>
</section>`;
  if (s === 'app' && (v === 1 || v === 2)) {
    const users = pick(['12万', '38万', '56万', '9.6万', '21万', '70万'], ctx.r);
    const phone = (img, cls) => `<div class="${p}-phone w-[200px] md:w-[230px] overflow-hidden bg-black ${cls || ''}">${img}</div>`;
    if (v === 1) // 手机在左、文字在右
      return `<section id="${p}-top" class="py-10 md:py-14">
  <div class="max-w-[1180px] mx-auto px-5 grid md:grid-cols-2 gap-10 items-center">
    <div class="flex justify-center md:order-1 order-2">${phone(ogImg(c[0].title + '界面预览', 'w-full aspect-[9/16] object-cover'))}</div>
    <div class="md:order-2 order-1"><p class="text-sm text-gray-500">${esc(ctx.heroNote)}</p><h1 class="text-3xl md:text-4xl font-extrabold text-gray-900 mt-3 leading-snug">${R.h1t(ctx)}</h1><p class="text-gray-600 mt-4 leading-relaxed">${esc(ctx.heroSub)}</p><div class="mt-7">${btn(pick(['立即体验', '马上开看', '打开看看'], ctx.r), 'rounded-2xl')}</div></div>
  </div>
</section>`;
    return `<section id="${p}-top" class="py-10 md:py-14 text-center">
  <div class="max-w-[1000px] mx-auto px-5"><h1 class="text-3xl md:text-5xl font-extrabold text-gray-900 leading-tight">${R.h1t(ctx)}</h1><p class="text-gray-600 mt-4">${esc(ctx.heroSub)}</p><div class="mt-6">${btn(pick(['立即体验', '马上开看', '打开看看'], ctx.r), 'rounded-full')}</div>
    <div class="flex justify-center items-end gap-4 md:gap-6 mt-10">${phone(imed(ctx, 'shelf', c[1].title + '界面', 'w-full aspect-[9/16] object-cover'), 'hidden sm:block -rotate-6 opacity-90')}${phone(ogImg(c[0].title + '界面预览', 'w-full aspect-[9/16] object-cover'))}${phone(imed(ctx, 'shelf', c[2].title + '界面', 'w-full aspect-[9/16] object-cover'), 'hidden sm:block rotate-6 opacity-90')}</div></div>
</section>`;
  }
  return null;
}

// ---------- 首屏(每套都只有一个 H1 = 标题;首图用 ctx.ogImage 与 preload 对上) ----------
function hero(ctx) {
  const p = ctx.prefix, s = ctx.shell, manga = ctx.img === 'manga';
  const c0 = ctx.cards[0], c1 = ctx.cards[1], c2 = ctx.cards[2];
  const ogImg = (alt, cls) => `<img src="${ctx.ogImage}" width="${ctx.ogW}" height="${ctx.ogH}" fetchpriority="high" alt="${esc(alt)}" class="${cls}">`;
  const chips = (cls) => ctx.tags.slice(0, 6).map(t => `<a href="#${p}-tagwall" class="${cls}">${esc(t)}</a>`).join('');
  // 12-11:用户嫌「首屏都差不多」→ 每个外壳再加 2 种首屏(shellHero 1/2),0 = 原来那种
  const alt = heroAlt(ctx, ogImg, chips);
  if (alt) return alt;
  if (s === 'portal') {
    const main = manga
      ? `<div class="grid grid-cols-3 md:grid-cols-6 gap-3">
      <a href="#${p}-${ctx.firstId}" class="col-span-3 md:col-span-2 md:row-span-2 relative block overflow-hidden ${p}-rad">${ogImg(ctx.keyword + '推荐封面', 'w-full h-full object-cover aspect-[3/4]')}<span class="absolute inset-x-0 bottom-0 p-3 bg-gradient-to-t from-black/80 to-transparent text-white text-sm font-semibold">${esc(c0.title)}</span></a>
      ${ctx.cards.slice(1, 9).map(c => `<a href="#${p}-${ctx.firstId}" class="relative block overflow-hidden ${p}-rad">${imed(ctx, 'shelf', c.title + '封面', 'w-full aspect-[3/4] object-cover')}<span class="absolute inset-x-0 bottom-0 px-2 py-1.5 bg-gradient-to-t from-black/75 to-transparent text-white text-xs truncate">${esc(c.title)}</span></a>`).join('\n      ')}
    </div>`
      : `<div class="grid md:grid-cols-3 gap-3">
      <a href="#${p}-${ctx.firstId}" class="md:col-span-2 relative block overflow-hidden ${p}-rad" aria-label="播放">${ogImg(ctx.keyword + '推荐大图', 'w-full aspect-video object-cover')}
        <span class="absolute inset-x-0 bottom-0 p-5 bg-gradient-to-t from-black/85 via-black/40 to-transparent"><span class="inline-block text-[11px] px-2 py-0.5 rounded ${p}-grad text-white mb-2">${esc(ctx.eyebrow)}</span><span class="block text-white text-xl md:text-2xl font-bold">${esc(c0.title)}</span><span class="block text-white/75 text-sm mt-1">${esc(c0.blurb)}</span></span></a>
      <div class="grid grid-cols-2 md:grid-cols-1 gap-3">
        ${[c1, c2].map(c => `<a href="#${p}-${ctx.firstId}" class="relative block overflow-hidden ${p}-rad">${imed(ctx, 'featured', c.title + '配图', 'w-full aspect-video object-cover')}<span class="absolute inset-x-0 bottom-0 px-3 py-2 bg-gradient-to-t from-black/80 to-transparent text-white text-sm font-semibold">${esc(c.title)}</span></a>`).join('\n        ')}
      </div>
    </div>`;
    return `<section id="${p}-top" class="${p}-ptop bg-white">
  <div class="max-w-[1280px] mx-auto px-4 pt-5 pb-6">
    <div class="flex items-end justify-between flex-wrap gap-2 mb-4">
      <h1 class="text-xl md:text-2xl font-bold text-gray-900">${R.h1t(ctx)}</h1>
      <p class="text-sm text-gray-500">${esc(ctx.heroSub)}</p>
    </div>
    ${main}
    <div class="flex items-center gap-2 flex-wrap mt-4 text-sm"><span class="text-gray-400">${esc(pick(['热搜:', '大家在搜:', '热门:'], ctx.r))}</span>${chips(`px-3 py-1 rounded-full bg-gray-100 text-gray-600 hover:text-gray-900`)}</div>
  </div>
</section>`;
  }
  if (s === 'cinema') {
    const meta = `<div class="flex items-center gap-3 flex-wrap text-sm text-white/70 mt-4"><span class="text-accent font-bold">${c0.tag}</span><span>${esc(c0.genre || '')}</span><span>${esc(c0.count || '')}</span><span>${esc(c0.status)}</span></div>`;
    const btns = `<div class="flex gap-3 mt-7 flex-wrap"><a href="#${p}-${ctx.firstId}" class="inline-flex items-center gap-2 px-7 h-12 rounded-md bg-white text-gray-900 font-bold hover:bg-white/90" aria-label="播放"><svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>${esc(pick(['立即播放', '开始观看', '马上看', '立即观看'], ctx.r))}</a><a href="#${p}-rank" class="inline-flex items-center px-6 h-12 rounded-md bg-white/15 text-white hover:bg-white/25">${esc(pick(['＋ 加入片单', '看排行', '更多推荐', '收藏'], ctx.r))}</a></div>`;
    if (manga) return `<header id="${p}-top" class="relative pt-28 pb-16 overflow-hidden">
  <div class="absolute inset-0 opacity-40 ${p}-hgrad"></div>
  <div class="relative max-w-[1400px] mx-auto px-6 grid md:grid-cols-5 gap-10 items-center">
    <div class="md:col-span-3">
      <p class="text-xs tracking-[0.35em] text-accent mb-4">${esc(ctx.eyebrow)}</p>
      <h1 class="${R.L(ctx.title) > 16 ? 'text-3xl md:text-5xl' : 'text-4xl md:text-6xl'} font-black text-white leading-tight">${R.h1t(ctx)}</h1>
      ${meta}
      <p class="text-white/75 mt-4 max-w-xl leading-relaxed">${esc(ctx.heroSub)}</p>
      ${btns}
    </div>
    <div class="md:col-span-2 flex gap-4 justify-center">
      <div class="w-1/2 ${p}-rad overflow-hidden ${p}-shadow rotate-[-4deg]">${ogImg(c0.title + '封面', 'w-full aspect-[3/4] object-cover')}</div>
      <div class="w-1/2 ${p}-rad overflow-hidden ${p}-shadow mt-10 rotate-[3deg]">${imed(ctx, 'shelf', c1.title + '封面', 'w-full aspect-[3/4] object-cover')}</div>
    </div>
  </div>
</header>`;
    return `<header id="${p}-top" class="relative min-h-[86vh] flex items-end overflow-hidden">
  ${ogImg(ctx.keyword + '剧照', 'absolute inset-0 w-full h-full object-cover')}
  <div class="absolute inset-0 ${p}-cfade"></div>
  <div class="absolute inset-0 ${p}-cside"></div>
  <div class="relative max-w-[1400px] mx-auto px-6 pb-16 pt-32 w-full">
    <p class="text-xs tracking-[0.35em] text-accent mb-4">${esc(ctx.eyebrow)}</p>
    <h1 class="${R.L(ctx.title) > 16 ? 'text-3xl md:text-5xl' : 'text-4xl md:text-6xl'} font-black text-white max-w-3xl leading-tight">${R.h1t(ctx)}</h1>
    ${meta}
    <p class="text-white/75 mt-4 max-w-xl leading-relaxed">${esc(ctx.heroSub)}</p>
    ${btns}
  </div>
</header>`;
  }
  if (s === 'sidebar') {
    const row = ctx.cards.slice(1, manga ? 6 : 5).map(c => `<a href="#${p}-${ctx.firstId}" class="shrink-0 w-40 md:w-auto">${imed(ctx, manga ? 'shelf' : 'card', c.title + '配图', `w-full ${manga ? 'aspect-[3/4]' : 'aspect-video'} object-cover ${p}-rad`)}<span class="block mt-2 text-sm font-semibold text-gray-900 truncate">${esc(c.title)}</span><span class="block text-xs text-gray-500">${esc(c.status)}</span></a>`).join('\n      ');
    return `<header id="${p}-top" class="px-5 lg:px-10 pt-7 pb-8 border-b border-gray-100">
  <p class="text-xs text-gray-400 mb-3">${esc(ctx.keyword)} / ${esc(pick(['首页', '推荐', '今日'], ctx.r))}</p>
  <div class="grid lg:grid-cols-5 gap-6 items-start">
    <div class="lg:col-span-2">
      <h1 class="text-2xl md:text-3xl font-extrabold text-gray-900 leading-snug">${R.h1t(ctx)}</h1>
      <p class="text-gray-500 mt-3 leading-relaxed">${esc(ctx.heroSub)}</p>
      <div class="flex flex-wrap gap-2 mt-5">${chips(`${p}-tag px-3 py-1 rounded-full text-sm`)}</div>
      <a href="#${p}-${ctx.firstId}" class="inline-flex items-center gap-2 mt-6 px-6 h-11 rounded-lg ${p}-grad text-white font-semibold" aria-label="播放">${esc(ctx.btnPrimary)}</a>
    </div>
    <a href="#${p}-${ctx.firstId}" class="lg:col-span-3 relative block overflow-hidden ${p}-rad">${ogImg(c0.title + '推荐', `w-full ${manga ? 'aspect-[4/3]' : 'aspect-video'} object-cover`)}<span class="absolute left-4 bottom-4 px-3 py-1.5 rounded-lg bg-black/60 text-white text-sm">${esc(c0.title)} · ${esc(c0.status)}</span></a>
  </div>
  <p class="mt-8 mb-3 text-sm font-semibold text-gray-900">${esc(pick(['今日推荐', '刚刚更新', '编辑在看', '本周热门'], ctx.r))}</p>
  <div class="flex md:grid md:grid-cols-${manga ? 5 : 4} gap-4 overflow-x-auto pb-1">
      ${row}
  </div>
</header>`;
  }
  if (s === 'magazine') {
    const heads = ctx.cards.slice(1, 4).map((c, i) => `<li class="py-4 border-b border-gray-200"><a href="#${p}-${ctx.firstId}" class="block"><span class="${p}-mono text-xs text-gray-400">${String(i + 1).padStart(2, '0')} / ${esc(c.genre || c.status)}</span><span class="${p}-serif block text-lg text-gray-900 mt-1 leading-snug">${esc(c.title)}</span><span class="block text-sm text-gray-500 mt-1">${esc(c.blurb)}</span></a></li>`).join('\n        ');
    return `<section id="${p}-top" class="py-10">
  <div class="max-w-[1280px] mx-auto px-5">
    <h1 class="${p}-serif text-3xl md:text-5xl text-gray-900 leading-tight max-w-4xl">${R.h1t(ctx)}</h1>
    <p class="text-gray-600 mt-4 max-w-2xl leading-relaxed">${esc(ctx.heroSub)}</p>
    <div class="grid md:grid-cols-3 gap-10 mt-8">
      <a href="#${p}-${ctx.firstId}" class="md:col-span-2 block" aria-label="播放">${ogImg(ctx.keyword + '头条配图', `w-full ${manga ? 'aspect-[4/3]' : 'aspect-[16/9]'} object-cover`)}<span class="${p}-mono block text-xs text-gray-500 mt-3">${esc(ctx.eyebrow)} · ${esc(c0.title)} · ${c0.tag}</span></a>
      <div><p class="${p}-mono text-xs text-gray-500 border-b-2 border-gray-900 pb-2">${esc(pick(['今日要看', '编辑推荐', '本期头条'], ctx.r))}</p><ol>
        ${heads}
      </ol></div>
    </div>
  </div>
</section>`;
  }
  if (s === 'app') {
    const users = pick(['12万', '38万', '56万', '9.6万', '21万', '70万'], ctx.r);
    return `<section id="${p}-top" class="py-10 md:py-14">
  <div class="max-w-[1180px] mx-auto px-5 grid md:grid-cols-2 gap-10 items-center">
    <div>
      <div class="flex items-center gap-4">${logoImg(ctx, 'w-16 h-16 rounded-2xl shadow-md')}<div><p class="font-bold text-gray-900 text-lg">${esc(ctx.keyword)}</p><p class="text-sm text-gray-500">${esc(ctx.heroNote)}</p></div></div>
      <h1 class="text-3xl md:text-4xl font-extrabold text-gray-900 mt-6 leading-snug">${R.h1t(ctx)}</h1>
      <p class="text-gray-600 mt-4 leading-relaxed">${esc(ctx.heroSub)}</p>
      <div class="flex gap-3 mt-7 flex-wrap"><a href="#${p}-${ctx.firstId}" class="px-6 h-12 inline-flex items-center rounded-2xl ${p}-grad text-white font-semibold" aria-label="播放">${esc(pick(['立即体验', '马上开看', '打开看看'], ctx.r))}</a><a href="#${p}-faq" class="px-6 h-12 inline-flex items-center rounded-2xl bg-white text-gray-900 font-semibold border border-gray-200">${esc(pick(['使用说明', '常见问题', '怎么用'], ctx.r))}</a></div>
      <div class="flex gap-6 mt-8 text-sm text-gray-500">${ctx.statData.slice(0, 3).map(d => `<div><div class="text-xl font-bold text-gray-900">${d[0]}</div>${esc(d[1])}</div>`).join('')}</div>
    </div>
    <div class="flex justify-center"><div class="${p}-phone w-[250px] overflow-hidden bg-black">${ogImg(c0.title + '界面预览', 'w-full aspect-[9/16] object-cover')}</div></div>
  </div>
</section>`;
  }
  return '';
}

// ---------- 整页包裹:body 上的外壳类 + 侧边栏布局 ----------
const bodyClass = ctx => ({ portal: `${ctx.prefix}-pt`, cinema: `${ctx.prefix}-dk`, sidebar: `${ctx.prefix}-sb`, magazine: `${ctx.prefix}-mg`, app: `${ctx.prefix}-ap` }[ctx.shell] || '');
const mainOpen = ctx => ctx.shell === 'sidebar' ? `<div class="${ctx.prefix}-main">` : '';
const mainClose = ctx => ctx.shell === 'sidebar' ? '</div>' : '';

module.exports = { SHELLS, SKINS, skinsFor, css, nav, hero, bodyClass, mainOpen, mainClose };
