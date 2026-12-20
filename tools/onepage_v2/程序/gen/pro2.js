// 12-12 用户:「颜色变了但一眼看上去还是同一个手法做出来的站」→ 在 pro(卡片风)之外再做 4 套整页手法完全不同的家族
//   stream   影视App风:整页纯黑、通栏大图首屏、海报横向滑动排、TOP10 大号描边数字
//   editorial 杂志报刊风:报头式顶栏、无卡片无阴影、细分隔线、头条+编号列表、首字下沉
//   sidebar  侧边栏门户风:左侧固定分类栏 + 顶部搜索条 + 紧凑网格,手机上分类变横滑标签
//   bento    便当格风:悬浮胶囊导航、首屏大小格拼图、每个版块一块浅色圆角底板
// 每家族 2 种首屏;@/www 必是不同家族(assemble.pickPro 控制)
'use strict';
const R = require('./render');
const S = require('./sections');
const CR = require('./content_rich');
const PX = require('./pro_extra'); // 12-12 加厚版块 + 每站样貌参数
const { pick, pickN } = require('./config');
const esc = R.esc, imed = R.imed;

const PALS = {
  rose: { a: '#e11d48', b: '#f97316', soft: '#fff1f2', tint: '#ffe4e6' },
  blue: { a: '#2563eb', b: '#06b6d4', soft: '#eff6ff', tint: '#dbeafe' },
  violet: { a: '#7c3aed', b: '#db2777', soft: '#f5f3ff', tint: '#ede9fe' },
  emerald: { a: '#059669', b: '#0ea5e9', soft: '#ecfdf5', tint: '#d1fae5' },
  amber: { a: '#d97706', b: '#dc2626', soft: '#fffbeb', tint: '#fef3c7' },
  indigo: { a: '#4f46e5', b: '#0891b2', soft: '#eef2ff', tint: '#e0e7ff' },
};
const sbOf = ctx => ctx.sb || ctx.keyword;
const isManga = ctx => ctx.img === 'manga';
const poster = (ctx, x, cls) => imed(ctx, 'shelf', x.title + '配图', cls || 'w-full aspect-[3/4] object-cover');
const wide = (ctx, x, cls) => imed(ctx, isManga(ctx) ? 'shelf' : 'card', x.title + '配图', cls || `w-full ${isManga(ctx) ? 'aspect-[3/4]' : 'aspect-[16/10]'} object-cover`);
const go = ctx => `#${ctx.prefix}-${ctx.firstId}`;
const more = ctx => pick(['查看全部', '查看更多', '更多'], ctx.r);
const sbWeb = sb => /网站?$/.test(sb) ? sb : sb + '网';

function baseCss(ctx, extra) {
  const p = ctx.prefix, c = PALS[ctx.pro.pal];
  return `
.${p}-x .${p}-acc{color:${c.a};}
.${p}-x .${p}-accbg{background:${c.a};color:#fff;}
.${p}-x .${p}-grad{background:linear-gradient(120deg,${c.a},${c.b});color:#fff;}
.${p}-x .${p}-tint{background:${c.tint};}
.${p}-x .${p}-soft3{background:${c.soft};}
.${p}-x .${p}-bdA{border-color:${c.a};}
.${p}-x .${p}-title,.${p}-x h1,.${p}-x h2,.${p}-x h3{font-family:inherit;}
.${p}-x details>summary{list-style:none;cursor:pointer;}
.${p}-x details>summary::-webkit-details-marker{display:none;}
.${p}-x .${p}-hs{scrollbar-width:thin;scroll-snap-type:x mandatory;}
.${p}-x .${p}-hs>*{scroll-snap-align:start;}
.${p}-x .${p}-nav.${p}-stuck{background:inherit;box-shadow:none;}
.${p}-x .${p}-nav.${p}-stuck .${p}-nl,.${p}-x .${p}-nav.${p}-stuck .${p}-bt{color:inherit;}
${extra}`;
}
function page(ctx, cls, css, inner) {
  return `${R.head(ctx).replace('</style>', baseCss(ctx, css) + PX.lookCss(ctx, PALS[ctx.pro.pal].a, cls.endsWith('-st')) + '\n</style>')}
<body class="antialiased ${ctx.prefix}-x ${cls}">
${inner}
${S.menuScript(ctx)}
${S.jsonld(ctx)}
</body>
</html>`;
}
const burger = (ctx, cls) => `<button id="${ctx.prefix}-burger" class="${cls || ''} p-1" aria-label="展开菜单"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 6h16M4 12h16M4 18h16"/></svg></button>`;
const mmenu = (ctx, cls) => `<div id="${ctx.prefix}-menu" class="hidden ${cls}"><div class="px-5 py-3 flex flex-col text-sm">${ctx.navSections.map(x => `<a href="#${ctx.prefix}-${x.id}" class="py-1.5">${esc(x.label)}</a>`).join('')}</div></div>`;
const playSvg = s => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>`;

// ====================================================================================
// 1) STREAM 影视App风(整页纯黑)
// ====================================================================================
function stream(ctx) {
  const p = ctx.prefix, r = ctx.r, sb = sbOf(ctx), m = isManga(ctx), c0 = ctx.cards[0], v = ctx.pro.hero;
  const css = `body.${p}-st{background:#09090b;color:#e4e4e7;}
.${p}-st .${p}-pc{transition:transform .25s;}
.${p}-st .${p}-pc:hover{transform:scale(1.04);}
.${p}-st .${p}-big{font-size:96px;line-height:1;font-weight:900;color:transparent;-webkit-text-stroke:2px #52525b;}
@media(max-width:640px){.${p}-st .${p}-big{font-size:64px;}}`;
  const nav = `<header class="${p}-nav sticky top-0 z-50 bg-gradient-to-b from-black to-black/80 backdrop-blur">
  <div class="max-w-[1400px] mx-auto px-4 sm:px-8 h-16 flex items-center gap-8">
    <a href="#${p}-top" class="${p}-bt text-2xl font-black tracking-tight ${p}-acc shrink-0">${esc(sb)}</a>
    <nav class="hidden lg:flex gap-6 text-sm text-zinc-300">${ctx.navSections.slice(0, 6).map(x => `<a href="#${p}-${x.id}" class="${p}-nl hover:text-white">${esc(x.label)}</a>`).join('')}</nav>
    <div class="ml-auto flex items-center gap-4"><span class="hidden sm:inline text-xs text-zinc-400 border border-zinc-700 rounded px-2 py-1">${esc(pick(['今日已更新', '每日上新', '高清'], r))}</span>${burger(ctx, 'lg:hidden text-white')}</div>
  </div>${mmenu(ctx, 'lg:hidden bg-black border-t border-zinc-800')}
</header>`;
  const meta = `<p class="text-sm text-zinc-300 flex flex-wrap gap-x-3 gap-y-1"><span class="${p}-acc font-bold">${c0.tag}</span><span>${esc(c0.genre || '')}</span><span>${esc(c0.status)}</span><span class="border border-zinc-500 px-1.5 rounded text-xs">${esc(pick(['HD', '1080P', '高清'], r))}</span></p>`;
  const btns = `<div class="flex flex-wrap gap-3"><a href="${go(ctx)}" class="inline-flex items-center gap-2 bg-white text-black font-bold px-6 py-3 rounded-md text-sm" aria-label="播放">${playSvg(18)}${esc(ctx.btnPrimary)}</a><a href="#${p}-rank" class="inline-flex items-center gap-2 bg-zinc-700/80 text-white font-bold px-6 py-3 rounded-md text-sm">${esc(ctx.rankName)}</a></div>`;
  const h1 = `<h1 class="text-3xl sm:text-5xl font-black leading-tight text-white">${R.h1t(ctx)}</h1>`;
  const og = cls => `<img src="${ctx.ogImage}" width="${ctx.ogW}" height="${ctx.ogH}" fetchpriority="high" alt="首屏配图" class="${cls}">`;
  const hero = (!m && v === 0)
    ? `<section id="${p}-top" class="relative h-[78vh] min-h-[520px] max-h-[760px] overflow-hidden">${og('absolute inset-0 w-full h-full object-cover')}
  <div class="absolute inset-0 bg-gradient-to-r from-black via-black/70 to-transparent"></div><div class="absolute inset-x-0 bottom-0 h-40 bg-gradient-to-t from-[#09090b] to-transparent"></div>
  <div class="relative max-w-[1400px] mx-auto px-4 sm:px-8 h-full flex flex-col justify-end pb-20 space-y-5 max-w-3xl"><p class="text-xs tracking-[.3em] text-zinc-400">${esc(pick(['本周主推', '编辑精选', '正在热播'], r))}</p>${h1}${meta}<p class="text-zinc-300 leading-relaxed">${esc(ctx.heroSub)}</p>${btns}</div></section>`
    : `<section id="${p}-top" class="relative overflow-hidden"><div class="absolute inset-0 opacity-30 blur-2xl scale-110">${og('w-full h-full object-cover')}</div><div class="absolute inset-0 bg-black/60"></div>
  <div class="relative max-w-[1400px] mx-auto px-4 sm:px-8 py-14 lg:py-20 grid md:grid-cols-[1fr_auto] gap-10 items-center"><div class="space-y-5 max-w-2xl">${h1}${meta}<p class="text-zinc-300 leading-relaxed">${esc(ctx.heroSub)}</p>${btns}</div>
  <a href="${go(ctx)}" class="block w-56 lg:w-72 mx-auto rounded-lg overflow-hidden shadow-2xl shadow-black ring-1 ring-white/10">${imed(ctx, 'featured', c0.title + '封面', 'w-full aspect-[3/4] object-cover')}</a></div></section>`;
  const strip = (row, i) => {
    const wideRow = !m && i % 2 === 1;
    return `<section id="${p}-${row.id}" class="py-6"><div class="max-w-[1400px] mx-auto px-4 sm:px-8">
    <div class="flex items-end justify-between mb-3"><div><h2 class="${p}-title text-xl sm:text-2xl font-bold text-white">${esc(row.name)}</h2><p class="text-xs text-zinc-500 mt-1 max-w-3xl">${esc(row.lead)}</p></div><a href="#${p}-rank" class="text-xs text-zinc-400 shrink-0">${more(ctx)} ›</a></div>
    <div class="${p}-hs flex gap-3 overflow-x-auto pb-3">${row.cards.slice(0, 8).map(x => `<a href="${go(ctx)}" class="${p}-pc shrink-0 ${wideRow ? 'w-64 sm:w-72' : 'w-36 sm:w-44'} block"><div class="relative rounded-md overflow-hidden">${wideRow ? imed(ctx, 'card', x.title + '配图', 'w-full aspect-video object-cover') : poster(ctx, x)}<span class="absolute top-1.5 left-1.5 bg-black/70 text-[10px] px-1.5 py-0.5 rounded">${esc(x.status)}</span></div><p class="text-sm text-zinc-200 mt-2 truncate">${esc(x.title)}</p><p class="text-xs text-zinc-500">${x.tag} · ${esc(x.genre || '')}</p></a>`).join('')}</div>
  </div></section>`;
  };
  const top10 = `<section id="${p}-rank" class="py-8"><div class="max-w-[1400px] mx-auto px-4 sm:px-8"><h2 class="${p}-title text-xl sm:text-2xl font-bold text-white mb-4">${esc(ctx.secTitles.rank)} · TOP ${Math.min(8, ctx.rankItems.length)}</h2>
    <div class="${p}-hs flex gap-2 overflow-x-auto pb-3">${ctx.rankItems.slice(0, 8).map((x, i) => `<a href="${go(ctx)}" class="shrink-0 flex items-end"><span class="${p}-big -mr-4 relative z-0">${i + 1}</span><span class="relative z-10 w-28 sm:w-32 block rounded-md overflow-hidden">${imed(ctx, 'shelf', x.title + '配图', 'w-full aspect-[3/4] object-cover')}</span></a>`).join('')}</div>
    <div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-x-6 gap-y-2 mt-4 text-sm">${ctx.rankItems.slice(0, 8).map((x, i) => `<p class="truncate text-zinc-400"><span class="${p}-acc font-bold mr-2">${i + 1}</span>${esc(x.title)} <span class="text-zinc-600">${x.tag}</span></p>`).join('')}</div></div></section>`;
  const about = `<section id="${p}-about" class="py-12"><div class="max-w-[1400px] mx-auto px-4 sm:px-8 grid lg:grid-cols-2 gap-10 items-center">
    <div><p class="text-xs tracking-[.3em] text-zinc-500 mb-2">ABOUT</p><h2 class="${p}-title text-2xl sm:text-3xl font-black text-white mb-5">${esc(((ctx.kwFull && ctx.kwFull !== sb) ? `关于${ctx.kwFull}` : pick([`关于${sb}`, '关于本站', '我们是做什么的', '认识一下这里'], r)))}</h2><div class="space-y-4 text-zinc-400 leading-relaxed">${CR.aboutText(ctx).map(x => `<p>${esc(x)}</p>`).join('')}</div></div>
    <div class="grid grid-cols-2 gap-3">${ctx.cards.slice(3, 7).map((x, i) => `<div class="rounded-lg overflow-hidden ${i % 2 ? 'translate-y-6' : ''}">${wide(ctx, x)}</div>`).join('')}</div></div></section>`;
  const show = `<section id="${p}-showcase" class="py-12"><div class="max-w-[1400px] mx-auto px-4 sm:px-8"><h2 class="${p}-title text-xl sm:text-2xl font-bold text-white mb-5">${esc(pick(['内容一览', '这里都有些什么', '能看到什么', `${sb}内容一览`], r))}</h2>
    <div class="grid sm:grid-cols-2 gap-4">${CR.showcaseItems(ctx).map(x => `<div class="relative rounded-lg overflow-hidden min-h-[220px]">${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', 'absolute inset-0 w-full h-full object-cover')}<div class="absolute inset-0 bg-gradient-to-t from-black via-black/70 to-black/10"></div><div class="relative p-6 flex flex-col justify-end h-full min-h-[220px]"><h3 class="text-xl font-bold text-white">${esc(x.title)}</h3><p class="text-sm text-zinc-300 mt-2 leading-relaxed">${esc(x.txt)}</p></div></div>`).join('')}</div></div></section>`;
  const reviews = `<section id="${p}-reviews" class="py-10"><div class="max-w-[1400px] mx-auto px-4 sm:px-8"><h2 class="${p}-title text-xl sm:text-2xl font-bold text-white">${esc(ctx.secTitles.reviews)}</h2><p class="text-xs text-zinc-500 mt-1 mb-4">${esc(ctx.revNote)}</p>
    <div class="${p}-hs flex gap-4 overflow-x-auto pb-3">${ctx.reviews.slice(0, 6).map(x => `<div class="shrink-0 w-72 bg-zinc-900 border border-zinc-800 rounded-lg p-5"><p class="text-sm text-zinc-300 leading-relaxed">“${esc(x.body)}”</p><p class="text-xs text-zinc-500 mt-3">${esc(x.name)} · ${x.date}</p></div>`).join('')}</div></div></section>`;
  const guide = `<section id="${p}-guide" class="py-12 border-t border-zinc-800"><div class="max-w-[1400px] mx-auto px-4 sm:px-8"><h2 class="${p}-title text-xl sm:text-2xl font-bold text-white mb-6">${esc(pick(['使用指南', '第一次来？看这里', '怎么用最顺手', '新手指南'], r))}</h2>
    <ol class="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">${CR.guideSteps(ctx).map((s, i) => `<li class="border-l-2 ${p}-bdA pl-4"><p class="text-3xl font-black text-zinc-700">0${i + 1}</p><h3 class="font-bold text-white mt-1">${esc(s[0])}</h3><p class="text-sm text-zinc-400 mt-2 leading-relaxed">${esc(s[1])}</p></li>`).join('')}</ol></div></section>`;
  const faq = `<section id="${p}-faq" class="py-12"><div class="max-w-4xl mx-auto px-4 sm:px-8"><h2 class="${p}-title text-xl sm:text-2xl font-bold text-white mb-5">${esc(pick(['常见问题', '大家常问的', '问与答'], r))}</h2>
    <div class="divide-y divide-zinc-800 border-y border-zinc-800">${ctx.faqs.map(([q, a], i) => `<details class="group py-4" ${i === 0 ? 'open' : ''}><summary class="flex justify-between font-semibold text-zinc-100">${esc(q)}<span class="text-zinc-500 group-open:rotate-45 transition-transform text-xl leading-none">+</span></summary><p class="text-sm text-zinc-400 mt-3 leading-relaxed">${esc(a)}</p></details>`).join('')}</div></div></section>`;
  const foot = `<footer class="border-t border-zinc-800 py-12 text-zinc-500 text-sm"><div class="max-w-[1400px] mx-auto px-4 sm:px-8"><div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-8">
    <div><p class="text-xl font-black ${p}-acc">${esc(sb)}</p><p class="text-xs mt-3 leading-relaxed">${esc(ctx.footDesc)}</p></div>
    <div><p class="text-zinc-300 font-semibold mb-3">${pick(['分类', '频道'], r)}</p>${ctx.dimRows.slice(0, 5).map(d => `<a href="#${p}-${d.id}" class="block py-1 hover:text-white">${esc(d.name)}</a>`).join('')}</div>
    <div><p class="text-zinc-300 font-semibold mb-3">${pick(['热门', '在看'], r)}</p>${ctx.rankItems.slice(0, 5).map(x => `<a href="#${p}-rank" class="block py-1 hover:text-white truncate">${esc(x.title)}</a>`).join('')}</div>
    <div><p class="text-zinc-300 font-semibold mb-3">${pick(['帮助', '服务'], r)}</p><a href="#${p}-faq" class="block py-1">常见问题</a><a href="#${p}-guide" class="block py-1">使用指南</a><a href="#${p}-reviews" class="block py-1">用户评价</a></div>
  </div><div class="flex flex-wrap gap-2 mt-8">${pickN(ctx.tags.filter(t => t !== sb), 6, r).map(t => `<span class="text-xs border border-zinc-800 rounded px-2 py-1">${esc(t)}</span>`).join('')}</div>
  <p class="text-xs mt-6">© ${new Date().getFullYear()} ${esc(sbWeb(ctx.kwFull || sb))} · ${esc(ctx.footNote)}</p></div></footer>`;
  const rows = PX.mixRows(ctx, ctx.dimRows, strip, true);
  const body = PX.shuffleMid(ctx, PX.weave(ctx, [hero, rows[0], rows[1], top10, ...rows.slice(2, 4), about, ...rows.slice(4), show, reviews].filter(Boolean), true), 1, 0).concat([guide, faq]);
  return page(ctx, `${p}-st`, css, `${nav}\n<main>${body.join('\n')}</main>\n${foot}`);
}

// ====================================================================================
// 2) EDITORIAL 杂志报刊风(浅底,无卡片无阴影,细线分隔)
// ====================================================================================
function editorial(ctx) {
  const p = ctx.prefix, r = ctx.r, sb = sbOf(ctx), m = isManga(ctx), c0 = ctx.cards[0], v = ctx.pro.hero;
  const css = `body.${p}-ed{background:#fbfaf7;color:#18181b;}
.${p}-ed .${p}-rule{border-top:4px solid #18181b;}
.${p}-ed .${p}-kick{font-size:11px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;}
.${p}-ed .${p}-drop::first-letter{float:left;font-size:3.4em;line-height:.9;font-weight:900;margin:.05em .1em 0 0;}
.${p}-ed a.${p}-u:hover h3{text-decoration:underline;text-underline-offset:3px;}`;
  const today = '2026年12月12日';
  const nav = `<header class="${p}-nav bg-[#fbfaf7] sticky top-0 z-50">
  <div class="max-w-6xl mx-auto px-4 sm:px-6"><div class="hidden md:flex justify-between text-xs text-zinc-500 py-2 border-b border-zinc-200"><span>${today} · ${esc(pick(['今日已更新', '每日更新', '持续更新'], r))}</span><span>${esc(pick(['精选 · 深度 · 好内容', '每天都有新东西', '值得收藏的内容'], r))}</span></div>
  <div class="flex items-center justify-between md:justify-center py-4 md:py-6"><a href="#${p}-top" class="${p}-bt text-2xl md:text-4xl font-black tracking-tight">${esc(sb)}</a>${burger(ctx, 'md:hidden')}</div>
  <nav class="hidden md:flex justify-center gap-8 text-sm font-semibold py-3 border-y-2 border-zinc-900">${ctx.navSections.map(x => `<a href="#${p}-${x.id}" class="${p}-nl hover:${p}-acc">${esc(x.label)}</a>`).join('')}</nav></div>
  ${mmenu(ctx, 'md:hidden border-t border-zinc-300 bg-[#fbfaf7]')}
</header>`;
  const h1 = `<h1 class="text-3xl sm:text-4xl lg:text-5xl font-black leading-[1.15] tracking-tight">${R.h1t(ctx)}</h1>`;
  const og = cls => `<img src="${ctx.ogImage}" width="${ctx.ogW}" height="${ctx.ogH}" fetchpriority="high" alt="${esc(sb)}头条配图" class="${cls}">`;
  const latest = `<div><p class="${p}-kick ${p}-acc mb-3">${esc(pick(['最新', '刚刚更新', '今日要看'], r))}</p><ol class="divide-y divide-zinc-200">${ctx.cards.slice(1, 6).map((x, i) => `<li class="py-3 flex gap-3"><span class="text-2xl font-black text-zinc-300 w-6 shrink-0">${i + 1}</span><a href="${go(ctx)}" class="${p}-u"><h3 class="font-bold leading-snug">${esc(x.title)}</h3><p class="text-xs text-zinc-500 mt-1">${esc(x.genre || '')} · ${esc(x.status)}</p></a></li>`).join('')}</ol></div>`;
  const btn = `<a href="${go(ctx)}" class="inline-flex items-center gap-2 font-bold text-sm border-b-2 border-current pb-0.5 ${p}-acc" aria-label="播放">${playSvg(14)}${esc(ctx.btnPrimary)}</a>`;
  const hero = v === 0
    ? `<section id="${p}-top" class="max-w-6xl mx-auto px-4 sm:px-6 py-8 grid lg:grid-cols-12 gap-8">
  <div class="lg:col-span-8"><a href="${go(ctx)}" class="block overflow-hidden">${og(`w-full ${m ? 'aspect-[4/3] object-top' : 'aspect-[16/9]'} object-cover`)}</a><p class="${p}-kick ${p}-acc mt-5">${esc(ctx.eyebrow)}</p><div class="mt-2">${h1}</div><p class="text-zinc-600 mt-4 text-lg leading-relaxed">${esc(ctx.heroSub)}</p><div class="mt-4">${btn}</div></div>
  <aside class="lg:col-span-4 lg:border-l lg:border-zinc-200 lg:pl-8">${latest}</aside></section>`
    : `<section id="${p}-top" class="max-w-6xl mx-auto px-4 sm:px-6 py-10"><div class="text-center max-w-4xl mx-auto"><p class="${p}-kick ${p}-acc">${esc(ctx.eyebrow)}</p><div class="mt-3">${h1}</div><p class="text-zinc-600 mt-4 text-lg leading-relaxed">${esc(ctx.heroSub)}</p><div class="mt-4">${btn}</div></div>
  <div class="grid md:grid-cols-3 gap-6 mt-8 pt-6 border-t border-zinc-200"><a href="${go(ctx)}" class="md:col-span-2 block overflow-hidden">${og(`w-full ${m ? 'aspect-[4/3] object-top' : 'aspect-[16/9]'} object-cover`)}</a>${latest}</div></section>`;
  const head = (kick, title, lead, id) => `<div class="${p}-rule pt-3 mb-6 flex flex-col sm:flex-row sm:items-end justify-between gap-2"><div><p class="${p}-kick ${p}-acc">${esc(kick)}</p><h2 class="${p}-title text-2xl sm:text-3xl font-black mt-1">${esc(title)}</h2>${lead ? `<p class="text-sm text-zinc-500 mt-1.5 max-w-3xl">${esc(lead)}</p>` : ''}</div>${id ? `<a href="#${p}-rank" class="text-sm font-semibold shrink-0">${more(ctx)} →</a>` : ''}</div>`;
  const sec = (id, inner) => `<section id="${p}-${id}" class="max-w-6xl mx-auto px-4 sm:px-6 py-10">${inner}</section>`;
  const rowA = row => sec(row.id, `${head(pick(['专题', '精选', '推荐'], r), row.name, row.lead, 1)}<div class="grid md:grid-cols-2 gap-8"><a href="${go(ctx)}" class="${p}-u block">${wide(ctx, row.cards[0], `w-full ${m ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}<h3 class="text-xl font-black mt-4">${esc(row.cards[0].title)}</h3><p class="text-zinc-600 mt-2 leading-relaxed">${esc(row.cards[0].blurb)}</p></a>
    <div class="divide-y divide-zinc-200">${row.cards.slice(1, 5).map(x => `<a href="${go(ctx)}" class="${p}-u flex gap-4 py-4 first:pt-0">${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', `w-28 sm:w-36 shrink-0 ${m ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}<div><p class="${p}-kick text-zinc-400">${esc(x.genre || '')}</p><h3 class="font-bold mt-1 leading-snug">${esc(x.title)}</h3><p class="text-sm text-zinc-500 mt-1 line-clamp-2">${esc(x.blurb)}</p></div></a>`).join('')}</div></div>`);
  const rowB = row => sec(row.id, `${head(pick(['栏目', '合集', '本期'], r), row.name, row.lead, 1)}<div class="grid grid-cols-2 lg:grid-cols-4 gap-x-6 gap-y-8">${row.cards.slice(0, 4).map(x => `<a href="${go(ctx)}" class="${p}-u block">${wide(ctx, x)}<p class="${p}-kick ${p}-acc mt-3">${esc(x.genre || x.status)}</p><h3 class="font-bold mt-1 leading-snug">${esc(x.title)}</h3><p class="text-sm text-zinc-500 mt-1 line-clamp-2">${esc(x.blurb)}</p></a>`).join('')}</div>`);
  const about = sec('about', `${head('ABOUT', ((ctx.kwFull && ctx.kwFull !== sb) ? `关于${ctx.kwFull}` : pick([`关于${sb}`, '关于本站', '我们是做什么的', '认识一下这里'], r)), null)}<div class="md:columns-2 gap-10 text-zinc-700 leading-relaxed space-y-4">${CR.aboutText(ctx).map((x, i) => `<p class="${i === 0 ? p + '-drop' : ''}">${esc(x)}</p>`).join('')}</div>`);
  const show = sec('showcase', `${head(pick(['内容', '目录'], r), pick(['内容一览', '这里都有些什么', '能看到什么', `${sb}内容一览`], r), null)}<div class="grid md:grid-cols-2 gap-x-10">${CR.showcaseItems(ctx).map((x, i) => `<div class="flex gap-5 py-5 border-b border-zinc-200"><span class="text-4xl font-black text-zinc-200 w-12 shrink-0">0${i + 1}</span><div class="flex-1"><h3 class="text-lg font-black">${esc(x.title)}</h3><p class="text-sm text-zinc-600 mt-1.5 leading-relaxed">${esc(x.txt)}</p></div>${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', `w-24 shrink-0 ${m ? 'aspect-[3/4]' : 'aspect-square'} object-cover`)}</div>`).join('')}</div>`);
  const rank = sec('rank', `<div class="grid lg:grid-cols-12 gap-10"><div class="lg:col-span-5">${head(pick(['榜单', '排行'], r), ctx.secTitles.rank, null)}<ol>${ctx.rankItems.slice(0, 6).map((x, i) => `<li class="flex items-baseline gap-4 py-3 border-b border-zinc-200"><span class="text-3xl font-black ${i < 3 ? p + '-acc' : 'text-zinc-300'} w-8">${i + 1}</span><span class="flex-1 font-bold">${esc(x.title)}</span><span class="text-sm text-zinc-500">${x.tag}</span></li>`).join('')}</ol></div>
    <div id="${p}-reviews" class="lg:col-span-7">${head(pick(['读者来信', '大家说'], r), ctx.secTitles.reviews, esc(ctx.revNote))}<div class="grid sm:grid-cols-2 gap-x-8">${ctx.reviews.slice(0, 4).map(x => `<blockquote class="py-4 border-b border-zinc-200"><p class="text-4xl leading-none ${p}-acc font-black">“</p><p class="text-zinc-700 leading-relaxed -mt-2">${esc(x.body)}</p><footer class="text-xs text-zinc-500 mt-2">— ${esc(x.name)}，${x.date}</footer></blockquote>`).join('')}</div></div></div>`);
  const guide = sec('guide', `${head(pick(['指南', '说明'], r), pick(['使用指南', '第一次来？看这里', '怎么用最顺手', '新手指南'], r), null)}<ol class="grid sm:grid-cols-2 lg:grid-cols-4 gap-8">${CR.guideSteps(ctx).map((s, i) => `<li><p class="${p}-kick ${p}-acc">STEP ${i + 1}</p><h3 class="text-lg font-black mt-1">${esc(s[0])}</h3><p class="text-sm text-zinc-600 mt-2 leading-relaxed">${esc(s[1])}</p></li>`).join('')}</ol>`);
  const faq = sec('faq', `${head('Q&A', pick(['常见问题', '大家常问的', '问与答'], r), null)}<dl class="grid md:grid-cols-2 gap-x-10">${ctx.faqs.map(([q, a]) => `<div class="py-4 border-b border-zinc-200"><dt class="font-black">${esc(q)}</dt><dd class="text-sm text-zinc-600 mt-2 leading-relaxed">${esc(a)}</dd></div>`).join('')}</dl>`);
  const stats = `<section class="max-w-6xl mx-auto px-4 sm:px-6 py-4"><div class="grid grid-cols-2 md:grid-cols-4 border-y-2 border-zinc-900 divide-x divide-zinc-300">${ctx.statData.map(d => `<div class="py-5 text-center"><p class="text-3xl font-black">${esc(d[0])}</p><p class="text-xs text-zinc-500 mt-1">${esc(d[1])}</p></div>`).join('')}</div></section>`;
  const foot = `<footer class="mt-10 border-t-4 border-zinc-900 py-10 text-sm text-zinc-600"><div class="max-w-6xl mx-auto px-4 sm:px-6 grid md:grid-cols-4 gap-8">
    <div class="md:col-span-2"><p class="text-2xl font-black text-zinc-900">${esc(sb)}</p><p class="mt-3 leading-relaxed max-w-md">${esc(ctx.footDesc)}</p></div>
    <div><p class="${p}-kick mb-3">${pick(['栏目', '分类'], r)}</p>${ctx.dimRows.slice(0, 5).map(d => `<a href="#${p}-${d.id}" class="block py-1 hover:underline">${esc(d.name)}</a>`).join('')}</div>
    <div><p class="${p}-kick mb-3">${pick(['关于', '帮助'], r)}</p><a href="#${p}-about" class="block py-1">关于本站</a><a href="#${p}-guide" class="block py-1">使用指南</a><a href="#${p}-faq" class="block py-1">常见问题</a></div>
  </div><div class="max-w-6xl mx-auto px-4 sm:px-6 mt-8 pt-4 border-t border-zinc-300 flex flex-wrap justify-between gap-2 text-xs"><span>© ${new Date().getFullYear()} ${esc(sbWeb(ctx.kwFull || sb))}</span><span>${esc(ctx.footNote)}</span></div></footer>`;
  const rows = PX.mixRows(ctx, ctx.dimRows, (row, i) => (i % 2 === 0 ? rowB : rowA)(row), false);
  const body = PX.shuffleMid(ctx, PX.weave(ctx, [hero, stats, rows[0], rows[1], about, rows[2], rank, ...rows.slice(3, 5), show, ...rows.slice(5)].filter(Boolean), false), 2, 0).concat([guide, faq]);
  return page(ctx, `${p}-ed`, css, `${nav}\n<main>${body.join('\n')}</main>\n${foot}`);
}

// ====================================================================================
// 3) SIDEBAR 侧边栏门户风(左侧固定分类栏)
// ====================================================================================
function sidebar(ctx) {
  const p = ctx.prefix, r = ctx.r, sb = sbOf(ctx), m = isManga(ctx), c0 = ctx.cards[0], v = ctx.pro.hero, dark = ctx.pro.hdr === 'dark';
  const css = `body.${p}-sd{background:#f1f5f9;color:#0f172a;}
.${p}-sd .${p}-side{background:${dark ? '#0f172a' : '#ffffff'};color:${dark ? '#cbd5e1' : '#334155'};}
.${p}-sd .${p}-side a.${p}-si:hover{background:${dark ? 'rgba(255,255,255,.06)' : '#f1f5f9'};}
.${p}-sd .${p}-box{background:#fff;border-radius:14px;border:1px solid #e2e8f0;}`;
  const icons = ['M4 6h16M4 12h10M4 18h7', 'M12 2l3 7h7l-5.5 4 2 7L12 16l-6.5 4 2-7L2 9h7z', 'M3 12h18M12 3v18', 'M5 5h14v14H5z', 'M4 19V5l8 6 8-6v14', 'M12 21a9 9 0 110-18 9 9 0 010 18z'];
  const side = `<aside class="${p}-side hidden lg:flex flex-col w-60 shrink-0 h-screen sticky top-0 border-r ${dark ? 'border-slate-800' : 'border-slate-200'} p-5 overflow-y-auto">
    <a href="#${p}-top" class="flex items-center gap-2.5 mb-8"><span class="w-9 h-9 rounded-xl ${p}-grad flex items-center justify-center font-black text-sm">${esc(ctx.logoText)}</span><span class="${p}-bt font-black text-lg ${dark ? 'text-white' : 'text-slate-900'}">${esc(sb)}</span></a>
    <p class="text-[11px] font-bold tracking-wider opacity-50 mb-2">${pick(['浏览', '导航', '分类'], r)}</p>
    <nav class="space-y-1 text-sm">${ctx.navSections.map((x, i) => `<a href="#${p}-${x.id}" class="${p}-si ${p}-nl flex items-center gap-3 px-3 py-2 rounded-lg ${i === 0 ? p + '-accbg' : ''}"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="${icons[i % icons.length]}"/></svg>${esc(x.label)}</a>`).join('')}</nav>
    <p class="text-[11px] font-bold tracking-wider opacity-50 mt-8 mb-2">${pick(['热门标签', '大家在搜'], r)}</p>
    <div class="flex flex-wrap gap-1.5">${pickN(ctx.tags, 6, r).map(t => `<span class="text-xs px-2 py-1 rounded-md ${dark ? 'bg-slate-800' : 'bg-slate-100'}">${esc(t)}</span>`).join('')}</div>
    <div class="mt-auto pt-6 text-xs opacity-60">${esc(ctx.statData[0][1])} ${esc(ctx.statData[0][0])} · ${esc(ctx.statData[1][1])} ${esc(ctx.statData[1][0])}</div>
  </aside>`;
  const topbar = `<header class="${p}-nav sticky top-0 z-40 bg-white/90 backdrop-blur border-b border-slate-200">
    <div class="px-4 sm:px-8 h-16 flex items-center gap-4"><a href="#${p}-top" class="lg:hidden ${p}-bt font-black text-lg shrink-0">${esc(sb)}</a>
    <div class="flex-1 max-w-xl hidden sm:flex items-center gap-2 bg-slate-100 rounded-full px-4 py-2 text-sm text-slate-400"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4-4"/></svg>${esc(pick(['搜索你想看的', '输入关键词', '搜一搜'], r))}</div>
    <a href="${go(ctx)}" class="ml-auto ${p}-grad text-sm font-bold px-4 py-2 rounded-full hidden sm:inline-flex">${esc(ctx.btnPrimary)}</a>${burger(ctx, 'lg:hidden ml-auto sm:ml-0')}</div>
    <div class="lg:hidden flex gap-2 overflow-x-auto px-4 pb-3 text-sm">${ctx.navSections.map(x => `<a href="#${p}-${x.id}" class="shrink-0 px-3 py-1 rounded-full bg-slate-100">${esc(x.label)}</a>`).join('')}</div>
    ${mmenu(ctx, 'lg:hidden border-t border-slate-200 bg-white')}</header>`;
  const h1 = `<h1 class="text-2xl sm:text-4xl font-black leading-tight">${R.h1t(ctx)}</h1>`;
  const og = cls => `<img src="${ctx.ogImage}" width="${ctx.ogW}" height="${ctx.ogH}" fetchpriority="high" alt="${esc(sb)}横幅" class="${cls}">`;
  const btns = `<div class="flex flex-wrap gap-3"><a href="${go(ctx)}" class="${p}-grad font-bold px-5 py-2.5 rounded-xl text-sm inline-flex items-center gap-2" aria-label="播放">${playSvg(14)}${esc(ctx.btnPrimary)}</a><a href="#${p}-rank" class="bg-white/15 backdrop-blur font-bold px-5 py-2.5 rounded-xl text-sm border border-white/30">${esc(ctx.rankName)}</a></div>`;
  const hero = v === 0
    ? `<section id="${p}-top" class="grid xl:grid-cols-3 gap-5"><div class="xl:col-span-2 relative rounded-2xl overflow-hidden min-h-[340px] text-white">${og('absolute inset-0 w-full h-full object-cover')}<div class="absolute inset-0 bg-gradient-to-tr from-slate-950/95 via-slate-900/60 to-transparent"></div><div class="relative p-6 sm:p-10 flex flex-col justify-end h-full min-h-[340px] space-y-4">${h1}<p class="text-slate-200 max-w-xl">${esc(ctx.heroSub)}</p>${btns}</div></div>
    <div class="grid grid-cols-2 xl:grid-cols-1 gap-5">${ctx.cards.slice(1, 3).map(x => `<a href="${go(ctx)}" class="relative rounded-2xl overflow-hidden block min-h-[160px]">${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', 'absolute inset-0 w-full h-full object-cover')}<div class="absolute inset-0 bg-gradient-to-t from-black/80 to-transparent"></div><div class="absolute bottom-0 p-4 text-white"><p class="font-bold">${esc(x.title)}</p><p class="text-xs opacity-80">${esc(x.status)}</p></div></a>`).join('')}</div></section>`
    : `<section id="${p}-top" class="${p}-box p-6 sm:p-8 grid md:grid-cols-[1fr_auto] gap-8 items-center"><div class="space-y-4"><span class="inline-block ${p}-soft3 ${p}-acc text-xs font-bold px-3 py-1 rounded-full">${esc(ctx.eyebrow)}</span>${h1}<p class="text-slate-600">${esc(ctx.heroSub)}</p><div class="flex flex-wrap gap-3"><a href="${go(ctx)}" class="${p}-grad font-bold px-5 py-2.5 rounded-xl text-sm" aria-label="播放">${esc(ctx.btnPrimary)}</a><a href="#${p}-rank" class="font-bold px-5 py-2.5 rounded-xl text-sm bg-slate-100">${esc(ctx.rankName)}</a></div></div>
    <div class="flex gap-3">${ctx.cards.slice(0, 3).map((x, i) => `<a href="${go(ctx)}" class="block w-28 sm:w-36 rounded-xl overflow-hidden ${i === 1 ? '-translate-y-3' : ''} shadow-lg">${i === 0 ? og('w-full aspect-[3/4] object-cover') : imed(ctx, 'shelf', x.title + '配图', 'w-full aspect-[3/4] object-cover')}</a>`).join('')}</div></section>`;
  const tabs = () => `<div class="flex gap-1 text-xs">${pickN(['最新', '最热', '好评', '完结', '连载', '本周'], 3, r).map((t, i) => `<span class="px-2.5 py-1 rounded-md ${i === 0 ? p + '-accbg' : 'bg-slate-100 text-slate-500'}">${t}</span>`).join('')}</div>`;
  const rowS = row => `<section id="${p}-${row.id}" class="${p}-box p-5 sm:p-6"><div class="flex flex-wrap items-center justify-between gap-3 mb-1"><h2 class="${p}-title text-lg sm:text-xl font-black">${esc(row.name)}</h2>${tabs()}</div><p class="text-xs text-slate-500 mb-4">${esc(row.lead)}</p>
    <div class="grid grid-cols-2 sm:grid-cols-3 ${m ? 'xl:grid-cols-6' : 'xl:grid-cols-4'} gap-4">${row.cards.slice(0, m ? 6 : 4).map(x => `<a href="${go(ctx)}" class="block group"><div class="relative rounded-xl overflow-hidden">${wide(ctx, x)}<span class="absolute bottom-1.5 right-1.5 text-[10px] bg-black/60 text-white px-1.5 rounded">${esc(x.status)}</span></div><p class="text-sm font-semibold mt-2 truncate group-hover:${p}-acc">${esc(x.title)}</p><p class="text-xs text-slate-400">${x.tag} · ${esc(x.genre || '')}</p></a>`).join('')}</div></section>`;
  const rankBox = `<div id="${p}-rank" class="${p}-box p-5"><h2 class="${p}-title font-black text-lg mb-3">${esc(ctx.secTitles.rank)}</h2><ol class="space-y-2.5">${ctx.rankItems.slice(0, 8).map((x, i) => `<li class="flex items-center gap-3 text-sm"><span class="w-5 text-center font-black ${i < 3 ? p + '-acc' : 'text-slate-400'}">${i + 1}</span><span class="flex-1 truncate">${esc(x.title)}</span><span class="text-xs text-slate-400">${x.score}</span></li>`).join('')}</ol></div>`;
  const revBox = `<div id="${p}-reviews" class="${p}-box p-5"><h2 class="${p}-title font-black text-lg">${esc(ctx.secTitles.reviews)}</h2><p class="text-xs text-slate-400 mb-3">${esc(ctx.revNote)}</p><div class="space-y-3">${ctx.reviews.slice(0, 3).map(x => `<div class="text-sm"><p class="text-slate-600 leading-relaxed">${esc(x.body)}</p><p class="text-xs text-slate-400 mt-1">${esc(x.name)} · ${x.date}</p></div>`).join('')}</div></div>`;
  const about = `<section id="${p}-about" class="${p}-box p-6 sm:p-8 grid md:grid-cols-[2fr_1fr] gap-8 items-center"><div><h2 class="${p}-title text-xl sm:text-2xl font-black mb-4">${esc(((ctx.kwFull && ctx.kwFull !== sb) ? `关于${ctx.kwFull}` : pick([`关于${sb}`, '关于本站', '我们是做什么的', '认识一下这里'], r)))}</h2><div class="space-y-3 text-sm text-slate-600 leading-relaxed">${CR.aboutText(ctx).map(x => `<p>${esc(x)}</p>`).join('')}</div></div><div class="rounded-xl overflow-hidden">${imed(ctx, 'featured', sb + '介绍配图', `w-full ${m ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}</div></section>`;
  const show = `<section id="${p}-showcase" class="${p}-box p-6 sm:p-8"><h2 class="${p}-title text-xl sm:text-2xl font-black mb-5">${esc(pick(['内容一览', '这里都有些什么', '能看到什么', `${sb}内容一览`], r))}</h2><div class="grid sm:grid-cols-2 gap-5">${CR.showcaseItems(ctx).map(x => `<div class="flex gap-4 items-start">${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', `w-28 shrink-0 rounded-xl ${m ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}<div><h3 class="font-bold">${esc(x.title)}</h3><p class="text-sm text-slate-600 mt-1 leading-relaxed">${esc(x.txt)}</p></div></div>`).join('')}</div></section>`;
  const guide = `<section id="${p}-guide" class="${p}-box p-6 sm:p-8"><h2 class="${p}-title text-xl sm:text-2xl font-black mb-5">${esc(pick(['使用指南', '第一次来？看这里', '怎么用最顺手', '新手指南'], r))}</h2><ol class="grid sm:grid-cols-2 xl:grid-cols-4 gap-4">${CR.guideSteps(ctx).map((s, i) => `<li class="rounded-xl bg-slate-50 p-4"><span class="text-xs font-black ${p}-acc">STEP ${i + 1}</span><h3 class="font-bold mt-1">${esc(s[0])}</h3><p class="text-sm text-slate-600 mt-1.5 leading-relaxed">${esc(s[1])}</p></li>`).join('')}</ol></section>`;
  const faq = `<section id="${p}-faq" class="${p}-box p-6 sm:p-8"><h2 class="${p}-title text-xl sm:text-2xl font-black mb-4">${esc(pick(['常见问题', '大家常问的', '问与答'], r))}</h2><div class="divide-y divide-slate-100">${ctx.faqs.map(([q, a], i) => `<details class="py-3" ${i === 0 ? 'open' : ''}><summary class="font-semibold flex justify-between">${esc(q)}<span class="text-slate-400">⌄</span></summary><p class="text-sm text-slate-600 mt-2 leading-relaxed">${esc(a)}</p></details>`).join('')}</div></section>`;
  const foot = `<footer class="px-4 sm:px-8 py-8 text-xs text-slate-500 border-t border-slate-200 flex flex-wrap justify-between gap-3"><span>© ${new Date().getFullYear()} ${esc(sbWeb(ctx.kwFull || sb))} · ${esc(ctx.footDesc)}</span><span>${esc(ctx.footNote)}</span></footer>`;
  const boxed = h => h.includes(p + '-box') ? h : h.replace('<section ', '<section class="' + p + '-box p-5 sm:p-6" ');
  const rows = PX.mixRows(ctx, ctx.dimRows, rowS, false).map(boxed);
  const main = `<div class="px-4 sm:px-8 py-6 space-y-6">${hero}
    <div class="grid xl:grid-cols-[1fr_300px] gap-6"><div class="space-y-6 min-w-0">${PX.shuffleMid(ctx, PX.weave(ctx, [rows[0], rows[1], about, rows[2], show, ...rows.slice(3)].filter(Boolean), false), 0, 0).map(boxed).join('\n')}</div><div class="space-y-6">${rankBox}${revBox}</div></div>
    ${guide}${faq}</div>`;
  return page(ctx, `${p}-sd`, css, `<div class="flex">${side}<div class="flex-1 min-w-0">${topbar}<main>${main}</main>${foot}</div></div>`);
}

// ====================================================================================
// 4) BENTO 便当格风(浅色圆角大底板)
// ====================================================================================
function bento(ctx) {
  const p = ctx.prefix, r = ctx.r, sb = sbOf(ctx), m = isManga(ctx), c0 = ctx.cards[0], v = ctx.pro.hero, c = PALS[ctx.pro.pal];
  const css = `body.${p}-bt0{background:#ffffff;color:#1c1917;}
.${p}-bt0 .${p}-panel{border-radius:2rem;}
.${p}-bt0 .${p}-tile{border-radius:1.5rem;overflow:hidden;}
.${p}-bt0 .${p}-p1{background:${c.soft};}
.${p}-bt0 .${p}-p2{background:#f5f5f4;}
.${p}-bt0 .${p}-p3{background:#1c1917;color:#fafaf9;}`;
  const nav = `<header class="${p}-nav sticky top-3 z-50 px-3"><div class="max-w-5xl mx-auto bg-white/90 backdrop-blur border border-stone-200 shadow-lg shadow-stone-200/50 rounded-full pl-5 pr-3 h-14 flex items-center gap-6">
    <a href="#${p}-top" class="${p}-bt font-black text-lg flex items-center gap-2 shrink-0"><span class="w-2.5 h-2.5 rounded-full ${p}-accbg"></span>${esc(sb)}</a>
    <nav class="hidden md:flex gap-5 text-sm text-stone-600">${ctx.navSections.slice(0, 5).map(x => `<a href="#${p}-${x.id}" class="${p}-nl hover:text-stone-900">${esc(x.label)}</a>`).join('')}</nav>
    <a href="${go(ctx)}" class="ml-auto ${p}-accbg text-sm font-bold px-4 py-2 rounded-full hidden sm:inline-flex">${esc(ctx.btnPrimary)}</a>${burger(ctx, 'md:hidden ml-auto sm:ml-0')}</div>
    ${mmenu(ctx, 'md:hidden max-w-5xl mx-auto mt-2 bg-white border border-stone-200 rounded-2xl')}</header>`;
  const og = cls => `<img src="${ctx.ogImage}" width="${ctx.ogW}" height="${ctx.ogH}" fetchpriority="high" alt="首屏配图" class="${cls}">`;
  const titleTile = `<div class="${p}-tile ${p}-p1 p-7 sm:p-9 flex flex-col justify-between gap-6 ${v === 0 ? 'md:col-span-2 md:row-span-2' : 'md:col-span-2'}"><div class="space-y-4"><span class="inline-block bg-white text-xs font-bold px-3 py-1 rounded-full ${p}-acc">${esc(ctx.eyebrow)}</span><h1 class="text-3xl sm:text-4xl font-black leading-tight">${R.h1t(ctx)}</h1><p class="text-stone-600 leading-relaxed">${esc(ctx.heroSub)}</p></div><div class="flex flex-wrap gap-3"><a href="${go(ctx)}" class="${p}-accbg font-bold px-6 py-3 rounded-full text-sm inline-flex items-center gap-2" aria-label="播放">${playSvg(14)}${esc(ctx.btnPrimary)}</a><a href="#${p}-rank" class="bg-white font-bold px-6 py-3 rounded-full text-sm">${esc(ctx.rankName)}</a></div></div>`;
  const imgTile = cls => `<a href="${go(ctx)}" class="${p}-tile relative block min-h-[220px] ${cls}">${og('absolute inset-0 w-full h-full object-cover')}<span class="absolute bottom-3 left-3 bg-white/90 text-xs font-bold px-3 py-1 rounded-full">${esc(c0.title)}</span></a>`;
  const statTile = d => `<div class="${p}-tile ${p}-p3 p-6 flex flex-col justify-end min-h-[140px]"><p class="text-3xl font-black">${esc(d[0])}</p><p class="text-xs opacity-60 mt-1">${esc(d[1])}</p></div>`;
  const miniRank = `<div class="${p}-tile ${p}-p2 p-6"><p class="text-xs font-bold ${p}-acc mb-3">${esc(pick(['今日热门', '正在热看', '大家在看'], r))}</p><ol class="space-y-2 text-sm">${ctx.rankItems.slice(0, 4).map((x, i) => `<li class="flex gap-2 truncate"><span class="font-black text-stone-400">${i + 1}</span>${esc(x.title)}</li>`).join('')}</ol></div>`;
  const hero = v === 0
    ? `<section id="${p}-top" class="max-w-6xl mx-auto px-4 pt-8 grid md:grid-cols-4 gap-4">${titleTile}${imgTile('md:col-span-2')}${statTile(ctx.statData[0])}${miniRank}</section>`
    : `<section id="${p}-top" class="max-w-6xl mx-auto px-4 pt-8 grid md:grid-cols-4 gap-4">${imgTile('md:col-span-2 md:row-span-2 min-h-[320px]')}${titleTile}${statTile(ctx.statData[0])}${statTile(ctx.statData[1])}</section>`;
  const panelCls = ['p1', 'p2', 'p2', 'p1'];
  const panel = (id, i, inner) => `<section id="${p}-${id}" class="max-w-6xl mx-auto px-4 py-3"><div class="${p}-panel ${p}-${panelCls[i % panelCls.length]} p-6 sm:p-10">${inner}</div></section>`;
  const head = (title, lead) => `<div class="mb-6"><h2 class="${p}-title text-2xl sm:text-3xl font-black">${esc(title)}</h2>${lead ? `<p class="text-sm text-stone-500 mt-2 max-w-3xl">${esc(lead)}</p>` : ''}</div>`;
  const rowP = (row, i) => {
    const layoutBig = i % 3 === 1;
    const cards = row.cards.slice(0, layoutBig ? 5 : 4);
    const inner = layoutBig
      ? `<div class="grid grid-cols-2 md:grid-cols-4 gap-4">${cards.map((x, k) => `<a href="${go(ctx)}" class="${p}-tile bg-white block ${k === 0 ? 'col-span-2 row-span-2' : ''}">${k === 0 ? imed(ctx, m ? 'shelf' : 'featured', x.title + '配图', `w-full ${m ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`) : wide(ctx, x)}<div class="p-4"><p class="font-bold ${k === 0 ? 'text-lg' : 'text-sm'}">${esc(x.title)}</p>${k === 0 ? `<p class="text-sm text-stone-500 mt-1">${esc(x.blurb)}</p>` : ''}<p class="text-xs text-stone-400 mt-1">${esc(x.status)} · ${x.tag}</p></div></a>`).join('')}</div>`
      : `<div class="grid grid-cols-2 ${m ? 'md:grid-cols-4' : 'md:grid-cols-4'} gap-4">${cards.map(x => `<a href="${go(ctx)}" class="${p}-tile bg-white block">${wide(ctx, x)}<div class="p-4"><span class="text-[11px] font-bold ${p}-acc">${esc(x.genre || '')}</span><p class="font-bold text-sm mt-0.5">${esc(x.title)}</p><p class="text-xs text-stone-400 mt-1">${esc(x.status)} · ${x.tag}</p></div></a>`).join('')}</div>`;
    return panel(row.id, i, `<div class="flex flex-col sm:flex-row sm:items-end justify-between gap-2">${head(row.name, row.lead)}<a href="#${p}-rank" class="text-sm font-bold mb-6 shrink-0 bg-white px-4 py-2 rounded-full">${more(ctx)} →</a></div>${inner}`);
  };
  const about = `<section id="${p}-about" class="max-w-6xl mx-auto px-4 py-3 grid md:grid-cols-3 gap-4"><div class="${p}-tile ${p}-p2 p-7 sm:p-9 md:col-span-2">${head(((ctx.kwFull && ctx.kwFull !== sb) ? `关于${ctx.kwFull}` : pick([`关于${sb}`, '关于本站', '我们是做什么的', '认识一下这里'], r)))}<div class="space-y-3 text-stone-600 leading-relaxed">${CR.aboutText(ctx).map(x => `<p>${esc(x)}</p>`).join('')}</div></div><div class="${p}-tile min-h-[260px] relative">${imed(ctx, 'featured', sb + '介绍配图', 'absolute inset-0 w-full h-full object-cover')}</div></section>`;
  const rankRev = `<section id="${p}-rank" class="max-w-6xl mx-auto px-4 py-3 grid md:grid-cols-2 gap-4"><div class="${p}-tile ${p}-p3 p-7 sm:p-9"><h2 class="${p}-title text-2xl font-black mb-5">${esc(ctx.secTitles.rank)}</h2><ol class="space-y-3">${ctx.rankItems.slice(0, 6).map((x, i) => `<li class="flex items-center gap-4"><span class="w-9 h-9 rounded-full ${i < 3 ? p + '-accbg' : 'bg-white/10'} flex items-center justify-center font-black text-sm">${i + 1}</span><span class="flex-1 font-semibold truncate">${esc(x.title)}</span><span class="text-sm opacity-60">${x.tag}</span></li>`).join('')}</ol></div>
    <div id="${p}-reviews" class="${p}-tile ${p}-p1 p-7 sm:p-9"><h2 class="${p}-title text-2xl font-black">${esc(ctx.secTitles.reviews)}</h2><p class="text-sm text-stone-500 mb-5">${esc(ctx.revNote)}</p><div class="grid gap-3">${ctx.reviews.slice(0, 3).map(x => `<div class="bg-white rounded-2xl p-4"><p class="text-sm text-stone-700 leading-relaxed">${esc(x.body)}</p><p class="text-xs text-stone-400 mt-2">${esc(x.name)} · ${x.date}</p></div>`).join('')}</div></div></section>`;
  const show = panel('showcase', 1, `${head(pick(['内容一览', '这里都有些什么', '能看到什么', `${sb}内容一览`], r))}<div class="grid sm:grid-cols-2 gap-4">${CR.showcaseItems(ctx).map(x => `<div class="${p}-tile bg-white flex">${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', `w-32 sm:w-40 shrink-0 object-cover ${m ? 'aspect-[3/4]' : ''}`)}<div class="p-5"><h3 class="font-bold text-lg">${esc(x.title)}</h3><p class="text-sm text-stone-600 mt-1.5 leading-relaxed">${esc(x.txt)}</p></div></div>`).join('')}</div>`);
  const guide = `<section id="${p}-guide" class="max-w-6xl mx-auto px-4 py-3"><div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">${CR.guideSteps(ctx).map((s, i) => `<div class="${p}-tile ${i % 2 ? p + '-p2' : p + '-p1'} p-6"><span class="w-10 h-10 rounded-full ${p}-accbg flex items-center justify-center font-black">${i + 1}</span><h3 class="font-black text-lg mt-4">${esc(s[0])}</h3><p class="text-sm text-stone-600 mt-2 leading-relaxed">${esc(s[1])}</p></div>`).join('')}</div></section>`;
  const faq = panel('faq', 2, `${head(pick(['常见问题', '大家常问的', '问与答'], r))}<div class="grid md:grid-cols-2 gap-3">${ctx.faqs.map(([q, a]) => `<div class="bg-white rounded-2xl p-5"><p class="font-bold">${esc(q)}</p><p class="text-sm text-stone-600 mt-2 leading-relaxed">${esc(a)}</p></div>`).join('')}</div>`);
  const foot = `<footer class="max-w-6xl mx-auto px-4 py-6"><div class="${p}-panel ${p}-p3 p-8 sm:p-10 grid md:grid-cols-3 gap-8 text-sm"><div><p class="text-2xl font-black">${esc(sb)}</p><p class="opacity-60 mt-3 leading-relaxed">${esc(ctx.footDesc)}</p></div><div class="opacity-80">${ctx.dimRows.slice(0, 5).map(d => `<a href="#${p}-${d.id}" class="block py-1">${esc(d.name)}</a>`).join('')}</div><div class="opacity-80"><a href="#${p}-faq" class="block py-1">常见问题</a><a href="#${p}-guide" class="block py-1">使用指南</a><a href="#${p}-about" class="block py-1">关于本站</a></div><p class="md:col-span-3 text-xs opacity-50 pt-4 border-t border-white/10">© ${new Date().getFullYear()} ${esc(sbWeb(ctx.kwFull || sb))} · ${esc(ctx.footNote)}</p></div></footer>`;
  const rows = PX.mixRows(ctx, ctx.dimRows, rowP, false);
  const body = PX.shuffleMid(ctx, PX.weave(ctx, [hero, rows[0], about, rows[1], rankRev, ...rows.slice(2, 4), show, ...rows.slice(4)].filter(Boolean), false), 1, 0).concat([guide, faq]);
  return page(ctx, `${p}-bt0`, css, `${nav}\n<main class="pb-4">${body.join('\n')}</main>\n${foot}`);
}

module.exports = { stream, editorial, sidebar, bento, FAMS: ['stream', 'editorial', 'sidebar', 'bento'], _h: { baseCss, burger, mmenu, playSvg, PALS } }; // _h 给 pro3.js(12-14 新 5 套)共用
