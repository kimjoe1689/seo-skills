// 「pro」整页排版(12-12 用户:美观度对齐参考站 example.cn —— 深色顶栏/深色首屏、英文小标题、白底圆角卡片、深浅版块交替、排行+口碑并排、渐变行动横幅、居中问答、深色页尾)
// 只学版式不抄内容;变体:首屏 4 种 × 配色 6 套 × 顶栏 2 种 × 卡片 2 种 × 版块顺序随机,样式账本保证同批不重样
'use strict';
const R = require('./render');
const S = require('./sections');
const CR = require('./content_rich');
const PX = require('./pro_extra'); // 12-12 加厚版块 + 每站样貌参数
const { pick, pickN } = require('./config');
const esc = R.esc, imed = R.imed;

// 配色:主色/辅色(渐变)/浅底色,用内联 style 写死颜色,不依赖 Tailwind 色板
const PALS = {
  rose: { a: '#e11d48', b: '#f97316', soft: '#fff1f2', ring: '#fecdd3' },
  blue: { a: '#2563eb', b: '#06b6d4', soft: '#eff6ff', ring: '#bfdbfe' },
  violet: { a: '#7c3aed', b: '#db2777', soft: '#f5f3ff', ring: '#ddd6fe' },
  emerald: { a: '#059669', b: '#0ea5e9', soft: '#ecfdf5', ring: '#a7f3d0' },
  amber: { a: '#d97706', b: '#dc2626', soft: '#fffbeb', ring: '#fde68a' },
  indigo: { a: '#4f46e5', b: '#0891b2', soft: '#eef2ff', ring: '#c7d2fe' },
};
const PAL_KEYS = Object.keys(PALS);
const EYE = {
  rows: ['TRENDING NOW', 'EDITOR’S PICKS', 'NEW RELEASES', 'HOT COLLECTION', 'MUST WATCH', 'FEATURED', 'JUST UPDATED', 'DAILY PICKS', 'TOP RATED', 'FRESH DROPS'],
  dark: ['ON-SITE VIDEO', 'NOW PLAYING', 'SPOTLIGHT', 'PREMIUM ZONE'],
  rank: ['HOT RANKING TOP 5', 'TOP CHARTS', 'MOST VIEWED'], rev: ['USER VOICE', 'REVIEWS', 'COMMUNITY'],
  about: ['ABOUT US', 'WHO WE ARE'], show: ['COLLECTIONS', 'WHAT’S INSIDE'], guide: ['HOW IT WORKS', 'QUICK START'], faq: ['FAQ'],
};

function css(ctx) {
  const p = ctx.prefix, c = PALS[ctx.pro.pal];
  return `
body.${p}-pro{background:#f6f7f9;color:#0f172a;}
.${p}-pro .${p}-acc{color:${c.a};}
.${p}-pro .${p}-accbg{background:${c.a};color:#fff;}
.${p}-pro .${p}-grad,.${p}-pro a.${p}-grad{background:linear-gradient(120deg,${c.a},${c.b});color:#fff;}
.${p}-pro .${p}-soft2{background:${c.soft};border-color:${c.ring};}
.${p}-pro .${p}-card{background:#fff;border:1px solid rgba(148,163,184,.25);border-radius:${ctx.pro.rad};box-shadow:0 1px 2px rgba(15,23,42,.04);transition:box-shadow .2s,transform .2s;}
.${p}-pro .${p}-card:hover{box-shadow:0 12px 28px -12px rgba(15,23,42,.25);transform:translateY(-2px);}
.${p}-pro .${p}-rad{border-radius:${ctx.pro.rad};}
.${p}-pro .${p}-eye{font-size:12px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:${c.a};}
.${p}-pro .${p}-dark .${p}-eye{color:${c.b};}
.${p}-pro .${p}-dark{background:#0f172a;color:#e2e8f0;}
.${p}-pro .${p}-dark .${p}-card{background:rgba(30,41,59,.7);border-color:rgba(51,65,85,.9);color:#e2e8f0;}
.${p}-pro details>summary{list-style:none;cursor:pointer;}
.${p}-pro details>summary::-webkit-details-marker{display:none;}
.${p}-pro details[open] .${p}-chev{transform:rotate(180deg);}
.${p}-pro .${p}-hdr{background:linear-gradient(180deg,#020617,#0f172a);}
.${p}-pro .${p}-nav.${p}-stuck{background:${ctx.pro.hdr === 'dark' ? 'rgba(2,6,23,.96)' : 'rgba(255,255,255,.97)'};}
.${p}-pro .${p}-nav.${p}-stuck .${p}-nl,.${p}-pro .${p}-nav.${p}-stuck .${p}-bt{color:inherit;}
.${p}-pro .${p}-ghost{border:2px solid currentColor;}
.${p}-pro .${p}-title,.${p}-pro h1,.${p}-pro h2,.${p}-pro h3{font-family:inherit;letter-spacing:-.01em;}`;
}

const head = (ctx, eye, title, sub, more, center) => {
  const p = ctx.prefix;
  return `<div class="flex flex-col ${center ? 'items-center text-center' : 'sm:flex-row sm:items-end justify-between'} gap-3 mb-7">
      <div><span class="${p}-eye">${esc(eye)}</span><h2 class="${p}-title text-2xl sm:text-3xl font-black mt-1">${esc(title)}</h2>${sub ? `<p class="text-sm opacity-70 mt-1.5 max-w-2xl">${esc(sub)}</p>` : ''}</div>
      ${more && !center ? `<a href="${more}" class="text-sm font-semibold ${p}-acc shrink-0">${esc(pick(['查看全部', '查看更多', '更多内容'], ctx.r))} →</a>` : ''}
    </div>`;
};
const wrapS = (ctx, id, inner, dark) => `<section id="${ctx.prefix}-${id}" class="${dark ? ctx.prefix + '-dark ' : ''}py-12 lg:py-14">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    ${inner}
  </div>
</section>`;
const tag = (ctx, t) => `<span class="absolute top-3 left-3 ${ctx.prefix}-accbg text-[11px] font-extrabold px-2.5 py-1 rounded">${esc(t)}</span>`;

// ---------- 顶栏 ----------
function nav(ctx) {
  const p = ctx.prefix, dark = ctx.pro.hdr === 'dark', sb = ctx.sb || ctx.keyword;
  const links = ctx.navSections.slice(0, 6).map(x => `<a href="#${p}-${x.id}" class="${p}-nl hover:opacity-100 opacity-80 transition">${esc(x.label)}</a>`).join('');
  const mlinks = ctx.navSections.map(x => `<a href="#${p}-${x.id}" class="py-1.5">${esc(x.label)}</a>`).join('');
  return `<header class="${p}-nav sticky top-0 z-50 ${dark ? 'bg-slate-950/95 text-white border-slate-800' : 'bg-white/95 text-slate-900 border-slate-200'} backdrop-blur border-b">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-6">
    <a href="#${p}-top" class="flex items-center gap-2.5 shrink-0"><span class="w-9 h-9 rounded-lg ${p}-grad flex items-center justify-center font-black text-sm shadow-lg">${esc(ctx.logoText)}</span><span class="flex flex-col"><span class="${p}-bt font-extrabold text-lg leading-none">${esc(sb)}</span><span class="text-[11px] opacity-60 mt-1">${esc(pick(['每日更新 · 精选推荐', '高清在线 · 持续上新', '热门内容 · 一站看全'], ctx.r))}</span></span></a>
    <nav class="hidden lg:flex items-center gap-6 text-sm font-medium">${links}</nav>
    <div class="flex items-center gap-3"><a href="#${p}-${ctx.firstId}" class="hidden sm:inline-flex ${p}-grad text-sm font-bold px-4 py-2 rounded-full">${esc(ctx.btnPrimary)}</a><button id="${p}-burger" class="lg:hidden p-1" aria-label="展开菜单"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 6h16M4 12h16M4 18h16"/></svg></button></div>
  </div>
  <div id="${p}-menu" class="hidden lg:hidden border-t ${dark ? 'border-slate-800' : 'border-slate-200'}"><div class="px-5 py-3 flex flex-col text-sm">${mlinks}</div></div>
</header>`;
}

// ---------- 首屏(4 种) ----------
function hero(ctx) {
  const p = ctx.prefix, v = ctx.pro.hero, c0 = ctx.cards[0], sb = ctx.sb || ctx.keyword, manga = ctx.img === 'manga';
  const og = (alt, cls) => `<img src="${ctx.ogImage}" width="${ctx.ogW}" height="${ctx.ogH}" fetchpriority="high" alt="${esc(alt)}" class="${cls}">`;
  const badge = `<div class="inline-flex items-center gap-2 ${p}-soft2 border text-xs font-semibold px-3 py-1 rounded-full" style="color:${PALS[ctx.pro.pal].a}"><span class="w-2 h-2 rounded-full ${p}-accbg"></span>${esc(ctx.eyebrow)}</div>`;
  const h1 = `<h1 class="text-3xl sm:text-4xl lg:text-5xl font-black tracking-tight leading-tight">${R.h1t(ctx)}</h1>`;
  const btns = `<div class="flex flex-wrap gap-3 pt-1"><a href="#${p}-${ctx.firstId}" class="${p}-grad font-bold px-6 py-3 rounded-xl text-sm" aria-label="播放">${esc(ctx.btnPrimary)}</a><a href="#${p}-rank" class="font-bold px-6 py-3 rounded-xl text-sm ${p}-ghost opacity-90">${esc(ctx.rankName)}</a></div>`;
  const stats = `<div class="flex gap-8 pt-3">${ctx.statData.slice(0, 3).map(d => `<div><div class="text-2xl font-black">${esc(d[0])}</div><div class="text-xs opacity-60 mt-0.5">${esc(d[1])}</div></div>`).join('')}</div>`;
  if (v === 0) // 参考站同款:深色渐变,左文右卡
    return `<section id="${p}-top" class="${p}-hdr text-white py-12 lg:py-16"><div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid lg:grid-cols-12 gap-8 items-center">
    <div class="lg:col-span-7 space-y-5">${badge}${h1}<p class="text-slate-300 leading-relaxed max-w-2xl">${esc(ctx.heroSub)}</p>${btns}${stats}</div>
    <a href="#${p}-${ctx.firstId}" class="lg:col-span-5 block ${p}-rad overflow-hidden bg-slate-800/60 border border-slate-700"><div class="relative">${og(c0.title + '推荐', `w-full ${manga ? 'aspect-[4/3]' : 'aspect-video'} object-cover`)}${tag(ctx, pick(['焦点', '本周主推', '编辑推荐'], ctx.r))}</div><div class="p-5"><p class="font-bold text-lg">${esc(c0.title)}</p><p class="text-sm text-slate-400 mt-1">${esc(c0.blurb)}</p><p class="text-xs text-slate-500 mt-2">${esc(c0.status)} · ${c0.tag}</p></div></a>
  </div></section>`;
  if (v === 1) // 通栏大图横幅 + 底部数据条
    return `<section id="${p}-top" class="relative text-white"><div class="relative h-[460px] lg:h-[520px] overflow-hidden">${og(sb + '横幅', 'absolute inset-0 w-full h-full object-cover')}<div class="absolute inset-0 bg-gradient-to-r from-slate-950/95 via-slate-950/70 to-slate-950/10"></div>
    <div class="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-full flex flex-col justify-center space-y-5 max-w-3xl">${badge}${h1}<p class="text-slate-200 leading-relaxed">${esc(ctx.heroSub)}</p>${btns}</div></div>
    <div class="bg-slate-950 border-t border-slate-800"><div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-5 grid grid-cols-2 md:grid-cols-4 gap-4">${ctx.statData.map(d => `<div><div class="text-xl font-black">${esc(d[0])}</div><div class="text-xs text-slate-400">${esc(d[1])}</div></div>`).join('')}</div></div></section>`;
  if (v === 2) // 浅色首屏:左文 + 右侧 2x2 图
    return `<section id="${p}-top" class="bg-white border-b border-slate-200 py-12 lg:py-16"><div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid lg:grid-cols-2 gap-10 items-center">
    <div class="space-y-5">${badge}${h1}<p class="text-slate-600 leading-relaxed">${esc(ctx.heroSub)}</p>${btns}${stats}</div>
    <div class="grid grid-cols-2 gap-3"><div class="col-span-2 ${p}-rad overflow-hidden">${og(c0.title + '推荐', `w-full ${manga ? 'aspect-[4/3]' : 'aspect-[2/1]'} object-cover`)}</div>${ctx.cards.slice(1, 3).map(x => `<div class="${p}-rad overflow-hidden">${imed(ctx, manga ? 'shelf' : 'card', x.title + '配图', `w-full ${manga ? 'aspect-[3/4]' : 'aspect-[16/10]'} object-cover`)}</div>`).join('')}</div>
  </div></section>`;
  // v === 3:深色首屏,左文 + 右侧今日 TOP5
  return `<section id="${p}-top" class="${p}-hdr text-white py-12 lg:py-16"><div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid lg:grid-cols-12 gap-8 items-center">
    <div class="lg:col-span-7 space-y-5">${badge}${h1}<p class="text-slate-300 leading-relaxed">${esc(ctx.heroSub)}</p>${btns}</div>
    <div class="lg:col-span-5 ${p}-rad bg-slate-800/60 border border-slate-700 p-5"><p class="${p}-eye mb-3">${esc(pick(EYE.rank, ctx.r))}</p><ol class="space-y-3">${ctx.cards.slice(1, 6).map((x, i) => `<li><a href="#${p}-${ctx.firstId}" class="flex gap-3 items-center"><span class="w-7 h-7 rounded-lg ${i < 3 ? p + '-accbg' : 'bg-slate-700'} text-xs font-black flex items-center justify-center shrink-0">${i + 1}</span>${imed(ctx, 'thumb', x.title + '配图', 'w-14 h-14 rounded-lg object-cover shrink-0')}<span class="min-w-0"><span class="block font-semibold truncate">${esc(x.title)}</span><span class="block text-xs text-slate-400">${esc(x.status)} · ${x.tag}</span></span></a></li>`).join('')}</ol></div>
  </div></section>`;
}

// ---------- 带图版块:白卡片网格 / 深色带 / 焦点三栏 ----------
function rowGrid(ctx, row, i) {
  const p = ctx.prefix, manga = ctx.img === 'manga', n = manga ? 5 : 4;
  const cards = row.cards.slice(0, n * (row.cards.length > n ? 2 : 1)).slice(0, row.cards.length >= n ? Math.floor(row.cards.length / n) * n : row.cards.length);
  return wrapS(ctx, row.id, `${head(ctx, ctx.pro.eyes[i % ctx.pro.eyes.length], row.name, row.lead, `#${p}-rank`)}
    <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-${n} gap-5">${cards.map(x => `<a href="#${p}-${ctx.firstId}" class="${p}-card overflow-hidden flex flex-col"><div class="relative">${imed(ctx, manga ? 'shelf' : 'card', x.title + '配图', `w-full ${manga ? 'aspect-[3/4]' : 'aspect-[16/10]'} object-cover`)}<span class="absolute bottom-2 right-2 bg-black/60 text-white text-[11px] px-2 py-0.5 rounded">${esc(x.status)}</span></div><div class="p-4 flex-1 flex flex-col"><span class="text-[11px] font-bold ${p}-acc">${esc(x.genre || '')}</span><span class="font-bold mt-1 leading-snug">${esc(x.title)}</span><span class="text-xs opacity-60 mt-1.5 line-clamp-2">${esc(x.blurb)}</span><span class="text-xs opacity-50 mt-auto pt-3">${x.tag} · ${esc(x.count || '')}</span></div></a>`).join('')}</div>`);
}
function rowDark(ctx, row) {
  const p = ctx.prefix, manga = ctx.img === 'manga';
  return wrapS(ctx, row.id, `${head(ctx, pick(EYE.dark, ctx.r), row.name, row.lead, `#${p}-rank`)}
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-5">${row.cards.slice(0, 4).map(x => `<a href="#${p}-${ctx.firstId}" class="${p}-card overflow-hidden block group" aria-label="播放"><div class="relative">${imed(ctx, manga ? 'shelf' : 'card', x.title + '配图', `w-full ${manga ? 'aspect-[3/4]' : 'aspect-video'} object-cover opacity-90 group-hover:opacity-100`)}<span class="absolute inset-0 flex items-center justify-center"><span class="w-12 h-12 rounded-full ${p}-grad flex items-center justify-center shadow-lg"><svg width="16" height="16" viewBox="0 0 24 24" fill="#fff"><path d="M8 5v14l11-7z"/></svg></span></span><span class="absolute bottom-2 right-2 bg-black/70 text-white text-[11px] px-2 py-0.5 rounded">${String(2 + (x.score * 7 | 0) % 9).padStart(2, '0')}:${String((x.score * 37 | 0) % 60).padStart(2, '0')}</span></div><div class="p-4"><p class="font-bold leading-snug">${esc(x.title)}</p><p class="text-xs text-slate-400 mt-1.5">${esc(x.blurb)}</p></div></a>`).join('')}</div>`, true);
}
function rowSpot(ctx, row) {
  const p = ctx.prefix, manga = ctx.img === 'manga';
  return wrapS(ctx, row.id, `${head(ctx, pick(['DEEP DIVE', 'IN FOCUS', 'SPECIAL'], ctx.r), row.name, row.lead, null)}
    <div class="grid grid-cols-2 md:grid-cols-3 gap-4 sm:gap-6">${row.cards.slice(0, 3).map(x => `<article class="${p}-card p-5 flex flex-col"><div class="relative ${p}-rad overflow-hidden mb-4">${imed(ctx, manga ? 'shelf' : 'card', x.title + '配图', `w-full ${manga ? 'aspect-[3/4]' : 'aspect-[3/2]'} object-cover`)}${tag(ctx, pick(['独家', '热门', '新上', '精选'], ctx.r))}</div><p class="text-xs opacity-60">${esc(x.genre || '')} · ${x.tag}</p><h3 class="font-bold text-lg mt-1.5 leading-snug">${esc(x.title)}</h3><p class="text-sm opacity-70 mt-2 leading-relaxed flex-1">${esc(x.blurb)}</p><div class="flex items-center justify-between text-xs mt-4 pt-3 border-t border-slate-200/70"><span class="opacity-60">${esc(x.status)}</span><a href="#${p}-${ctx.firstId}" class="font-semibold ${p}-acc">去看看 →</a></div></article>`).join('')}</div>`);
}

// ---------- 排行 + 口碑 并排 ----------
function rankRev(ctx) {
  const p = ctx.prefix, items = ctx.rankItems.slice(0, 5), rv = ctx.reviews.slice(0, 4);
  const rank = `<div class="lg:col-span-7 ${p}-card p-6 sm:p-8"><div class="flex items-center justify-between mb-6"><div><span class="${p}-eye">${esc(pick(EYE.rank, ctx.r))}</span><h2 class="${p}-title text-2xl font-black mt-0.5">${esc(ctx.secTitles.rank)}</h2></div><span class="text-xs opacity-50">${esc(pick(['每小时更新热度', '按近7天热度排', '实时更新'], ctx.r))}</span></div>
    <div class="space-y-3">${items.map((x, i) => `<div class="flex items-center gap-4 p-3.5 rounded-xl ${i === 0 ? p + '-soft2 border' : ''}"><span class="w-8 h-8 rounded-lg ${i < 3 ? p + '-accbg' : 'bg-slate-100 text-slate-500'} font-black flex items-center justify-center shrink-0">${i + 1}</span><div class="flex-1 min-w-0"><p class="font-bold truncate">${esc(x.title)}</p><p class="text-xs opacity-60 mt-0.5">${esc(x.status || '')}</p></div><span class="text-sm font-bold ${p}-acc shrink-0">${x.tag}</span></div>`).join('')}</div></div>`;
  const revs = `<div class="lg:col-span-5 ${p}-card p-6 sm:p-8 flex flex-col"><span class="${p}-eye">${esc(pick(EYE.rev, ctx.r))}</span><h2 class="${p}-title text-2xl font-black mt-0.5">${esc(ctx.secTitles.reviews)}</h2><p class="text-sm opacity-60 mt-1">${esc(ctx.revNote)}</p>
    <div class="space-y-3 mt-5 flex-1">${rv.map(x => `<div class="rounded-xl bg-slate-50 border border-slate-200/70 p-4"><div class="flex justify-between text-xs"><span class="font-bold">${esc(x.name)}</span><span class="opacity-50">${x.date}</span></div><p class="text-sm opacity-80 mt-1.5 leading-relaxed">${esc(x.body)}</p></div>`).join('')}</div></div>`;
  return `<section id="${p}-rank" class="py-12"><div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid lg:grid-cols-12 gap-8">${rank}${revs}</div></section><div id="${p}-reviews"></div>`;
}

// ---------- 渐变行动横幅 ----------
function cta(ctx) {
  const p = ctx.prefix, sb = ctx.sb || ctx.keyword;
  return `<section class="py-6"><div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8"><div class="${p}-grad rounded-3xl p-8 sm:p-10 shadow-xl flex flex-col lg:flex-row items-center justify-between gap-6">
    <div class="space-y-3 max-w-xl text-center lg:text-left"><span class="inline-block bg-white/20 text-xs font-bold px-3 py-1 rounded-full">${esc(pick(['收藏不迷路', '每日更新提醒', '新内容抢先看'], ctx.r))}</span><h2 class="text-2xl sm:text-3xl font-black">${esc(pick([`把${sb}加入书签，新内容第一时间看到`, `${sb}每天都有新内容，收藏起来随时回来`, `第一次来${sb}？从热门排行开始看`], ctx.r))}</h2><p class="text-sm opacity-90">${esc(ctx.heroSub)}</p></div>
    <div class="flex gap-3 shrink-0"><a href="#${p}-${ctx.firstId}" class="bg-slate-950 text-white text-sm font-bold px-6 py-3 rounded-xl">${esc(ctx.btnPrimary)}</a><a href="#${p}-guide" class="bg-white text-slate-900 text-sm font-bold px-6 py-3 rounded-xl">${esc(pick(['使用指南', '怎么用', '新手说明'], ctx.r))}</a></div>
  </div></div></section>`;
}

// ---------- 介绍长文 / 图文 / 指南(用 content_rich 的文字,换成 pro 样式) ----------
function about(ctx) {
  const p = ctx.prefix, sb = ctx.sb || ctx.keyword, paras = CR.aboutText(ctx);
  return wrapS(ctx, 'about', `<div class="${p}-card p-6 sm:p-10 grid lg:grid-cols-5 gap-10 items-center"><div class="lg:col-span-3"><span class="${p}-eye">${esc(pick(EYE.about, ctx.r))}</span><h2 class="${p}-title text-2xl sm:text-3xl font-black mt-1 mb-5">${esc(((ctx.kwFull && ctx.kwFull !== sb) ? `关于${ctx.kwFull}` : pick([`关于${sb}`, '关于本站', '我们是做什么的', '认识一下这里'], ctx.r)))}</h2><div class="space-y-4 text-[15px] leading-relaxed opacity-80">${paras.map(x => `<p>${esc(x)}</p>`).join('')}</div></div><div class="lg:col-span-2 ${p}-rad overflow-hidden">${imed(ctx, 'featured', sb + '介绍配图', `w-full ${ctx.img === 'manga' ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}</div></div>`);
}
function showcase(ctx) {
  const p = ctx.prefix, sb = ctx.sb || ctx.keyword, items = CR.showcaseItems(ctx), manga = ctx.img === 'manga';
  return wrapS(ctx, 'showcase', `${head(ctx, pick(EYE.show, ctx.r), pick(['内容一览', '这里都有些什么', '能看到什么', `${sb}内容一览`], ctx.r), null, null)}
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-5">${items.map((x, i) => `<div class="${p}-card overflow-hidden"><div class="relative">${imed(ctx, manga ? 'shelf' : 'card', x.title + '配图', `w-full ${manga ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}<span class="absolute top-3 left-3 bg-white/90 text-slate-900 text-xs font-black px-2 py-0.5 rounded">0${i + 1}</span></div><div class="p-5"><h3 class="font-bold text-lg">${esc(x.title)}</h3><p class="text-sm opacity-70 mt-2 leading-relaxed">${esc(x.txt)}</p></div></div>`).join('')}</div>`);
}
function guide(ctx) {
  const p = ctx.prefix, steps = CR.guideSteps(ctx), sb = ctx.sb || ctx.keyword;
  return wrapS(ctx, 'guide', `${head(ctx, pick(EYE.guide, ctx.r), pick(['使用指南', '第一次来？看这里', '怎么用最顺手', '新手指南'], ctx.r), null, null, true)}
    <ol class="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">${steps.map((s, i) => `<li class="${p}-card p-6"><span class="inline-flex w-10 h-10 items-center justify-center rounded-xl ${p}-grad font-black">${i + 1}</span><h3 class="font-bold text-lg mt-4">${esc(s[0])}</h3><p class="text-sm opacity-70 mt-2 leading-relaxed">${esc(s[1])}</p></li>`).join('')}</ol>`);
}
function faq(ctx) {
  const p = ctx.prefix, sb = ctx.sb || ctx.keyword;
  return `<section id="${p}-faq" class="py-12 lg:py-14"><div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">${head(ctx, 'FAQ', pick(['你可能想知道', '常见问题', '大家常问的'], ctx.r), null, null, true)}
    <div class="space-y-3">${ctx.faqs.map(([q, a], i) => `<details class="${p}-card overflow-hidden" ${i === 0 ? 'open' : ''}><summary class="px-5 py-4 font-bold flex items-center justify-between">${esc(q)}<span class="${p}-chev transition-transform opacity-50">▾</span></summary><div class="px-5 pb-4 pt-1 text-sm opacity-75 leading-relaxed border-t border-slate-100">${esc(a)}</div></details>`).join('')}</div></div></section>`;
}
function stats(ctx) {
  const p = ctx.prefix;
  return `<section class="py-4"><div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8"><div class="${p}-card grid grid-cols-2 md:grid-cols-4 divide-x divide-slate-200/70">${ctx.statData.map(d => `<div class="p-6 text-center"><div class="text-2xl sm:text-3xl font-black ${p}-acc">${esc(d[0])}</div><div class="text-xs opacity-60 mt-1">${esc(d[1])}</div></div>`).join('')}</div></div></section>`;
}

// ---------- 深色页尾(沿用新版页尾的内容) ----------
function footer(ctx) {
  const p = ctx.prefix, sb = ctx.sb || ctx.keyword, r = ctx.r;
  const col = (t, items) => `<div><h4 class="text-white font-bold text-sm mb-3">${esc(t)}</h4><ul class="space-y-2 text-xs">${items.map(([h, x]) => `<li><a href="${h}" class="hover:text-white transition">${esc(x)}</a></li>`).join('')}</ul></div>`;
  const tags = pickN(ctx.tags.filter(t => t !== ctx.keyword && t !== sb), 7, r);
  const copy = `© ${new Date().getFullYear()} ${esc(/网站?$/.test(ctx.kwFull || sb) ? (ctx.kwFull || sb) : (ctx.kwFull || sb) + '网')} 版权所有`;
  return `<footer class="bg-slate-950 text-slate-400 border-t border-slate-800 pt-12 pb-8">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    <div class="grid md:grid-cols-5 gap-8 pb-8 border-b border-slate-800">
      <div class="md:col-span-2 space-y-3"><div class="flex items-center gap-2 text-white"><span class="w-8 h-8 rounded-lg ${p}-grad flex items-center justify-center font-black text-xs">${esc(ctx.logoText)}</span><span class="font-extrabold text-lg">${esc(sb)}</span></div><p class="text-xs leading-relaxed max-w-md">${esc(CR.aboutText(ctx)[0])}</p><p class="text-xs">${pick(['合作联系', '意见反馈', '商务合作'], r)}：hello@${ctx.domain}</p></div>
      ${col(pick(['频道导航', '内容分类'], r), ctx.dimRows.slice(0, 5).map(d => [`#${p}-${d.id}`, d.name]))}
      ${col(pick(['热门推荐', '本周热门'], r), ctx.rankItems.slice(0, 4).map(x => [`#${p}-rank`, x.title]))}
      ${col(pick(['服务与支持', '帮助中心'], r), [[`#${p}-faq`, '常见问题'], [`#${p}-guide`, '使用指南'], [`#${p}-reviews`, '编辑点评'], [`#${p}-top`, '回到顶部']])}
    </div>
    <div class="flex flex-wrap items-center gap-2 text-xs py-6"><span class="text-white font-semibold mr-1">${pick(['热门标签', '大家在搜'], r)}：</span>${tags.map((t, i) => `<a href="#${p}-${ctx.dimRows[i % ctx.dimRows.length].id}" class="px-2.5 py-1 rounded-full border border-slate-700 hover:text-white">${esc(t)}</a>`).join('')}</div>
    <div class="flex flex-col sm:flex-row justify-between gap-2 text-xs text-slate-500"><span>${copy}</span><span>${esc(ctx.footNote)}</span></div>
  </div>
</footer>`;
}

// ---------- 整页 ----------
function render(ctx) {
  const p = ctx.prefix, rows = ctx.dimRows, r = ctx.r;
  const isVideo = ['视频', '短剧', '动漫', 'vlog', '博主'].includes(ctx.type);
  // 版块:第一排白卡网格,深色带放第 2 或第 3 个(视频类深色带=播放器风格,同时满足「视频站要有播放器」)
  const darkAt = 1 + Math.floor(r() * 2), spotAt = darkAt === 1 ? 2 + Math.floor(r() * 2) : 1;
  // 12-12 每站 1~2 个带图版块换成图文列表;另插 更新/特色/频道/题材 四块加厚,中段顺序再打散
  const rowHtml = PX.mixRows(ctx, rows, (row, i) => i === darkAt ? rowDark(ctx, row) : i === spotAt ? rowSpot(ctx, row) : rowGrid(ctx, row, i), false);
  let body = [];
  rowHtml.forEach((h, i) => {
    body.push(h);
    if (i === 0) body.push(about(ctx));
    if (i === 1) body.push(stats(ctx));
    if (i === 2) body.push(rankRev(ctx));
    if (i === 3) body.push(showcase(ctx));
  });
  if (rows.length < 4) { body.push(rankRev(ctx)); body.push(showcase(ctx)); }
  body = PX.shuffleMid(ctx, PX.weave(ctx, body, false), 1, 0);
  // 首屏按钮已带 aria-label="播放"(视频站播放器要求),不再插老样式的播放器带
  body.push(cta(ctx), guide(ctx), faq(ctx));
  return `${R.head(ctx).replace('</style>', css(ctx) + PX.lookCss(ctx, PALS[ctx.pro.pal].a, false) + '\n</style>')}
<body class="antialiased ${p}-pro ${p}-x">
${nav(ctx)}
<main>
${hero(ctx)}
${body.join('\n')}
</main>
${footer(ctx)}
${S.menuScript(ctx)}
${S.jsonld(ctx)}
</body>
</html>`;
}

module.exports = { render, PAL_KEYS };
