// 12-14 某分组:版面从 5 套加到 10 套 —— 再加 5 套整页手法完全不同的家族
//   neon    霓虹暗色风:深紫黑底、玻璃卡片、发光描边、等宽小标签、渐变大字
//   wall    瀑布流图墙风:浅米底、居中搜索顶栏+分类胶囊、高低错落的图钉卡片
//   brutal  粗线框撞色风:米黄底、3px 黑框+硬投影、贴纸标签、滚动公告条
//   tvguide 电视节目单风:深蓝频道条、「正在播出」进度条、时间表排法、收视榜条形
//   mono    极简留白风:黑白、左侧固定小标题+大编号、无圆角通栏大图、细线分隔
// 每家族 2 种首屏;@/www 必是不同家族(assemble.pickPro 控制)
'use strict';
const R = require('./render');
const S = require('./sections');
const CR = require('./content_rich');
const PX = require('./pro_extra');
const { pick, pickN } = require('./config');
const H = require('./pro2')._h;
const esc = R.esc, imed = R.imed;

const sbOf = ctx => ctx.sb || ctx.keyword;
const isManga = ctx => ctx.img === 'manga';
const poster = (ctx, x, cls) => imed(ctx, 'shelf', x.title + '配图', cls || 'w-full aspect-[3/4] object-cover');
const wide = (ctx, x, cls) => imed(ctx, isManga(ctx) ? 'shelf' : 'card', x.title + '配图', cls || `w-full ${isManga(ctx) ? 'aspect-[3/4]' : 'aspect-[16/10]'} object-cover`);
const go = ctx => `#${ctx.prefix}-${ctx.firstId}`;
const more = ctx => pick(['查看全部', '查看更多', '更多'], ctx.r);
const sbWeb = sb => /网站?$/.test(sb) ? sb : sb + '网';
const aboutT = (ctx, sb) => (ctx.kwFull && ctx.kwFull !== sb) ? `关于${ctx.kwFull}` : pick([`关于${sb}`, '关于本站', '我们是做什么的', '认识一下这里'], ctx.r);
const showT = (ctx, sb) => pick(['内容一览', '这里都有些什么', '能看到什么', `${sb}内容一览`], ctx.r);
const guideT = ctx => pick(['使用指南', '第一次来？看这里', '怎么用最顺手', '新手指南'], ctx.r);
const faqT = ctx => pick(['常见问题', '大家常问的', '问与答'], ctx.r);
const yr = ctx => new Date().getFullYear();
const og = (ctx, alt, cls) => `<img src="${ctx.ogImage}" width="${ctx.ogW}" height="${ctx.ogH}" fetchpriority="high" alt="${esc(alt)}" class="${cls}">`;

function page(ctx, cls, css, inner, dark) {
  return `${R.head(ctx).replace('</style>', H.baseCss(ctx, css) + PX.lookCss(ctx, H.PALS[ctx.pro.pal].a, dark) + '\n</style>')}
<body class="antialiased ${ctx.prefix}-x ${cls}">
${inner}
${S.menuScript(ctx)}
${S.jsonld(ctx)}
</body>
</html>`;
}

// ====================================================================================
// 6) NEON 霓虹暗色风
// ====================================================================================
function neon(ctx) {
  const p = ctx.prefix, r = ctx.r, sb = sbOf(ctx), m = isManga(ctx), c0 = ctx.cards[0], v = ctx.pro.hero, c = H.PALS[ctx.pro.pal];
  const css = `body.${p}-ne{background:#0b0a1a;color:#d4d4f0;}
.${p}-ne .${p}-glass{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.09);}
.${p}-ne .${p}-glow{box-shadow:0 0 0 1px ${c.a}66,0 0 28px -6px ${c.a};}
.${p}-ne .${p}-gt{background:linear-gradient(90deg,#fff 10%,${c.a} 65%,${c.b});-webkit-background-clip:text;background-clip:text;color:transparent;}
.${p}-ne .${p}-mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;letter-spacing:.06em;}
.${p}-ne .${p}-fx{background:radial-gradient(640px 320px at 12% 0%,${c.a}30,transparent 70%),radial-gradient(520px 320px at 92% 18%,${c.b}24,transparent 70%);}
.${p}-ne .${p}-gc{transition:box-shadow .25s,transform .25s;}
.${p}-ne .${p}-gc:hover{transform:translateY(-3px);box-shadow:0 0 0 1px ${c.a}88,0 12px 30px -10px ${c.a};}`;
  const nav = `<header class="${p}-nav sticky top-0 z-50 bg-[#0b0a1a]/85 backdrop-blur border-b border-white/10">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center gap-6"><a href="#${p}-top" class="${p}-bt font-black text-xl text-white shrink-0"><span class="${p}-mono ${p}-acc text-sm mr-1">//</span>${esc(sb)}</a>
  <nav class="hidden lg:flex gap-5 text-sm text-zinc-400">${ctx.navSections.slice(0, 6).map(x => `<a href="#${p}-${x.id}" class="${p}-nl hover:text-white">${esc(x.label)}</a>`).join('')}</nav>
  <span class="ml-auto hidden sm:inline ${p}-mono text-[11px] ${p}-acc border border-white/15 rounded-full px-3 py-1">● ${esc(pick(['ONLINE', 'LIVE', 'UPDATED'], r))}</span>${H.burger(ctx, 'lg:hidden ml-auto sm:ml-0 text-white')}</div>
  ${H.mmenu(ctx, 'lg:hidden bg-[#0b0a1a] border-t border-white/10 text-zinc-300')}</header>`;
  const h1 = `<h1 class="${p}-gt text-3xl sm:text-5xl font-black leading-tight">${R.h1t(ctx)}</h1>`;
  const btns = `<div class="flex flex-wrap gap-3"><a href="${go(ctx)}" class="${p}-grad ${p}-glow font-bold px-6 py-3 rounded-xl text-sm inline-flex items-center gap-2" aria-label="播放">${H.playSvg(14)}${esc(ctx.btnPrimary)}</a><a href="#${p}-rank" class="${p}-glass text-white font-bold px-6 py-3 rounded-xl text-sm">${esc(ctx.rankName)}</a></div>`;
  const tag = `<p class="${p}-mono text-xs ${p}-acc">[ ${esc(ctx.eyebrow)} ]</p>`;
  const hero = v === 0
    ? `<section id="${p}-top" class="${p}-fx"><div class="max-w-5xl mx-auto px-4 sm:px-6 pt-14 pb-10 text-center space-y-5">${tag}${h1}<p class="text-zinc-400 max-w-2xl mx-auto leading-relaxed">${esc(ctx.heroSub)}</p><div class="flex justify-center">${btns}</div></div>
  <div class="max-w-6xl mx-auto px-4 sm:px-6 pb-12"><a href="${go(ctx)}" class="block rounded-2xl overflow-hidden ${p}-glow">${og(ctx, sb + '首屏配图', `w-full ${m ? 'aspect-[16/9] object-top' : 'aspect-[21/9]'} object-cover`)}</a>
  <div class="grid grid-cols-2 md:grid-cols-4 gap-3 mt-4">${ctx.statData.map(d => `<div class="${p}-glass rounded-xl px-4 py-3"><p class="text-xl font-black text-white">${esc(d[0])}</p><p class="${p}-mono text-[11px] text-zinc-500 mt-0.5">${esc(d[1])}</p></div>`).join('')}</div></div></section>`
    : `<section id="${p}-top" class="${p}-fx"><div class="max-w-7xl mx-auto px-4 sm:px-6 py-14 grid lg:grid-cols-[1.1fr_1fr] gap-10 items-center"><div class="space-y-5">${tag}${h1}<p class="text-zinc-400 leading-relaxed">${esc(ctx.heroSub)}</p>${btns}
  <div class="flex flex-wrap gap-2 pt-2">${pickN(ctx.tags.filter(t => t !== sb), 5, r).map(t => `<span class="${p}-mono text-[11px] text-zinc-400 border border-white/10 rounded-md px-2 py-1">#${esc(t)}</span>`).join('')}</div></div>
  <div class="grid grid-cols-3 gap-3 items-end">${ctx.cards.slice(0, 3).map((x, i) => `<a href="${go(ctx)}" class="block rounded-xl overflow-hidden ${i === 1 ? p + '-glow -translate-y-4' : 'opacity-80'}">${i === 1 ? og(ctx, x.title + '封面', 'w-full aspect-[3/4] object-cover') : poster(ctx, x)}</a>`).join('')}</div></div></section>`;
  const head = (title, lead, i) => `<div class="flex flex-col sm:flex-row sm:items-end justify-between gap-2 mb-6"><div><p class="${p}-mono text-[11px] ${p}-acc">#${String(i + 1).padStart(2, '0')} / ${esc(pick(['SECTION', 'CHANNEL', 'PICKS'], r))}</p><h2 class="${p}-title text-2xl sm:text-3xl font-black text-white mt-1">${esc(title)}</h2>${lead ? `<p class="text-sm text-zinc-500 mt-1.5 max-w-3xl">${esc(lead)}</p>` : ''}</div></div>`;
  const sec = (id, inner, wideCls) => `<section id="${p}-${id}"><div class="max-w-7xl mx-auto px-4 sm:px-6 ${wideCls || ''}">${inner}</div></section>`;
  const rowN = (row, i) => sec(row.id, head(row.name, row.lead, i) + (i % 2 === 0
    ? `<div class="grid grid-cols-2 ${m ? 'md:grid-cols-5' : 'md:grid-cols-4'} gap-4">${row.cards.slice(0, m ? 5 : 4).map(x => `<a href="${go(ctx)}" class="${p}-glass ${p}-gc rounded-xl overflow-hidden block">${wide(ctx, x)}<div class="p-3"><p class="text-sm font-bold text-white truncate">${esc(x.title)}</p><p class="${p}-mono text-[11px] text-zinc-500 mt-1">${esc(x.status)} · ${x.score}</p></div></a>`).join('')}</div>`
    : `<div class="grid md:grid-cols-2 gap-4">${row.cards.slice(0, 4).map(x => `<a href="${go(ctx)}" class="${p}-glass ${p}-gc rounded-xl p-3 flex gap-4 items-center">${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', `w-28 shrink-0 rounded-lg ${m ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}<div class="min-w-0"><p class="${p}-mono text-[11px] ${p}-acc">${esc(x.genre || '')}</p><p class="font-bold text-white truncate">${esc(x.title)}</p><p class="text-xs text-zinc-500 mt-1 line-clamp-2">${esc(x.blurb)}</p></div></a>`).join('')}</div>`));
  const rank = sec('rank', `<div class="grid lg:grid-cols-2 gap-8"><div>${head(ctx.secTitles.rank, null, 8)}<ol class="space-y-3">${ctx.rankItems.slice(0, 7).map((x, i) => `<li class="${p}-glass rounded-xl px-4 py-3"><div class="flex items-center gap-3"><span class="${p}-mono font-black w-7 ${i < 3 ? p + '-acc' : 'text-zinc-600'}">${String(i + 1).padStart(2, '0')}</span><span class="flex-1 truncate text-white text-sm font-semibold">${esc(x.title)}</span><span class="${p}-mono text-xs text-zinc-400">${x.score}</span></div><div class="h-1 rounded-full bg-white/10 mt-2"><div class="h-1 rounded-full ${p}-grad" style="width:${Math.round(Number(x.score) * 10)}%"></div></div></li>`).join('')}</ol></div>
  <div id="${p}-reviews">${head(ctx.secTitles.reviews, esc(ctx.revNote), 9)}<div class="space-y-3">${ctx.reviews.slice(0, 4).map(x => `<div class="${p}-glass rounded-xl p-5"><p class="text-sm text-zinc-300 leading-relaxed">${esc(x.body)}</p><p class="${p}-mono text-[11px] text-zinc-500 mt-3">${esc(x.name)} · ${x.date}</p></div>`).join('')}</div></div></div>`);
  const about = sec('about', `<div class="${p}-glass rounded-2xl p-6 sm:p-10 grid lg:grid-cols-[1.4fr_1fr] gap-10 items-center"><div>${head(aboutT(ctx, sb), null, 10)}<div class="space-y-4 text-zinc-400 leading-relaxed">${CR.aboutText(ctx).map(x => `<p>${esc(x)}</p>`).join('')}</div></div><div class="rounded-xl overflow-hidden ${p}-glow">${imed(ctx, 'featured', sb + '介绍配图', `w-full ${m ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}</div></div>`);
  const show = sec('showcase', head(showT(ctx, sb), null, 11) + `<div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">${CR.showcaseItems(ctx).map(x => `<div class="${p}-glass ${p}-gc rounded-xl overflow-hidden">${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', `w-full ${m ? 'aspect-[3/4]' : 'aspect-[16/10]'} object-cover`)}<div class="p-5"><h3 class="font-bold text-white">${esc(x.title)}</h3><p class="text-sm text-zinc-400 mt-2 leading-relaxed">${esc(x.txt)}</p></div></div>`).join('')}</div>`);
  const guide = sec('guide', head(guideT(ctx), null, 12) + `<ol class="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">${CR.guideSteps(ctx).map((s, i) => `<li class="${p}-glass rounded-xl p-5 relative overflow-hidden"><span class="${p}-mono absolute -right-1 -top-3 text-6xl font-black text-white/5">0${i + 1}</span><p class="${p}-mono text-xs ${p}-acc">STEP_0${i + 1}</p><h3 class="font-bold text-white mt-2">${esc(s[0])}</h3><p class="text-sm text-zinc-400 mt-2 leading-relaxed">${esc(s[1])}</p></li>`).join('')}</ol>`);
  const faq = sec('faq', head(faqT(ctx), null, 13) + `<div class="space-y-3">${ctx.faqs.map(([q, a], i) => `<details class="${p}-glass rounded-xl px-5 py-4" ${i === 0 ? 'open' : ''}><summary class="font-semibold text-white flex justify-between gap-4">${esc(q)}<span class="${p}-mono ${p}-acc">+</span></summary><p class="text-sm text-zinc-400 mt-3 leading-relaxed">${esc(a)}</p></details>`).join('')}</div>`, 'max-w-4xl');
  const foot = `<footer class="border-t border-white/10 py-12 text-sm text-zinc-500"><div class="max-w-7xl mx-auto px-4 sm:px-6 grid md:grid-cols-4 gap-8">
    <div class="md:col-span-2"><p class="text-xl font-black text-white">${esc(sb)}</p><p class="mt-3 leading-relaxed max-w-md">${esc(ctx.footDesc)}</p></div>
    <div><p class="${p}-mono text-xs ${p}-acc mb-3">/ ${pick(['CHANNELS', 'BROWSE'], r)}</p>${ctx.dimRows.slice(0, 5).map(d => `<a href="#${p}-${d.id}" class="block py-1 hover:text-white">${esc(d.name)}</a>`).join('')}</div>
    <div><p class="${p}-mono text-xs ${p}-acc mb-3">/ ${pick(['HELP', 'INFO'], r)}</p><a href="#${p}-guide" class="block py-1">使用指南</a><a href="#${p}-faq" class="block py-1">常见问题</a><a href="#${p}-about" class="block py-1">关于本站</a></div></div>
    <p class="max-w-7xl mx-auto px-4 sm:px-6 ${p}-mono text-[11px] mt-10">© ${yr(ctx)} ${esc(sbWeb(ctx.kwFull || sb))} · ${esc(ctx.footNote)}</p></footer>`;
  const rows = PX.mixRows(ctx, ctx.dimRows, rowN, true);
  const body = PX.shuffleMid(ctx, PX.weave(ctx, [hero, rows[0], rows[1], about, rows[2], rank, ...rows.slice(3, 5), show, ...rows.slice(5)].filter(Boolean), true), 1, 0).concat([guide, faq]);
  return page(ctx, `${p}-ne`, css, `${nav}\n<main>${body.join('\n')}</main>\n${foot}`, true);
}

// ====================================================================================
// 7) WALL 瀑布流图墙风
// ====================================================================================
function wall(ctx) {
  const p = ctx.prefix, r = ctx.r, sb = sbOf(ctx), m = isManga(ctx), c0 = ctx.cards[0], v = ctx.pro.hero;
  const css = `body.${p}-wl{background:#f4f2ee;color:#1f1d1a;}
.${p}-wl .${p}-pin{break-inside:avoid;margin-bottom:16px;background:#fff;border-radius:18px;overflow:hidden;display:block;}
.${p}-wl .${p}-pin:hover img{opacity:.92;}
.${p}-wl .${p}-chip{background:#fff;border:1px solid #e7e2da;}
.${p}-wl .${p}-box{background:#fff;border-radius:22px;}`;
  const asp = ['aspect-[3/4]', 'aspect-[4/5]', 'aspect-square', 'aspect-[3/5]', 'aspect-[4/3]', 'aspect-[2/3]'];
  const pinImg = (x, i) => imed(ctx, (m || i % 3 !== 2) ? 'shelf' : 'card', x.title + '配图', `w-full ${asp[i % asp.length]} object-cover`);
  const nav = `<header class="${p}-nav sticky top-0 z-50 bg-[#f4f2ee]/95 backdrop-blur"><div class="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center gap-4">
    <a href="#${p}-top" class="${p}-bt font-black text-xl shrink-0 flex items-center gap-2"><span class="w-8 h-8 rounded-full ${p}-grad flex items-center justify-center text-xs">${esc(ctx.logoText)}</span>${esc(sb)}</a>
    <div class="flex-1 hidden md:flex justify-center"><div class="w-full max-w-lg ${p}-chip rounded-full px-5 py-2.5 text-sm text-stone-400 flex items-center gap-2"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4-4"/></svg>${esc(pick(['搜你想看的', '找点好看的', '输入关键词'], r))}</div></div>
    <a href="${go(ctx)}" class="ml-auto md:ml-0 ${p}-accbg text-sm font-bold px-4 py-2 rounded-full hidden sm:inline-flex">${esc(ctx.btnPrimary)}</a>${H.burger(ctx, 'md:hidden ml-auto sm:ml-0')}</div>
    <div class="max-w-7xl mx-auto px-4 sm:px-6 pb-3 flex gap-2 overflow-x-auto text-sm">${ctx.navSections.map((x, i) => `<a href="#${p}-${x.id}" class="${p}-nl shrink-0 px-4 py-1.5 rounded-full ${i === 0 ? 'bg-stone-900 text-white" style="color:#fff' : p + '-chip'}">${esc(x.label)}</a>`).join('')}</div>
    ${H.mmenu(ctx, 'md:hidden bg-white border-t border-stone-200')}</header>`;
  const h1 = `<h1 class="text-2xl sm:text-3xl font-black leading-snug">${R.h1t(ctx)}</h1>`;
  const titleCard = `<div class="${p}-pin p-6 sm:p-7 space-y-4"><span class="inline-block ${p}-soft3 ${p}-acc text-xs font-bold px-3 py-1 rounded-full">${esc(ctx.eyebrow)}</span>${h1}<p class="text-stone-600 leading-relaxed text-sm">${esc(ctx.heroSub)}</p><div class="flex flex-wrap gap-2"><a href="${go(ctx)}" class="${p}-accbg font-bold px-5 py-2.5 rounded-full text-sm inline-flex items-center gap-2" aria-label="播放">${H.playSvg(13)}${esc(ctx.btnPrimary)}</a><a href="#${p}-rank" class="bg-stone-100 font-bold px-5 py-2.5 rounded-full text-sm">${esc(ctx.rankName)}</a></div></div>`;
  const hero = v === 0
    ? `<section id="${p}-top" class="max-w-7xl mx-auto px-4 sm:px-6 pt-4 pb-6 grid lg:grid-cols-[400px_1fr] gap-5 items-start"><div class="lg:sticky lg:top-32">${titleCard}</div><div class="columns-2 md:columns-3 gap-4"><a href="${go(ctx)}" class="${p}-pin">${og(ctx, sb + '首屏配图', 'w-full aspect-[4/5] object-cover')}</a>${ctx.cards.slice(1, 6).map((x, i) => `<a href="${go(ctx)}" class="${p}-pin">${pinImg(x, i + 1)}<p class="px-4 py-3 text-sm font-semibold truncate">${esc(x.title)}</p></a>`).join('')}</div></section>`
    : `<section id="${p}-top" class="max-w-7xl mx-auto px-4 sm:px-6 pt-4 pb-6"><div class="relative rounded-[28px] overflow-hidden">${og(ctx, sb + '首屏配图', `w-full ${m ? 'aspect-[16/9] object-top' : 'aspect-[16/9] sm:aspect-[21/9]'} object-cover`)}</div>
    <div class="relative -mt-10 sm:-mt-24 mx-3 sm:mx-10 max-w-xl">${titleCard.replace(p + '-pin ', p + '-pin shadow-xl ')}</div></section>`;
  const head = (title, lead) => `<div class="mb-5 text-center"><h2 class="${p}-title text-2xl sm:text-3xl font-black">${esc(title)}</h2>${lead ? `<p class="text-sm text-stone-500 mt-2 max-w-2xl mx-auto">${esc(lead)}</p>` : ''}</div>`;
  const sec = (id, inner) => `<section id="${p}-${id}"><div class="max-w-7xl mx-auto px-4 sm:px-6">${inner}</div></section>`;
  const rowW = (row, i) => sec(row.id, head(row.name, row.lead) + `<div class="columns-2 md:columns-3 ${i % 2 ? 'lg:columns-4' : 'lg:columns-5'} gap-4">${row.cards.slice(0, i % 2 ? 7 : 9).map((x, k) => `<a href="${go(ctx)}" class="${p}-pin">${pinImg(x, k + i)}<div class="p-3"><p class="text-sm font-bold leading-snug">${esc(x.title)}</p>${k % 3 === 0 ? `<p class="text-xs text-stone-500 mt-1 line-clamp-3">${esc(x.blurb)}</p>` : ''}<p class="text-[11px] text-stone-400 mt-1.5">${esc(x.genre || '')} · ${x.tag}</p></div></a>`).join('')}</div><div class="text-center mt-2"><a href="#${p}-rank" class="${p}-chip inline-block rounded-full px-6 py-2 text-sm font-semibold">${more(ctx)}</a></div>`);
  const rank = sec('rank', `<div class="grid lg:grid-cols-[1fr_1.2fr] gap-6"><div class="${p}-box p-6 sm:p-8"><h2 class="${p}-title text-2xl font-black mb-5">${esc(ctx.secTitles.rank)}</h2><ol class="grid gap-2">${ctx.rankItems.slice(0, 8).map((x, i) => `<li class="flex items-center gap-3 rounded-full ${i < 3 ? p + '-soft3' : 'bg-stone-50'} pl-2 pr-4 py-1.5"><span class="w-7 h-7 rounded-full ${i < 3 ? p + '-accbg' : 'bg-stone-200'} flex items-center justify-center text-xs font-black">${i + 1}</span><span class="flex-1 truncate text-sm font-semibold">${esc(x.title)}</span><span class="text-xs text-stone-500">${x.tag}</span></li>`).join('')}</ol></div>
    <div id="${p}-reviews"><h2 class="${p}-title text-2xl font-black">${esc(ctx.secTitles.reviews)}</h2><p class="text-sm text-stone-500 mt-1 mb-4">${esc(ctx.revNote)}</p><div class="columns-1 sm:columns-2 gap-4">${ctx.reviews.slice(0, 5).map(x => `<div class="${p}-pin p-5"><p class="text-3xl leading-none ${p}-acc font-black">“</p><p class="text-sm text-stone-700 leading-relaxed">${esc(x.body)}</p><p class="text-xs text-stone-400 mt-3">${esc(x.name)} · ${x.date}</p></div>`).join('')}</div></div></div>`);
  const about = sec('about', `<div class="${p}-box p-6 sm:p-10 grid md:grid-cols-[1fr_260px] gap-8 items-start"><div><h2 class="${p}-title text-2xl sm:text-3xl font-black mb-5">${esc(aboutT(ctx, sb))}</h2><div class="space-y-4 text-stone-600 leading-relaxed">${CR.aboutText(ctx).map(x => `<p>${esc(x)}</p>`).join('')}</div></div><div class="columns-2 gap-3">${ctx.cards.slice(3, 7).map((x, i) => `<div class="${p}-pin !mb-3">${pinImg(x, i + 2)}</div>`).join('')}</div></div>`);
  const show = sec('showcase', head(showT(ctx, sb), null) + `<div class="columns-1 sm:columns-2 lg:columns-4 gap-4">${CR.showcaseItems(ctx).map((x, i) => `<div class="${p}-pin">${imed(ctx, m ? 'shelf' : (i % 2 ? 'card' : 'shelf'), x.title + '配图', `w-full ${m ? 'aspect-[3/4]' : (i % 2 ? 'aspect-[4/3]' : 'aspect-[4/5]')} object-cover`)}<div class="p-5"><h3 class="font-black text-lg">${esc(x.title)}</h3><p class="text-sm text-stone-600 mt-2 leading-relaxed">${esc(x.txt)}</p></div></div>`).join('')}</div>`);
  const guide = sec('guide', head(guideT(ctx), null) + `<ol class="flex flex-col md:flex-row gap-4">${CR.guideSteps(ctx).map((s, i) => `<li class="flex-1 ${p}-box p-6"><span class="inline-flex w-9 h-9 rounded-full ${p}-grad items-center justify-center font-black text-sm">${i + 1}</span><h3 class="font-black mt-3">${esc(s[0])}</h3><p class="text-sm text-stone-600 mt-2 leading-relaxed">${esc(s[1])}</p></li>`).join('')}</ol>`);
  const faq = sec('faq', head(faqT(ctx), null) + `<div class="max-w-3xl mx-auto space-y-3">${ctx.faqs.map(([q, a], i) => `<details class="${p}-box px-6 py-4" ${i === 0 ? 'open' : ''}><summary class="font-bold flex justify-between gap-4">${esc(q)}<span class="text-stone-400">⌄</span></summary><p class="text-sm text-stone-600 mt-3 leading-relaxed">${esc(a)}</p></details>`).join('')}</div>`);
  const foot = `<footer class="mt-6 py-12 text-sm text-stone-500 text-center"><div class="max-w-3xl mx-auto px-4"><p class="text-2xl font-black text-stone-900">${esc(sb)}</p><p class="mt-3 leading-relaxed">${esc(ctx.footDesc)}</p>
    <div class="flex flex-wrap justify-center gap-2 mt-6">${ctx.dimRows.slice(0, 6).map(d => `<a href="#${p}-${d.id}" class="${p}-chip rounded-full px-4 py-1.5">${esc(d.name)}</a>`).join('')}</div>
    <p class="text-xs mt-8">© ${yr(ctx)} ${esc(sbWeb(ctx.kwFull || sb))} · ${esc(ctx.footNote)}</p></div></footer>`;
  const rows = PX.mixRows(ctx, ctx.dimRows, rowW, false);
  const body = PX.shuffleMid(ctx, PX.weave(ctx, [hero, rows[0], rank, rows[1], about, ...rows.slice(2, 4), show, ...rows.slice(4)].filter(Boolean), false), 1, 0).concat([guide, faq]);
  return page(ctx, `${p}-wl`, css, `${nav}\n<main>${body.join('\n')}</main>\n${foot}`, false);
}

// ====================================================================================
// 8) BRUTAL 粗线框撞色风
// ====================================================================================
function brutal(ctx) {
  const p = ctx.prefix, r = ctx.r, sb = sbOf(ctx), m = isManga(ctx), c0 = ctx.cards[0], v = ctx.pro.hero, c = H.PALS[ctx.pro.pal];
  const bg = pick(['#fff7d6', '#f1f7e8', '#fdf0e6', '#eef3ff'], r);
  const css = `body.${p}-br{background:${bg};color:#111;}
.${p}-br .${p}-bx{border:3px solid #111;box-shadow:6px 6px 0 #111;background:#fff;}
.${p}-br .${p}-bxs{border:2px solid #111;box-shadow:3px 3px 0 #111;}
.${p}-br .${p}-tg{border:2px solid #111;font-weight:800;display:inline-block;padding:1px 8px;background:#fff;}
.${p}-br .${p}-btn{border:3px solid #111;box-shadow:4px 4px 0 #111;font-weight:900;transition:transform .15s,box-shadow .15s;}
.${p}-br .${p}-btn:hover{transform:translate(2px,2px);box-shadow:2px 2px 0 #111;}
.${p}-br .${p}-hl{background:linear-gradient(transparent 58%,${c.a}55 58%);}
.${p}-br .${p}-lift{transition:transform .15s;}
.${p}-br .${p}-lift:hover{transform:translate(-2px,-2px);}`;
  const ticker = pickN(ctx.tags.filter(t => t !== sb), 6, r).concat([pick(['每日更新', '持续上新', '今日已更新'], r)]);
  const nav = `<div class="${p}-accbg border-b-[3px] border-black text-xs font-black overflow-hidden whitespace-nowrap py-1.5"><div class="max-w-7xl mx-auto px-4 flex gap-6 overflow-hidden">${ticker.concat(ticker).map(t => `<span>★ ${esc(t)}</span>`).join('')}</div></div>
  <header class="${p}-nav sticky top-0 z-50 bg-white border-b-[3px] border-black"><div class="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center gap-6"><a href="#${p}-top" class="${p}-bt font-black text-xl ${p}-bxs px-3 py-1 bg-white shrink-0">${esc(sb)}</a>
    <nav class="hidden lg:flex gap-5 text-sm font-bold">${ctx.navSections.slice(0, 6).map(x => `<a href="#${p}-${x.id}" class="${p}-nl hover:underline underline-offset-4 decoration-2">${esc(x.label)}</a>`).join('')}</nav>
    <a href="${go(ctx)}" class="ml-auto ${p}-btn ${p}-accbg text-sm px-4 py-1.5 hidden sm:inline-flex">${esc(ctx.btnPrimary)}</a>${H.burger(ctx, 'lg:hidden ml-auto sm:ml-0')}</div>
    ${H.mmenu(ctx, 'lg:hidden border-t-[3px] border-black bg-white font-bold')}</header>`;
  const h1 = `<h1 class="text-3xl sm:text-5xl font-black leading-tight"><span class="${p}-hl">${R.h1t(ctx)}</span></h1>`;
  const btns = `<div class="flex flex-wrap gap-4"><a href="${go(ctx)}" class="${p}-btn ${p}-accbg px-6 py-3 text-sm inline-flex items-center gap-2" aria-label="播放">${H.playSvg(14)}${esc(ctx.btnPrimary)}</a><a href="#${p}-rank" class="${p}-btn bg-white px-6 py-3 text-sm">${esc(ctx.rankName)}</a></div>`;
  const hero = v === 0
    ? `<section id="${p}-top" class="max-w-7xl mx-auto px-4 sm:px-6 py-10 lg:py-14 grid lg:grid-cols-2 gap-10 items-center overflow-hidden"><div class="space-y-6"><span class="${p}-tg -rotate-2">${esc(ctx.eyebrow)}</span>${h1}<p class="text-lg leading-relaxed">${esc(ctx.heroSub)}</p>${btns}</div>
    <div class="relative p-2"><div class="${p}-bx overflow-hidden lg:rotate-2">${og(ctx, sb + '首屏配图', `w-full ${m ? 'aspect-[4/3] object-top' : 'aspect-[4/3]'} object-cover`)}</div><span class="${p}-tg ${p}-tint absolute -bottom-2 left-4 rotate-[-4deg] text-sm">${c0.tag} ${esc(c0.title)}</span></div></section>`
    : `<section id="${p}-top" class="max-w-7xl mx-auto px-4 sm:px-6 py-10"><div class="${p}-bx overflow-hidden"><div class="grid md:grid-cols-[1.3fr_1fr]"><div class="${p}-tint p-6 sm:p-10 space-y-5 border-b-[3px] md:border-b-0 md:border-r-[3px] border-black"><span class="${p}-tg">${esc(ctx.eyebrow)}</span>${h1}<p class="leading-relaxed">${esc(ctx.heroSub)}</p>${btns}</div>${og(ctx, sb + '首屏配图', 'w-full h-full min-h-[260px] object-cover')}</div>
    <div class="grid grid-cols-2 md:grid-cols-4 border-t-[3px] border-black divide-x-[3px] divide-black">${ctx.statData.map(d => `<div class="p-4 text-center bg-white"><p class="text-2xl font-black">${esc(d[0])}</p><p class="text-xs font-bold mt-1">${esc(d[1])}</p></div>`).join('')}</div></div></section>`;
  const head = (title, lead, id) => `<div class="flex flex-col sm:flex-row sm:items-end justify-between gap-3 mb-7"><div><h2 class="${p}-title text-2xl sm:text-4xl font-black"><span class="${p}-hl">${esc(title)}</span></h2>${lead ? `<p class="text-sm mt-2 max-w-3xl font-medium opacity-75">${esc(lead)}</p>` : ''}</div>${id ? `<a href="#${p}-rank" class="${p}-btn bg-white text-xs px-4 py-1.5 self-start sm:self-auto">${more(ctx)} →</a>` : ''}</div>`;
  const sec = (id, inner, w) => `<section id="${p}-${id}"><div class="${w || 'max-w-7xl'} mx-auto px-4 sm:px-6">${inner}</div></section>`;
  const tints = [p + '-tint', 'bg-white', p + '-soft3', 'bg-white'];
  const rowB = (row, i) => sec(row.id, head(row.name, row.lead, 1) + (i % 2 === 0
    ? `<div class="grid grid-cols-2 ${m ? 'md:grid-cols-5' : 'md:grid-cols-4'} gap-5">${row.cards.slice(0, m ? 5 : 4).map((x, k) => `<a href="${go(ctx)}" class="${p}-bx ${p}-lift block overflow-hidden"><div class="border-b-[3px] border-black">${wide(ctx, x)}</div><div class="p-3 ${tints[k % 4]}"><p class="font-black text-sm truncate">${esc(x.title)}</p><p class="text-xs font-bold mt-1">${esc(x.status)} · ${x.tag}</p></div></a>`).join('')}</div>`
    : `<div class="grid md:grid-cols-3 gap-6">${row.cards.slice(0, 3).map((x, k) => `<a href="${go(ctx)}" class="${p}-bx ${p}-lift block p-4 ${k === 1 ? 'md:-rotate-1' : 'md:rotate-1'}"><div class="${p}-bxs overflow-hidden">${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', `w-full ${m ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}</div><span class="${p}-tg ${p}-tint text-xs mt-4">${esc(x.genre || x.status)}</span><h3 class="font-black text-lg mt-2">${esc(x.title)}</h3><p class="text-sm mt-1.5 leading-relaxed">${esc(x.blurb)}</p></a>`).join('')}</div>`));
  const rank = sec('rank', `<div class="grid lg:grid-cols-2 gap-8"><div class="${p}-bx p-6">${head(ctx.secTitles.rank, null)}<ol>${ctx.rankItems.slice(0, 7).map((x, i) => `<li class="flex items-center gap-4 py-2.5 border-b-2 border-black last:border-0"><span class="w-9 h-9 shrink-0 ${p}-bxs ${i < 3 ? p + '-accbg' : 'bg-white'} flex items-center justify-center font-black">${i + 1}</span><span class="flex-1 font-bold truncate">${esc(x.title)}</span><span class="font-black text-sm">${x.tag}</span></li>`).join('')}</ol></div>
    <div id="${p}-reviews">${head(ctx.secTitles.reviews, esc(ctx.revNote))}<div class="space-y-5">${ctx.reviews.slice(0, 3).map((x, i) => `<div class="${p}-bx p-5 ${i % 2 ? p + '-tint ml-6' : 'mr-6'}"><p class="leading-relaxed font-medium">${esc(x.body)}</p><p class="text-xs font-black mt-3">— ${esc(x.name)} · ${x.date}</p></div>`).join('')}</div></div></div>`);
  const about = sec('about', `<div class="${p}-bx grid md:grid-cols-[1.5fr_1fr] overflow-hidden"><div class="p-6 sm:p-10">${head(aboutT(ctx, sb), null)}<div class="space-y-4 leading-relaxed">${CR.aboutText(ctx).map(x => `<p>${esc(x)}</p>`).join('')}</div></div><div class="border-t-[3px] md:border-t-0 md:border-l-[3px] border-black min-h-[240px] relative">${imed(ctx, 'featured', sb + '介绍配图', 'absolute inset-0 w-full h-full object-cover')}</div></div>`);
  const show = sec('showcase', head(showT(ctx, sb), null) + `<div class="grid sm:grid-cols-2 gap-6">${CR.showcaseItems(ctx).map((x, i) => `<div class="${p}-bx flex overflow-hidden ${i % 2 ? p + '-tint' : ''}"><div class="w-32 sm:w-40 shrink-0 border-r-[3px] border-black">${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', 'w-full h-full object-cover')}</div><div class="p-5"><h3 class="font-black text-lg">${esc(x.title)}</h3><p class="text-sm mt-2 leading-relaxed">${esc(x.txt)}</p></div></div>`).join('')}</div>`);
  const guide = sec('guide', head(guideT(ctx), null) + `<ol class="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">${CR.guideSteps(ctx).map((s, i) => `<li class="${p}-bx p-6 ${i % 2 ? p + '-soft3' : ''}"><p class="text-5xl font-black ${p}-acc leading-none">${i + 1}</p><h3 class="font-black text-lg mt-3">${esc(s[0])}</h3><p class="text-sm mt-2 leading-relaxed">${esc(s[1])}</p></li>`).join('')}</ol>`);
  const faq = sec('faq', head(faqT(ctx), null) + `<div class="space-y-4">${ctx.faqs.map(([q, a], i) => `<details class="${p}-bx px-5 py-4" ${i === 0 ? 'open' : ''}><summary class="font-black flex justify-between gap-4">${esc(q)}<span>＋</span></summary><p class="text-sm mt-3 leading-relaxed">${esc(a)}</p></details>`).join('')}</div>`, 'max-w-4xl');
  const foot = `<footer class="mt-8 bg-[#111] text-white border-t-[3px] border-black"><div class="max-w-7xl mx-auto px-4 sm:px-6 py-12 grid md:grid-cols-4 gap-8 text-sm">
    <div class="md:col-span-2"><p class="inline-block ${p}-accbg text-xl font-black px-3 py-1">${esc(sb)}</p><p class="mt-4 leading-relaxed opacity-75 max-w-md">${esc(ctx.footDesc)}</p></div>
    <div><p class="font-black mb-3">${pick(['分类', '栏目'], r)}</p>${ctx.dimRows.slice(0, 5).map(d => `<a href="#${p}-${d.id}" class="block py-1 opacity-75 hover:opacity-100">${esc(d.name)}</a>`).join('')}</div>
    <div><p class="font-black mb-3">${pick(['帮助', '关于'], r)}</p><a href="#${p}-guide" class="block py-1 opacity-75">使用指南</a><a href="#${p}-faq" class="block py-1 opacity-75">常见问题</a><a href="#${p}-reviews" class="block py-1 opacity-75">用户评价</a></div></div>
    <p class="max-w-7xl mx-auto px-4 sm:px-6 pb-8 text-xs opacity-60">© ${yr(ctx)} ${esc(sbWeb(ctx.kwFull || sb))} · ${esc(ctx.footNote)}</p></footer>`;
  const rows = PX.mixRows(ctx, ctx.dimRows, rowB, false);
  const body = PX.shuffleMid(ctx, PX.weave(ctx, [hero, rows[0], about, rows[1], rows[2], rank, ...rows.slice(3, 5), show, ...rows.slice(5)].filter(Boolean), false), 1, 0).concat([guide, faq]);
  return page(ctx, `${p}-br`, css, `${nav}\n<main>${body.join('\n')}</main>\n${foot}`, false);
}

// ====================================================================================
// 9) TVGUIDE 电视节目单风
// ====================================================================================
function tvguide(ctx) {
  const p = ctx.prefix, r = ctx.r, sb = sbOf(ctx), m = isManga(ctx), c0 = ctx.cards[0], v = ctx.pro.hero;
  const css = `body.${p}-tv{background:#eef1f6;color:#0f172a;}
.${p}-tv .${p}-pan{background:#fff;border:1px solid #dde3ec;border-radius:12px;}
.${p}-tv .${p}-band{background:#0f1b33;color:#cbd5e1;}
.${p}-tv .${p}-tm{font-variant-numeric:tabular-nums;font-weight:800;}
.${p}-tv .${p}-rw:hover{background:#f6f8fb;}`;
  const times = pick([['08:00', '09:30', '11:00', '13:30', '15:00', '17:30', '19:00', '20:30'], ['07:30', '09:00', '10:30', '12:00', '14:30', '16:00', '18:30', '21:00'], ['08:30', '10:00', '12:30', '14:00', '15:30', '18:00', '19:30', '21:30']], r);
  const nav = `<header class="${p}-nav sticky top-0 z-50 ${p}-band"><div class="max-w-7xl mx-auto px-4 sm:px-6 h-14 flex items-center gap-4"><a href="#${p}-top" class="${p}-bt text-white font-black text-lg shrink-0 flex items-center gap-2"><span class="${p}-accbg text-[10px] font-black px-1.5 py-0.5 rounded">${esc(pick(['TV', 'HD', 'ON'], r))}</span>${esc(sb)}</a>
    <span class="hidden md:inline text-xs opacity-70">12月14日 · ${esc(pick(['今日节目单已更新', '今日排期已出', '今日更新已上线'], r))}</span>${H.burger(ctx, 'lg:hidden ml-auto text-white')}<a href="${go(ctx)}" class="ml-auto hidden lg:inline-flex ${p}-accbg text-sm font-bold px-4 py-1.5 rounded">${esc(ctx.btnPrimary)}</a></div>
    <nav class="border-t border-white/10"><div class="max-w-7xl mx-auto px-4 sm:px-6 flex gap-1 overflow-x-auto text-sm">${ctx.navSections.map((x, i) => `<a href="#${p}-${x.id}" class="${p}-nl shrink-0 px-3 py-2.5 border-b-2 ${i === 0 ? p + '-bdA text-white font-bold' : 'border-transparent hover:text-white'}">${esc(x.label)}</a>`).join('')}</div></nav>
    ${H.mmenu(ctx, 'lg:hidden bg-[#0f1b33] border-t border-white/10')}</header>`;
  const h1 = `<h1 class="text-2xl sm:text-4xl font-black leading-tight">${R.h1t(ctx)}</h1>`;
  const prog = n => `<div class="h-1.5 rounded-full bg-slate-200 overflow-hidden"><div class="h-full ${p}-accbg" style="width:${n}%"></div></div>`;
  const upNext = `<div class="${p}-pan p-5"><p class="text-xs font-black ${p}-acc mb-3">${esc(pick(['接下来', '稍后播出', '今日排期'], r))}</p><ol class="divide-y divide-slate-100">${ctx.cards.slice(1, 6).map((x, i) => `<li class="py-2.5 flex gap-3 items-center"><span class="${p}-tm text-sm w-12 shrink-0 text-slate-500">${times[i + 2]}</span>${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', `w-14 shrink-0 rounded ${m ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}<div class="min-w-0"><p class="text-sm font-bold truncate">${esc(x.title)}</p><p class="text-xs text-slate-500">${esc(x.genre || '')} · ${esc(x.status)}</p></div></li>`).join('')}</ol></div>`;
  const live = `<span class="inline-flex items-center gap-1.5 text-xs font-black ${p}-acc"><span class="w-2 h-2 rounded-full ${p}-accbg animate-pulse"></span>${esc(pick(['正在播出', '正在热播', '当前推荐'], r))}</span>`;
  const btns = `<div class="flex flex-wrap gap-3"><a href="${go(ctx)}" class="${p}-accbg font-bold px-5 py-2.5 rounded-lg text-sm inline-flex items-center gap-2" aria-label="播放">${H.playSvg(14)}${esc(ctx.btnPrimary)}</a><a href="#${p}-rank" class="bg-slate-100 font-bold px-5 py-2.5 rounded-lg text-sm">${esc(ctx.rankName)}</a></div>`;
  const hero = v === 0
    ? `<section id="${p}-top" class="max-w-7xl mx-auto px-4 sm:px-6 py-6 grid lg:grid-cols-[1.7fr_1fr] gap-5"><div class="${p}-pan overflow-hidden"><a href="${go(ctx)}" class="block relative">${og(ctx, sb + '正在播出', `w-full ${m ? 'aspect-[16/9] object-top' : 'aspect-[16/9]'} object-cover`)}<span class="absolute inset-0 flex items-center justify-center"><span class="w-16 h-16 rounded-full bg-black/55 text-white flex items-center justify-center">${H.playSvg(28)}</span></span></a>
    <div class="p-5 sm:p-7 space-y-4">${live}${h1}<div class="flex items-center gap-3 text-xs text-slate-500"><span class="${p}-tm">${times[1]}</span><div class="flex-1">${prog(Math.round(35 + r() * 40))}</div><span class="${p}-tm">${times[2]}</span></div><p class="text-slate-600 leading-relaxed">${esc(ctx.heroSub)}</p>${btns}</div></div>${upNext}</section>`
    : `<section id="${p}-top" class="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-5"><div class="${p}-pan p-6 sm:p-8 grid md:grid-cols-[auto_1fr] gap-6 items-center"><a href="${go(ctx)}" class="block w-40 sm:w-48 rounded-lg overflow-hidden mx-auto">${og(ctx, sb + '封面', 'w-full aspect-[3/4] object-cover')}</a><div class="space-y-4">${live}${h1}<p class="text-slate-600 leading-relaxed">${esc(ctx.heroSub)}</p>${btns}</div></div>
    <div class="grid md:grid-cols-4 gap-3">${ctx.statData.map((d, i) => `<div class="${p}-pan px-5 py-4"><p class="text-xs text-slate-500">${esc(d[1])}</p><p class="text-2xl font-black mt-1">${esc(d[0])}</p><div class="mt-2">${prog([82, 64, 91, 57][i % 4])}</div></div>`).join('')}</div></section>`;
  const head = (title, lead, chip) => `<div class="flex flex-wrap items-end justify-between gap-2 mb-4"><div><h2 class="${p}-title text-xl sm:text-2xl font-black flex items-center gap-2">${chip ? `<span class="${p}-accbg text-[10px] font-black px-1.5 py-0.5 rounded">${esc(chip)}</span>` : ''}${esc(title)}</h2>${lead ? `<p class="text-sm text-slate-500 mt-1 max-w-3xl">${esc(lead)}</p>` : ''}</div></div>`;
  const sec = (id, inner, w) => `<section id="${p}-${id}"><div class="${w || 'max-w-7xl'} mx-auto px-4 sm:px-6">${inner}</div></section>`;
  const rowT = (row, i) => sec(row.id, head(row.name, row.lead, 'CH' + String(i + 1).padStart(2, '0')) + (i % 2 === 0
    ? `<div class="${p}-pan divide-y divide-slate-100">${row.cards.slice(0, 5).map((x, k) => `<a href="${go(ctx)}" class="${p}-rw flex items-center gap-4 px-4 py-3"><span class="${p}-tm text-sm w-12 shrink-0 ${k === 0 ? p + '-acc' : 'text-slate-500'}">${times[(k + i) % times.length]}</span>${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', `w-20 sm:w-28 shrink-0 rounded-md ${m ? 'aspect-[3/4]' : 'aspect-[16/10]'} object-cover`)}<div class="flex-1 min-w-0"><p class="font-bold truncate">${esc(x.title)}</p><p class="text-xs text-slate-500 mt-0.5 line-clamp-1">${esc(x.blurb)}</p></div><span class="hidden sm:inline text-xs bg-slate-100 rounded px-2 py-1 shrink-0">${esc(x.genre || '')}</span><span class="text-xs ${p}-acc font-bold shrink-0">${esc(x.status)}</span></a>`).join('')}</div>`
    : `<div class="grid grid-cols-2 ${m ? 'md:grid-cols-5' : 'md:grid-cols-4'} gap-4">${row.cards.slice(0, m ? 5 : 4).map((x, k) => `<a href="${go(ctx)}" class="${p}-pan overflow-hidden block"><div class="relative">${wide(ctx, x)}<span class="absolute top-2 left-2 ${p}-tm text-[11px] bg-black/65 text-white px-1.5 py-0.5 rounded">${times[(k + 3) % times.length]}</span></div><div class="p-3"><p class="text-sm font-bold truncate">${esc(x.title)}</p><p class="text-xs text-slate-500 mt-1">${esc(x.status)} · ${x.tag}</p></div></a>`).join('')}</div>`));
  const rank = sec('rank', `<div class="grid lg:grid-cols-[1.2fr_1fr] gap-5"><div class="${p}-pan p-5 sm:p-6">${head(ctx.secTitles.rank, null, 'TOP')}<ol class="space-y-3">${ctx.rankItems.slice(0, 8).map((x, i) => `<li class="grid grid-cols-[24px_1fr_auto] gap-3 items-center"><span class="font-black text-sm ${i < 3 ? p + '-acc' : 'text-slate-400'}">${i + 1}</span><div class="min-w-0"><p class="text-sm font-semibold truncate">${esc(x.title)}</p><div class="mt-1">${prog(Math.round(Number(x.score) * 10))}</div></div><span class="${p}-tm text-sm">${x.score}</span></li>`).join('')}</ol></div>
    <div id="${p}-reviews" class="${p}-pan p-5 sm:p-6">${head(ctx.secTitles.reviews, esc(ctx.revNote))}<div class="divide-y divide-slate-100">${ctx.reviews.slice(0, 4).map(x => `<div class="py-3"><div class="flex justify-between text-xs text-slate-500"><span class="font-bold text-slate-700">${esc(x.name)}</span><span>${x.date}</span></div><p class="text-sm text-slate-600 mt-1.5 leading-relaxed">${esc(x.body)}</p></div>`).join('')}</div></div></div>`);
  const about = sec('about', `<div class="${p}-pan overflow-hidden grid md:grid-cols-[1fr_1.6fr]"><div class="relative min-h-[220px]">${imed(ctx, 'featured', sb + '介绍配图', 'absolute inset-0 w-full h-full object-cover')}</div><div class="p-6 sm:p-8">${head(aboutT(ctx, sb), null)}<div class="space-y-3 text-sm text-slate-600 leading-relaxed">${CR.aboutText(ctx).map(x => `<p>${esc(x)}</p>`).join('')}</div></div></div>`);
  const show = sec('showcase', head(showT(ctx, sb), null) + `<div class="grid md:grid-cols-2 gap-4">${CR.showcaseItems(ctx).map((x, i) => `<div class="${p}-pan p-4 flex gap-4 items-start"><span class="${p}-accbg text-xs font-black px-2 py-1 rounded shrink-0">CH${i + 1}</span><div class="flex-1"><h3 class="font-bold">${esc(x.title)}</h3><p class="text-sm text-slate-600 mt-1.5 leading-relaxed">${esc(x.txt)}</p></div>${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', `w-24 shrink-0 rounded-md ${m ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}</div>`).join('')}</div>`);
  const guide = sec('guide', `<div class="${p}-pan p-6 sm:p-8">${head(guideT(ctx), null)}<ol class="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">${CR.guideSteps(ctx).map((s, i) => `<li class="border-t-4 ${i === 0 ? p + '-bdA' : 'border-slate-200'} pt-4"><p class="text-xs font-black text-slate-400">STEP ${i + 1}</p><h3 class="font-bold mt-1">${esc(s[0])}</h3><p class="text-sm text-slate-600 mt-2 leading-relaxed">${esc(s[1])}</p></li>`).join('')}</ol></div>`);
  const faq = sec('faq', `<div class="${p}-pan p-6 sm:p-8">${head(faqT(ctx), null)}<div class="divide-y divide-slate-100">${ctx.faqs.map(([q, a], i) => `<details class="py-3" ${i === 0 ? 'open' : ''}><summary class="font-semibold flex justify-between gap-4">${esc(q)}<span class="text-slate-400">▾</span></summary><p class="text-sm text-slate-600 mt-2 leading-relaxed">${esc(a)}</p></details>`).join('')}</div></div>`, 'max-w-5xl');
  const foot = `<footer class="${p}-band mt-8 py-10 text-sm"><div class="max-w-7xl mx-auto px-4 sm:px-6 grid md:grid-cols-4 gap-8"><div class="md:col-span-2"><p class="text-white text-lg font-black">${esc(sb)}</p><p class="mt-3 opacity-75 leading-relaxed max-w-md">${esc(ctx.footDesc)}</p></div>
    <div><p class="text-white font-bold mb-3">${pick(['频道', '分类'], r)}</p>${ctx.dimRows.slice(0, 5).map(d => `<a href="#${p}-${d.id}" class="block py-1 opacity-75 hover:opacity-100">${esc(d.name)}</a>`).join('')}</div>
    <div><p class="text-white font-bold mb-3">${pick(['服务', '帮助'], r)}</p><a href="#${p}-guide" class="block py-1 opacity-75">使用指南</a><a href="#${p}-faq" class="block py-1 opacity-75">常见问题</a><a href="#${p}-about" class="block py-1 opacity-75">关于本站</a></div></div>
    <p class="max-w-7xl mx-auto px-4 sm:px-6 mt-8 pt-4 border-t border-white/10 text-xs opacity-60">© ${yr(ctx)} ${esc(sbWeb(ctx.kwFull || sb))} · ${esc(ctx.footNote)}</p></footer>`;
  const rows = PX.mixRows(ctx, ctx.dimRows, rowT, false);
  const body = PX.shuffleMid(ctx, PX.weave(ctx, [hero, rows[0], rows[1], rank, rows[2], about, ...rows.slice(3, 5), show, ...rows.slice(5)].filter(Boolean), false), 1, 0).concat([guide, faq]);
  return page(ctx, `${p}-tv`, css, `${nav}\n<main>${body.join('\n')}</main>\n${foot}`, false);
}

// ====================================================================================
// 10) MONO 极简留白风
// ====================================================================================
function mono(ctx) {
  const p = ctx.prefix, r = ctx.r, sb = sbOf(ctx), m = isManga(ctx), c0 = ctx.cards[0], v = ctx.pro.hero;
  const css = `body.${p}-mn{background:#ffffff;color:#111;}
.${p}-mn .${p}-thin{font-weight:300;}
.${p}-mn main{counter-reset:mnx;}
.${p}-mn .${p}-idx::before{counter-increment:mnx;content:counter(mnx,decimal-leading-zero);}
.${p}-mn .${p}-idx{font-size:56px;line-height:1;font-weight:200;color:#c4c4c4;font-variant-numeric:tabular-nums;}
.${p}-mn a.${p}-u:hover .${p}-ut{text-decoration:underline;text-underline-offset:4px;}
.${p}-mn main img{filter:saturate(.92);}`;
  let n = 0;
  const nav = `<header class="${p}-nav sticky top-0 z-50 bg-white/95 backdrop-blur border-b border-black"><div class="max-w-[1360px] mx-auto px-4 sm:px-8 h-14 flex items-center gap-6"><a href="#${p}-top" class="${p}-bt font-black tracking-tight text-lg shrink-0">${esc(sb)}<span class="${p}-acc">.</span></a>
    <nav class="hidden lg:flex ml-auto gap-6 text-sm">${ctx.navSections.slice(0, 6).map(x => `<a href="#${p}-${x.id}" class="${p}-nl hover:underline underline-offset-4">${esc(x.label)}</a>`).join('<span class="text-zinc-300">/</span>')}</nav>${H.burger(ctx, 'lg:hidden ml-auto')}</div>
    ${H.mmenu(ctx, 'lg:hidden border-t border-black bg-white')}</header>`;
  const h1 = `<h1 class="text-3xl sm:text-5xl lg:text-6xl font-black leading-[1.1] tracking-tight">${R.h1t(ctx)}</h1>`;
  const btn = `<a href="${go(ctx)}" class="inline-flex items-center gap-3 bg-black text-white text-sm font-bold px-6 py-3" aria-label="播放">${H.playSvg(14)}${esc(ctx.btnPrimary)}</a><a href="#${p}-rank" class="inline-flex items-center text-sm font-bold px-2 py-3 underline underline-offset-4">${esc(ctx.rankName)}</a>`;
  const hero = v === 0
    ? `<section id="${p}-top" class="max-w-[1360px] mx-auto px-4 sm:px-8 pt-12 sm:pt-20"><p class="text-xs tracking-[.3em] ${p}-acc mb-6">${esc(ctx.eyebrow)}</p><div class="max-w-5xl">${h1}</div><div class="grid md:grid-cols-[1fr_auto] gap-6 items-end mt-8 pb-10 border-b border-black"><p class="${p}-thin text-lg text-zinc-600 max-w-2xl leading-relaxed">${esc(ctx.heroSub)}</p><div class="flex flex-wrap gap-2">${btn}</div></div>
    <a href="${go(ctx)}" class="block mt-10">${og(ctx, sb + '首屏配图', `w-full ${m ? 'aspect-[16/9] object-top' : 'aspect-[16/9] lg:aspect-[21/9]'} object-cover`)}</a><p class="text-xs text-zinc-500 mt-3 flex justify-between"><span>${esc(c0.title)}</span><span>${esc(c0.genre || '')} · ${c0.tag}</span></p></section>`
    : `<section id="${p}-top" class="max-w-[1360px] mx-auto px-4 sm:px-8 pt-12 sm:pt-16 grid lg:grid-cols-[220px_1fr] gap-8 lg:gap-16"><dl class="text-sm space-y-4 lg:pt-3 order-2 lg:order-1 border-t lg:border-t-0 border-black pt-6">${ctx.statData.map(d => `<div><dt class="text-xs text-zinc-500">${esc(d[1])}</dt><dd class="text-2xl font-black mt-0.5">${esc(d[0])}</dd></div>`).join('')}</dl>
    <div class="order-1 lg:order-2"><p class="text-xs tracking-[.3em] ${p}-acc mb-6">${esc(ctx.eyebrow)}</p>${h1}<p class="${p}-thin text-lg text-zinc-600 max-w-2xl leading-relaxed mt-6">${esc(ctx.heroSub)}</p><div class="flex flex-wrap gap-2 mt-6">${btn}</div>
    <div class="grid grid-cols-3 gap-2 sm:gap-4 mt-10"><a href="${go(ctx)}" class="block">${og(ctx, sb + '首屏配图', 'w-full aspect-[3/4] object-cover')}</a>${ctx.cards.slice(1, 3).map(x => `<a href="${go(ctx)}" class="block">${poster(ctx, x)}</a>`).join('')}</div></div></section>`;
  const sec = (id, title, lead, inner) => { n++; return `<section id="${p}-${id}"><div class="max-w-[1360px] mx-auto px-4 sm:px-8 grid lg:grid-cols-[260px_1fr] gap-6 lg:gap-16 border-t border-black pt-8"><div><div class="lg:sticky lg:top-24"><p class="${p}-idx"></p><h2 class="${p}-title text-2xl font-black mt-3 leading-snug">${esc(title)}</h2>${lead ? `<p class="text-sm text-zinc-500 mt-3 leading-relaxed">${esc(lead)}</p>` : ''}</div></div><div class="min-w-0">${inner}</div></div></section>`; };
  const rowM = (row, i) => sec(row.id, row.name, row.lead, i % 2 === 0
    ? `<div class="grid grid-cols-2 ${m ? 'md:grid-cols-4' : 'md:grid-cols-3'} gap-x-4 gap-y-8">${row.cards.slice(0, m ? 8 : 6).map(x => `<a href="${go(ctx)}" class="${p}-u block">${wide(ctx, x)}<p class="${p}-ut font-bold mt-3 text-sm">${esc(x.title)}</p><p class="text-xs text-zinc-500 mt-1">${esc(x.genre || '')} — ${esc(x.status)}</p></a>`).join('')}</div>`
    : `<ol>${row.cards.slice(0, 6).map((x, k) => `<li><a href="${go(ctx)}" class="${p}-u grid grid-cols-[40px_1fr_auto] sm:grid-cols-[48px_1fr_120px] gap-4 items-center py-4 border-b border-zinc-200"><span class="text-sm text-zinc-400">${String(k + 1).padStart(2, '0')}</span><div class="min-w-0"><p class="${p}-ut font-bold truncate">${esc(x.title)}</p><p class="text-xs text-zinc-500 mt-1 truncate">${esc(x.blurb)}</p></div>${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', `w-16 sm:w-full ${m ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}</a></li>`).join('')}</ol>`);
  const rows = PX.mixRows(ctx, ctx.dimRows, rowM, false).map(h => h.includes('lg:grid-cols-[260px_1fr]') ? h : h); // listRow 保持原样
  const rank = sec('rank', ctx.secTitles.rank, null, `<div class="grid lg:grid-cols-2 gap-10"><ol>${ctx.rankItems.slice(0, 8).map((x, i) => `<li class="flex items-baseline gap-5 py-3 border-b border-zinc-200"><span class="text-3xl font-extralight w-10 ${i < 3 ? p + '-acc' : 'text-zinc-300'}">${i + 1}</span><span class="flex-1 font-semibold">${esc(x.title)}</span><span class="text-sm text-zinc-500">${x.score}</span></li>`).join('')}</ol>
    <div id="${p}-reviews"><p class="text-xs tracking-[.3em] text-zinc-500">${esc(ctx.revNote)}</p><blockquote class="mt-4 text-xl sm:text-2xl ${p}-thin leading-relaxed">“${esc(ctx.reviews[0].body)}”</blockquote><p class="text-sm text-zinc-500 mt-3">— ${esc(ctx.reviews[0].name)}</p><div class="mt-8 space-y-5">${ctx.reviews.slice(1, 4).map(x => `<div class="border-l-2 ${p}-bdA pl-4"><p class="text-sm text-zinc-700 leading-relaxed">${esc(x.body)}</p><p class="text-xs text-zinc-400 mt-1">${esc(x.name)} · ${x.date}</p></div>`).join('')}</div></div></div>`);
  const about = sec('about', aboutT(ctx, sb), null, `<div class="grid md:grid-cols-[1.3fr_1fr] gap-10"><div class="space-y-5 text-lg ${p}-thin leading-relaxed text-zinc-700">${CR.aboutText(ctx).map(x => `<p>${esc(x)}</p>`).join('')}</div>${imed(ctx, 'featured', sb + '介绍配图', `w-full ${m ? 'aspect-[3/4]' : 'aspect-[4/5]'} object-cover`)}</div>`);
  const show = sec('showcase', showT(ctx, sb), null, `<div class="grid sm:grid-cols-2 gap-x-10 gap-y-12">${CR.showcaseItems(ctx).map((x, i) => `<div>${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', `w-full ${m ? 'aspect-[3/4]' : 'aspect-[3/2]'} object-cover`)}<p class="text-xs text-zinc-400 mt-4">0${i + 1}</p><h3 class="text-xl font-black mt-1">${esc(x.title)}</h3><p class="text-sm text-zinc-600 mt-2 leading-relaxed">${esc(x.txt)}</p></div>`).join('')}</div>`);
  const guide = sec('guide', guideT(ctx), null, `<ol class="divide-y divide-zinc-200 border-y border-zinc-200">${CR.guideSteps(ctx).map((s, i) => `<li class="grid sm:grid-cols-[60px_200px_1fr] gap-2 sm:gap-6 py-5"><span class="text-sm ${p}-acc font-bold">0${i + 1}</span><h3 class="font-black">${esc(s[0])}</h3><p class="text-sm text-zinc-600 leading-relaxed">${esc(s[1])}</p></li>`).join('')}</ol>`);
  const faq = sec('faq', faqT(ctx), null, `<dl>${ctx.faqs.map(([q, a]) => `<div class="py-5 border-b border-zinc-200"><dt class="font-black">${esc(q)}</dt><dd class="text-sm text-zinc-600 mt-2 leading-relaxed max-w-3xl">${esc(a)}</dd></div>`).join('')}</dl>`);
  const foot = `<footer class="mt-16 border-t border-black"><div class="max-w-[1360px] mx-auto px-4 sm:px-8 py-10 grid md:grid-cols-[1fr_auto] gap-6 text-sm"><div><p class="font-black text-lg">${esc(sb)}<span class="${p}-acc">.</span></p><p class="text-zinc-500 mt-2 max-w-lg leading-relaxed">${esc(ctx.footDesc)}</p></div>
    <div class="flex flex-wrap gap-x-6 gap-y-2 md:justify-end">${ctx.dimRows.slice(0, 4).map(d => `<a href="#${p}-${d.id}" class="hover:underline">${esc(d.name)}</a>`).join('')}<a href="#${p}-faq" class="hover:underline">常见问题</a><a href="#${p}-guide" class="hover:underline">使用指南</a></div>
    <p class="md:col-span-2 text-xs text-zinc-400 pt-6 border-t border-zinc-200">© ${yr(ctx)} ${esc(sbWeb(ctx.kwFull || sb))} · ${esc(ctx.footNote)}</p></div></footer>`;
  const body = PX.shuffleMid(ctx, PX.weave(ctx, [hero, rows[0], rows[1], about, rows[2], rank, ...rows.slice(3, 5), show, ...rows.slice(5)].filter(Boolean), false), 1, 0).concat([guide, faq]);
  return page(ctx, `${p}-mn`, css, `${nav}\n<main>${body.join('\n')}</main>\n${foot}`, false);
}

module.exports = { neon, wall, brutal, tvguide, mono, FAMS: ['neon', 'wall', 'brutal', 'tvguide', 'mono'] };
