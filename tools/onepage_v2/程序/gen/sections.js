// 板块渲染器 —— 每个 section 一个函数;hero/rank/stats/faq 带版式分支。
'use strict';
const C = require('./config');
const P = require('./pools');
const R = require('./render');
const pick = C.pick, pickN = C.pickN, esc = R.esc, imed = R.imed;
const G = require('./textgrammar');
const SP = require('./shellparts');

// 标准区块头
function head2(ctx, eyebrow, title, sub, lead) {
  const p = ctx.prefix;
  const shellHead = SP.head(ctx, title, lead || sub, null); if (shellHead) return shellHead; // 外壳自己的版块标题样式
  return `<div class="flex items-end justify-between mb-9 flex-wrap gap-4">
      <div class="max-w-2xl">
        <p class="${p}-eyebrow text-xs font-semibold mb-3">${esc(eyebrow)}</p>
        <h2 class="${p}-title text-2xl md:text-4xl font-extrabold text-gray-900">${esc(title)}</h2>${lead ? `\n        <p class="text-gray-500 text-sm mt-3 leading-relaxed">${esc(lead)}</p>` : ''}
      </div>${sub ? `\n      <p class="text-gray-500 text-sm hidden sm:block">${esc(sub)}</p>` : ''}
    </div>`;
}
// 卡片元信息行:题材标签 + 话数 + 状态 + 评分
function metaRow(ctx, it, compact) {
  const p = ctx.prefix;
  if (!it.genre) return '';
  return `<div class="flex items-center gap-2 flex-wrap ${compact ? 'mt-1.5' : 'mt-2.5'} text-xs">
          <span class="${p}-tag px-2 py-0.5 rounded-full">${esc(it.genre)}</span>
          <span class="text-gray-400">${esc(it.count)}</span>
          <span class="text-gray-400">· ${esc(it.status)}</span>
          <span class="ml-auto text-accent font-semibold">${it.tag}</span>
        </div>`;
}
function cardHTML(ctx, it, slot, alt, variant) {
  const p = ctx.prefix;
  const cv = variant || ctx.cardVariant;
  const aspect = ctx.img === 'manga' ? 'aspect-[3/4]' : 'aspect-[16/10]';
  if (cv === 'textlist') {
    return `<article class="${p}-card bg-white border border-gray-100 shadow-lg p-5 flex gap-4 items-start">
        <span class="${p}-grad text-white w-9 h-9 ${p}-rad flex items-center justify-center shrink-0 font-bold">${esc((it.genre || it.title || '·')[0])}</span>
        <div class="min-w-0 flex-1"><h3 class="font-semibold text-gray-900 mb-1">${esc(it.title)}</h3><p class="text-gray-600 text-sm leading-relaxed">${esc(it.blurb)}</p>${metaRow(ctx, it, true)}</div>
      </article>`;
  }
  if (cv === 'landscape') {
    return `<article class="${p}-card bg-white overflow-hidden border border-gray-100 shadow-lg flex">
        <div class="${p}-iw w-2/5 shrink-0">${imed(ctx, slot, alt, 'w-full h-full object-cover')}</div>
        <div class="p-5 min-w-0 flex-1"><h3 class="font-semibold text-gray-900 mb-2">${esc(it.title)}</h3><p class="text-gray-600 text-sm leading-relaxed">${esc(it.blurb)}</p>${metaRow(ctx, it)}</div>
      </article>`;
  }
  return `<article class="${p}-card bg-white overflow-hidden border border-gray-100 shadow-lg">
        <div class="${p}-iw relative">${imed(ctx, slot, alt, `w-full ${aspect} object-cover`)}<span class="absolute top-2 right-2 bg-black/55 text-white text-xs px-2 py-0.5 rounded-full">${esc(it.status)}</span></div>
        <div class="p-6"><h3 class="font-semibold text-gray-900 mb-2">${esc(it.title)}</h3><p class="text-gray-600 text-sm leading-relaxed">${esc(it.blurb)}</p>${metaRow(ctx, it)}</div>
      </article>`;
}
function wrap(ctx, id, extra, inner) {
  return `<section id="${ctx.prefix}-${id}" class="${ctx.style.pad} ${extra || ''}">
  <div class="max-w-[1280px] mx-auto px-5">
    ${inner}
  </div>
</section>`;
}

// ---------- hero ----------
function heroStats(ctx) {
  return `<div class="flex gap-8 mt-9 flex-wrap">${ctx.statData.slice(0, 3).map(d => `<div><div class="text-2xl md:text-3xl font-black text-white">${d[0]}</div><div class="text-white/70 text-xs mt-1">${esc(d[1])}</div></div>`).join('')}</div>`;
}
// 播放器外观(海报+▶+选集+进度条;不嵌真视频,▶滚到片库)。vertical=短剧竖屏手机框
function playerCard(ctx, vertical) {
  const p = ctx.prefix;
  const ep = ctx.cards[0] || { title: ctx.keyword, status: '更新中', tag: '精选', score: '精选' };
  const r = ctx.r, pad = n => String(n).padStart(2, '0');
  const totMin = 18 + Math.floor(r() * 110), curSec = Math.floor(r() * (totMin * 60));
  const fmt = s => pad(Math.floor(s / 60)) + ':' + pad(s % 60);
  const curT = fmt(curSec), totT = fmt(totMin * 60), pct = Math.max(6, Math.floor(curSec / (totMin * 60) * 100));
  const epStart = r() > 0.5 ? 1 : 1 + Math.floor(r() * 40), epN = (vertical ? 8 : 9) + Math.floor(r() * 4), epFmt = r() > 0.6 ? (n => '第' + n + '集') : (n => pad(n));
  const chips = Array.from({ length: epN }, (_, i) => `<a href="#${p}-${ctx.firstId}" class="shrink-0 min-w-[2.4rem] text-center px-2 py-1.5 rounded-md bg-black/5 hover:${p}-grad hover:text-white text-xs text-gray-700 transition">${epFmt(epStart + i)}</a>`).join('');
  const playBtn = `<a href="#${p}-${ctx.firstId}" class="absolute inset-0 flex items-center justify-center group" aria-label="播放">
      <span class="w-16 h-16 rounded-full bg-white/90 ${p}-shadow flex items-center justify-center group-hover:scale-110 transition"><svg width="26" height="26" viewBox="0 0 24 24" fill="${ctx.colors.brand}"><path d="M8 5v14l11-7z"/></svg></span>
    </a>`;
  const bar = `<div class="absolute left-0 right-0 bottom-0 px-3 pb-2.5">
      <div class="flex items-center gap-2 text-white text-xs">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
        <div class="flex-1 h-1 rounded-full bg-white/30"><div class="h-1 rounded-full ${p}-grad" style="width:${pct}%"></div></div>
        <span>${curT} / ${totT}</span>
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 8V4h4M20 8V4h-4M4 16v4h4M20 16v4h-4"/></svg>
      </div>
    </div>`;
  if (vertical) {
    return `<div class="mx-auto w-[260px]">
      <div class="${p}-card bg-black overflow-hidden ${p}-rad relative aspect-[9/16] ${p}-shadow">
        ${imed(ctx, 'card', ctx.keyword + '竖屏预览', 'w-full h-full object-cover opacity-85')}
        <span class="absolute top-3 left-3 bg-black/55 text-white text-xs px-2 py-0.5 rounded-full">竖屏 · ${esc(ep.status)}</span>
        ${playBtn}${bar}
      </div>
      <div class="flex gap-2 mt-3 overflow-x-auto pb-1">${chips}</div>
    </div>`;
  }
  return `<div class="${p}-card bg-white overflow-hidden ${p}-rad ${p}-shadow">
      <div class="relative aspect-video bg-black">
        ${imed(ctx, 'hero', ctx.keyword + '播放预览', 'w-full h-full object-cover opacity-80')}
        <span class="absolute top-3 left-3 bg-black/55 text-white text-xs px-2.5 py-1 rounded-full">正在播放 · ${esc(ep.title)}</span>
        ${playBtn}${bar}
      </div>
      <div class="p-4">
        <div class="flex items-center justify-between mb-3"><span class="font-semibold text-gray-900 text-sm">选集 · ${esc(ep.status)}</span><span class="text-accent text-xs font-semibold">${ep.tag} 高清</span></div>
        <div class="flex gap-2 overflow-x-auto pb-1">${chips}</div>
      </div>
    </div>`;
}
function hero(ctx) {
  const p = ctx.prefix;
  if (ctx.heroVariant === 'player' || ctx.heroVariant === 'playervert') {
    const vert = ctx.heroVariant === 'playervert';
    return `<header id="${p}-top" class="relative ${p}-hgrad overflow-hidden">
  <div class="relative max-w-[1280px] mx-auto px-5 w-full pt-36 pb-20 grid lg:grid-cols-2 gap-10 items-center">
    <div>
      <span class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/15 border border-white/25 text-white/90 text-sm mb-6"><i class="fa-solid fa-circle-dot text-white" aria-hidden="true"></i> ${ctx.eyebrow}${ctx.badgeTail ? ' · ' + ctx.badgeTail : ''}</span>
      <h1 class="${p}-title text-3xl md:text-5xl font-black text-white leading-tight mb-5">${R.h1t(ctx)}</h1>
      <p class="text-white/85 text-base md:text-lg leading-relaxed mb-8">${esc(ctx.heroSub)}</p>
      <div class="flex flex-wrap gap-4">
        <a href="#${p}-${ctx.firstId}" class="inline-flex items-center px-8 py-3.5 rounded-full bg-white text-gray-900 font-semibold hover:bg-white/90 transition">${ctx.btnPrimary}</a>
        <a href="#${p}-rank" class="inline-flex items-center px-8 py-3.5 rounded-full bg-white/15 border border-white/30 text-white font-semibold hover:bg-white/25 transition">看榜单</a>
      </div>
      ${heroStats(ctx)}
    </div>
    <div>${playerCard(ctx, vert)}</div>
  </div>
</header>`;
  }
  if (ctx.heroVariant === 'carousel') {
    const posters = ctx.cards.slice(0, 8).map(it => `<div class="shrink-0 ${ctx.img === 'manga' ? 'w-36' : 'w-60'}">
        <div class="${p}-iw ${p}-rad ${p}-shadow relative">${imed(ctx, 'card', it.title + '配图', `w-full ${ctx.img === 'manga' ? 'aspect-[3/4]' : 'aspect-video'} object-cover`)}<span class="absolute bottom-1.5 left-1.5 bg-black/55 text-white text-[11px] px-1.5 py-0.5 rounded">${it.tag}</span></div>
        <div class="text-white/85 text-xs mt-1.5 truncate">${esc(it.title)}</div>
      </div>`).join('\n        ');
    return `<header id="${p}-top" class="relative ${p}-hgrad overflow-hidden">
  <div class="relative max-w-[1280px] mx-auto px-5 w-full pt-36 pb-16">
    <div class="max-w-3xl mb-10">
      <span class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/15 border border-white/25 text-white/90 text-sm mb-6"><i class="fa-solid fa-layer-group text-white" aria-hidden="true"></i> ${ctx.eyebrow}${ctx.badgeTail ? ' · ' + ctx.badgeTail : ''}</span>
      <h1 class="${p}-title text-3xl md:text-5xl font-black text-white leading-tight mb-5">${R.h1t(ctx)}</h1>
      <p class="text-white/85 text-base md:text-lg leading-relaxed mb-8">${esc(ctx.heroSub)}</p>
      <div class="flex flex-wrap gap-4">
        <a href="#${p}-${ctx.firstId}" class="inline-flex items-center px-8 py-3.5 rounded-full bg-white text-gray-900 font-semibold hover:bg-white/90 transition">${ctx.btnPrimary}</a>
        <a href="#${p}-rank" class="inline-flex items-center px-8 py-3.5 rounded-full bg-white/15 border border-white/30 text-white font-semibold hover:bg-white/25 transition">看榜单</a>
      </div>
    </div>
    <div class="flex gap-4 overflow-x-auto pb-3">
        ${posters}
      </div>
  </div>
</header>`;
  }
  if (ctx.heroVariant === 'rankfirst') {
    const one = ctx.rankItems[0] || { title: ctx.keyword, tag: '精选', score: '精选', status: '热播中' };
    const list = ctx.rankItems.slice(1, 8).map((it, i) => `<li class="flex items-center gap-3 py-2 border-b border-white/10 last:border-0">
          <span class="text-white/55 font-bold w-5 text-center">${i + 2}</span>
          <span class="text-white/90 text-sm flex-1 truncate">${esc(it.title)}</span>
          <span class="text-accent text-xs font-semibold">${it.tag}</span>
        </li>`).join('\n        ');
    return `<header id="${p}-top" class="relative ${p}-hgrad overflow-hidden">
  <div class="relative max-w-[1280px] mx-auto px-5 w-full pt-36 pb-20 grid lg:grid-cols-2 gap-10 items-center">
    <div>
      <span class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/15 border border-white/25 text-white/90 text-sm mb-6"><i class="fa-solid fa-bolt text-white" aria-hidden="true"></i> ${pick(P.COMMON.rankName, ctx.r)} · 实时更新</span>
      <h1 class="${p}-title text-3xl md:text-5xl font-black text-white leading-tight mb-5">${R.h1t(ctx)}</h1>
      <p class="text-white/85 text-base md:text-lg leading-relaxed mb-8">${esc(ctx.heroSub)}</p>
      <div class="flex flex-wrap gap-4">
        <a href="#${p}-${ctx.firstId}" class="inline-flex items-center px-8 py-3.5 rounded-full bg-white text-gray-900 font-semibold hover:bg-white/90 transition">${ctx.btnPrimary}</a>
      </div>
      ${heroStats(ctx)}
    </div>
    <div class="bg-white/10 border border-white/15 ${p}-rad p-5 backdrop-blur-sm">
      <div class="flex gap-4 mb-4">
        <div class="${p}-iw ${p}-rad w-24 ${ctx.img === 'manga' ? 'h-32' : 'h-16'} shrink-0 relative">${imed(ctx, 'card', one.title + '配图', 'w-full h-full object-cover')}<span class="absolute top-1 left-1 ${p}-grad text-white text-[11px] font-bold px-1.5 rounded">NO.1</span></div>
        <div class="min-w-0"><div class="text-white font-bold truncate">${esc(one.title)}</div><div class="text-white/60 text-xs mt-1">${esc(one.status)}</div><div class="text-accent text-sm font-semibold mt-1">${one.tag}</div></div>
      </div>
      <ul>
        ${list}
      </ul>
    </div>
  </div>
</header>`;
  }
  if (ctx.heroVariant === 'shelf') {
    const covers = ctx.cards.slice(0, 5).map((it, i) => `<div class="${p}-iw ${p}-rad shadow-xl shrink-0 w-[128px]"><img src="${ctx.ogImage.replace(/\/seed\/[^/]+\//, '/seed/' + p + '-sh' + i + '/')}" width="300" height="420" ${i === 0 ? 'fetchpriority="high"' : 'loading="lazy"'} alt="${esc(ctx.keyword)}配图" class="w-full aspect-[3/4] object-cover"></div>`).join('\n        ');
    return `<header id="${p}-top" class="relative ${p}-hgrad overflow-hidden">
  <div class="relative max-w-[1280px] mx-auto px-5 w-full pt-36 pb-20">
    <div class="max-w-2xl">
      <span class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/15 border border-white/25 text-white/90 text-sm mb-6"><i class="fa-solid fa-layer-group text-white" aria-hidden="true"></i> ${ctx.eyebrow}${ctx.badgeTail ? ' · ' + ctx.badgeTail : ''}</span>
      <h1 class="${p}-title text-3xl md:text-5xl font-black text-white leading-tight mb-5">${R.h1t(ctx)}</h1>
      <p class="text-white/85 text-base md:text-lg leading-relaxed mb-9">${esc(ctx.heroSub)}</p>
      <div class="flex flex-wrap gap-4">
        <a href="#${p}-${ctx.firstId}" class="inline-flex items-center px-8 py-3.5 rounded-full bg-white text-gray-900 font-semibold hover:bg-white/90 transition">${ctx.btnPrimary}</a>
        <a href="#${p}-rank" class="inline-flex items-center px-8 py-3.5 rounded-full bg-white/15 border border-white/30 text-white font-semibold hover:bg-white/25 transition">看榜单</a>
      </div>
      ${heroStats(ctx)}
      <div class="flex gap-3 mt-10 overflow-x-auto pb-2">
        ${covers}
      </div>
    </div>
  </div>
</header>`;
  }
  if (ctx.heroVariant === 'split') {
    return `<header id="${p}-top" class="relative ${p}-hgrad overflow-hidden">
  <div class="relative max-w-[1280px] mx-auto px-5 w-full pt-36 pb-20 grid lg:grid-cols-2 gap-10 items-center">
    <div>
      <span class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/15 border border-white/25 text-white/90 text-sm mb-6"><i class="fa-solid fa-circle-dot text-white" aria-hidden="true"></i> ${ctx.eyebrow}</span>
      <h1 class="${p}-title text-3xl md:text-5xl font-black text-white leading-tight mb-5">${R.h1t(ctx)}</h1>
      <p class="text-white/85 text-base md:text-lg leading-relaxed mb-9">${esc(ctx.heroSub)}</p>
      <div class="flex flex-wrap gap-4">
        <a href="#${p}-${ctx.firstId}" class="inline-flex items-center px-8 py-3.5 rounded-full bg-white text-gray-900 font-semibold hover:bg-white/90 transition">${ctx.btnPrimary}</a>
        <a href="#${p}-rank" class="inline-flex items-center px-8 py-3.5 rounded-full bg-white/15 border border-white/30 text-white font-semibold hover:bg-white/25 transition">看榜单</a>
      </div>
      ${heroStats(ctx)}
    </div>
    <div class="${p}-iw ${p}-rad shadow-2xl"><img src="${ctx.ogImage}" width="1600" height="900" fetchpriority="high" alt="${esc(ctx.keyword)}配图" class="w-full aspect-video object-cover"></div>
  </div>
</header>`;
  }
  if (ctx.heroVariant === 'gridhero') {
    const n = ctx.img === 'manga' ? 8 : 6;
    const tiles = ctx.cards.slice(0, n).map((it, i) => `<div class="${p}-iw ${p}-rad relative ${i === 0 ? 'col-span-2 row-span-2' : ''}">
        ${imed(ctx, 'card', it.title + '配图', 'w-full h-full object-cover')}
        <div class="absolute inset-0 bg-gradient-to-t from-black/70 to-transparent"></div>
        <div class="absolute bottom-2 left-2.5 right-2.5"><div class="text-white text-xs font-semibold truncate">${esc(it.title)}</div><div class="text-accent text-[11px]">${it.tag} · ${esc(it.status)}</div></div>
      </div>`).join('\n        ');
    return `<header id="${p}-top" class="relative ${p}-hgrad overflow-hidden">
  <div class="relative max-w-[1280px] mx-auto px-5 w-full pt-36 pb-16">
    <div class="text-center max-w-3xl mx-auto mb-10">
      <span class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/15 border border-white/25 text-white/90 text-sm mb-5"><i class="fa-solid fa-grip text-white" aria-hidden="true"></i> ${ctx.eyebrow}${ctx.badgeTail ? ' · ' + ctx.badgeTail : ''}</span>
      <h1 class="${p}-title text-3xl md:text-5xl font-black text-white leading-tight mb-4">${R.h1t(ctx)}</h1>
      <p class="text-white/85 text-base md:text-lg leading-relaxed mb-7">${esc(ctx.heroSub)}</p>
      <a href="#${p}-${ctx.firstId}" class="inline-flex items-center px-8 py-3.5 rounded-full bg-white text-gray-900 font-semibold hover:bg-white/90 transition">${ctx.btnPrimary}</a>
    </div>
    <div class="grid grid-cols-2 md:grid-cols-4 gap-3 ${ctx.img === 'manga' ? 'auto-rows-[120px] md:auto-rows-[150px]' : 'auto-rows-[140px] md:auto-rows-[170px]'}">
        ${tiles}
      </div>
  </div>
</header>`;
  }
  // full
  return `<header id="${p}-top" class="relative min-h-[86vh] flex items-center overflow-hidden">
  <img src="${ctx.ogImage}" width="1600" height="900" fetchpriority="high" alt="${esc(ctx.keyword)}配图" class="${p}-herobg absolute inset-0 w-full h-full object-cover">
  <div class="${p}-mask absolute inset-0"></div>
  <div class="relative max-w-[1280px] mx-auto px-5 w-full pt-32 pb-20">
    <div class="max-w-2xl">
      <span class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/10 border border-white/20 text-white/90 text-sm mb-6"><i class="fa-solid fa-circle-dot text-accent" aria-hidden="true"></i> ${ctx.eyebrow}${ctx.badgeTail ? ' · ' + ctx.badgeTail : ''}</span>
      <h1 class="${p}-title text-3xl md:text-5xl font-black text-white leading-tight mb-5">${R.h1t(ctx)}</h1>
      <p class="text-white/80 text-base md:text-lg leading-relaxed mb-9">${esc(ctx.heroSub)}</p>
      <div class="flex flex-wrap gap-4">
        <a href="#${p}-${ctx.firstId}" class="inline-flex items-center px-8 py-3.5 rounded-full ${p}-grad text-white font-semibold hover:opacity-90 transition">${ctx.btnPrimary}</a>
        <a href="#${p}-rank" class="inline-flex items-center px-8 py-3.5 rounded-full bg-white/10 border border-white/25 text-white font-semibold hover:bg-white/20 transition">看热门榜</a>
      </div>
      ${heroStats(ctx)}
    </div>
  </div>
</header>`;
}

// 列表模式单条(左缩略图 + 标题 + 元信息)
function listItem(ctx, it, i) {
  const p = ctx.prefix;
  return `<li class="flex gap-4 py-3.5 border-b border-gray-100 last:border-0 items-center">
        <span class="text-gray-300 font-black w-6 text-center shrink-0">${String(i + 1).padStart(2, '0')}</span>
        <div class="${p}-iw ${p}-rad w-16 ${ctx.img === 'manga' ? 'h-20' : 'h-12'} shrink-0">${imed(ctx, 'thumb', it.title, 'w-full h-full object-cover')}</div>
        <div class="min-w-0 flex-1"><h3 class="font-semibold text-gray-900 text-sm truncate">${esc(it.title)}</h3><div class="text-xs text-gray-400 mt-1 flex gap-2 flex-wrap"><span class="${p}-tag px-1.5 py-0.5 rounded">${esc(it.genre)}</span><span>${esc(it.status)}</span></div></div>
        <span class="text-accent text-sm font-semibold shrink-0">${it.tag}</span>
      </li>`;
}
// ---------- 带图维度版块(日漫精选/韩漫新作/完结佳作…)—— 按整站 rowMode 渲染 ----------
function dimrow(ctx, row, soft) {
  const p = ctx.prefix;
  const mode = ctx.rowMode || 'grid';
  const head = `<div class="flex items-end justify-between mb-7 flex-wrap gap-3">
      <div class="max-w-2xl">
        <h2 class="${p}-title text-2xl md:text-3xl font-extrabold text-gray-900">${esc(row.name)}</h2>
        ${row.lead ? `<p class="text-gray-500 text-sm mt-2 leading-relaxed">${esc(row.lead)}</p>` : ''}
      </div><a href="#${p}-${ctx.firstId}" class="text-sm text-accent font-semibold hover:underline shrink-0">${esc(pick(P.COMMON.btnMore, ctx.r))} →</a>
    </div>`;
  let inner;
  if (mode === 'shelf') {
    const w = ctx.img === 'manga' ? 'w-40' : 'w-60';
    inner = `<div class="flex gap-5 overflow-x-auto pb-3 -mx-1 px-1">${row.cards.map(it => `<div class="shrink-0 ${w}">${cardHTML(ctx, it, 'card', row.name + '配图', 'cover')}</div>`).join('')}</div>`;
  } else if (mode === 'list') {
    inner = `<ol class="grid md:grid-cols-2 gap-x-10">${row.cards.map((it, i) => listItem(ctx, it, i)).join('')}</ol>`;
  } else if (mode === 'landscape') {
    inner = `<div class="grid sm:grid-cols-2 gap-6">${row.cards.map(it => cardHTML(ctx, it, 'card', row.name + '配图', 'landscape')).join('')}</div>`;
  } else { // grid
    const cols = ctx.img === 'manga' ? 'grid-cols-2 sm:grid-cols-3 lg:grid-cols-4' : 'sm:grid-cols-2 lg:grid-cols-3';
    inner = `<div class="grid ${cols} gap-6">${row.cards.map(it => cardHTML(ctx, it, 'card', row.name + '配图', 'cover')).join('')}</div>`;
  }
  return `<section id="${p}-${row.id}" class="${ctx.style.pad} ${soft ? p + '-soft' : ''}">
  <div class="max-w-[1280px] mx-auto px-5">
    ${head}
    ${inner}
  </div>
</section>`;
}

// ---------- 分类网格 ----------
function categories(ctx, soft) {
  const n = ctx.cardVariant === 'textlist' ? 4 : 3;
  const cards = ctx.cards.slice(0, n).map((it, i) => cardHTML(ctx, it, 'card', ctx.cats[i % ctx.cats.length] + '配图')).join('\n      ');
  const cols = ctx.cardVariant === 'landscape' ? 'sm:grid-cols-2' : (ctx.cardVariant === 'textlist' ? 'sm:grid-cols-2' : 'sm:grid-cols-3');
  return wrap(ctx, 'categories', soft ? `${ctx.prefix}-soft` : '', `${head2(ctx, ctx.cats[0], ctx.secTitles.categories, ctx.eyebrow2, ctx.sectLead.categories)}
    <div class="grid ${cols} gap-6">
      ${cards}
    </div>`);
}
function grid(ctx) {
  const cards = ctx.cards.slice(0, 4).map((it, i) => cardHTML(ctx, it, 'card', ctx.cats[i % ctx.cats.length] + '配图')).join('\n      ');
  return wrap(ctx, 'grid', ctx.prefix + '-soft', `${head2(ctx, ctx.cats[1] || ctx.cats[0], ctx.secTitles.grid, null, ctx.sectLead.grid)}
    <div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
      ${cards}
    </div>`);
}
function featured(ctx) {
  const p = ctx.prefix, it = ctx.cards[0];
  const asp = ctx.img === 'manga' ? 'aspect-[3/4]' : 'aspect-video';
  return wrap(ctx, 'featured', '', `${head2(ctx, '编辑精选', ctx.secTitles.featured, null, ctx.sectLead.featured)}
    <div class="grid lg:grid-cols-2 gap-8 items-center">
      <div class="${p}-iw ${p}-rad shadow-xl">${imed(ctx, 'featured', ctx.keyword + '精选配图', 'w-full ' + asp + ' object-cover')}</div>
      <div>
        <h3 class="${p}-title text-xl md:text-3xl font-extrabold text-gray-900 mb-4">${esc(it.title)}</h3>
        <p class="text-gray-600 leading-relaxed mb-6">${esc(it.blurb)}${esc(ctx.cards[1] ? ctx.cards[1].blurb : '')}</p>
        <a href="#${p}-${ctx.firstId}" class="inline-flex items-center px-6 py-3 rounded-full ${p}-grad text-white font-semibold hover:opacity-90 transition">${ctx.btnPrimary}</a>
      </div>
    </div>`);
}
function masonry(ctx) {
  const items = ctx.cards.slice(0, 6).map((it, i) => `<div class="${ctx.prefix}-card ${ctx.prefix}-iw ${ctx.prefix}-rad shadow-lg break-inside-avoid mb-5 bg-white border border-gray-100">${imed(ctx, i % 2 ? 'card' : 'featured', it.title, 'w-full object-cover')}<div class="p-4"><h3 class="font-semibold text-gray-900 text-sm">${esc(it.title)}</h3></div></div>`).join('\n      ');
  return wrap(ctx, 'masonry', ctx.prefix + '-soft', `${head2(ctx, ctx.eyebrow, ctx.secTitles.masonry, null, ctx.sectLead.masonry)}
    <div class="columns-2 md:columns-3 gap-5">
      ${items}
    </div>`);
}
function intro(ctx) {
  const p = ctx.prefix;
  return wrap(ctx, 'intro', '', `<div class="max-w-3xl">
      <p class="${p}-eyebrow text-xs font-semibold mb-3">ABOUT</p>
      <h2 class="${p}-title text-2xl md:text-4xl font-extrabold text-gray-900 mb-5">${esc(ctx.secTitles.intro)}</h2>
      <p class="text-gray-600 text-base md:text-lg leading-relaxed">${esc(ctx.heroSub)}${esc(ctx.cards[0].blurb)}</p>
    </div>`);
}
function steps(ctx) {
  const p = ctx.prefix;
  const ss = [['挑', '按口味挑一个分类'], ['点', '点开想看的那一个'], ['追', '收藏起来持续追'], ['续', '换设备接着看']];
  const cells = ss.map((s, i) => `<div class="text-center p-6"><div class="w-12 h-12 mx-auto mb-4 rounded-full ${p}-grad text-white text-lg font-bold flex items-center justify-center">${i + 1}</div><h3 class="font-semibold text-gray-900 mb-1">${s[0]}</h3><p class="text-gray-600 text-sm">${s[1]}</p></div>`).join('\n      ');
  return wrap(ctx, 'steps', ctx.prefix + '-soft', `${head2(ctx, 'HOW TO', '三步就能开始')}
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-6">
      ${cells}
    </div>`);
}
function gaps(ctx) {
  const p = ctx.prefix;
  const pts = pickN(['随点随看,不用等待', '进度自动存,换设备不丢', '上新就提醒,不断档', '分类清楚,想找的一搜就到', '多端同步,随处可看', '画面清晰,看着舒服'], 3, ctx.r);
  return `<section id="${p}-gaps" class="${ctx.style.pad}">
  <div class="max-w-[1280px] mx-auto px-5">
    <div class="${p}-grad ${p}-rad p-8 md:p-12 text-white">
      <h2 class="${p}-title text-xl md:text-3xl font-bold mb-3">${esc(ctx.secTitles.gaps)}</h2>
      <p class="text-white/85 leading-relaxed mb-6 max-w-2xl">${esc(ctx.heroSub)}</p>
      <ul class="grid sm:grid-cols-3 gap-3 text-white/90 text-sm">
        ${pts.map(t => `<li class="flex items-center gap-2"><i class="fa-solid fa-circle-dot text-white/70" aria-hidden="true"></i> ${esc(t)}</li>`).join('\n        ')}
      </ul>
    </div>
  </div>
</section>`;
}

// ---------- 榜单 ----------
function rank(ctx) {
  const p = ctx.prefix, items = ctx.rankItems;
  if (ctx.rankVariant === 'medal') {
    const top = items.slice(0, 3).map((it, i) => `<div class="${p}-card bg-white border border-gray-100 shadow-lg overflow-hidden text-center"><div class="${p}-grad text-white py-2 font-bold">NO.${i + 1}</div><div class="${p}-iw">${imed(ctx, 'card', it.title, 'w-full aspect-[16/10] object-cover')}</div><div class="p-4"><div class="font-semibold text-gray-900 text-sm">${esc(it.title)}</div><div class="text-xs text-gray-400 mt-1">${esc(it.status)} · <span class="text-accent font-semibold">${it.tag}</span></div></div></div>`).join('\n      ');
    const rest = items.slice(3, 8).map((it, i) => `<li class="flex items-center gap-3"><span class="text-gray-400 font-bold w-6 text-center">${i + 4}</span><span class="text-sm text-gray-700 flex-1">${esc(it.title)}</span><span class="text-xs text-gray-400">${esc(it.genre || '')}</span></li>`).join('\n        ');
    return wrap(ctx, 'rank', ctx.prefix + '-soft', `${head2(ctx, ctx.rankName, ctx.secTitles.rank)}
    <div class="grid sm:grid-cols-3 gap-6 mb-8">${top}</div>
    <ul class="grid sm:grid-cols-2 gap-x-10 gap-y-3 max-w-3xl">${rest}</ul>`);
  }
  if (ctx.rankVariant === 'hscroll') {
    const cards = items.slice(0, 8).map((it, i) => `<div class="${p}-card bg-white border border-gray-100 shadow-lg overflow-hidden shrink-0 w-44"><div class="${p}-iw relative">${imed(ctx, 'card', it.title, 'w-full aspect-[3/4] object-cover')}<span class="absolute top-2 left-2 ${p}-grad text-white text-xs font-bold px-2 py-0.5 rounded-full">${i + 1}</span><span class="absolute bottom-2 right-2 bg-black/55 text-white text-xs px-1.5 py-0.5 rounded">${it.tag}</span></div><div class="p-3"><div class="text-sm font-medium text-gray-900 truncate">${esc(it.title)}</div><div class="text-xs text-gray-400 mt-0.5">${esc(it.genre || '')}</div></div></div>`).join('\n      ');
    return wrap(ctx, 'rank', '', `${head2(ctx, ctx.rankName, ctx.secTitles.rank)}
    <div class="flex gap-4 overflow-x-auto pb-3">${cards}</div>`);
  }
  // numlist (aside 风格放主区)
  const lis = items.slice(0, 10).map((it, i) => i < 3
    ? `<li class="flex items-center gap-3"><span class="${p}-grad text-white text-xs font-bold w-6 h-6 rounded-full flex items-center justify-center shrink-0">${i + 1}</span><img src="https://picsum.photos/seed/${p}-rk${i}/80/80" width="80" height="80" loading="lazy" decoding="async" alt="${esc(it.title)}缩略图" class="w-9 h-9 rounded-lg object-cover"><span class="text-sm text-gray-800 flex-1">${esc(it.title)}</span><span class="text-xs text-accent font-semibold">${it.tag}</span></li>`
    : `<li class="flex items-center gap-3"><span class="text-gray-400 text-xs font-bold w-6 text-center shrink-0">${i + 1}</span><span class="text-sm text-gray-600 flex-1">${esc(it.title)}</span><span class="text-xs text-gray-400">${esc(it.genre || '')}</span></li>`).join('\n        ');
  return wrap(ctx, 'rank', ctx.prefix + '-soft', `${head2(ctx, ctx.rankName, ctx.secTitles.rank)}
    <ol class="grid sm:grid-cols-2 gap-x-10 gap-y-3.5 max-w-3xl">
        ${lis}
      </ol>`);
}

// ---------- 功能卡 ----------
const ICONS = ['video', 'bolt', 'mobile-screen', 'wand-magic-sparkles', 'bell', 'laptop-mobile', 'book-open', 'bookmark', 'layer-group', 'comments', 'star', 'heart'];
function features(ctx) {
  const p = ctx.prefix;
  if (ctx.featVariant === 'lefticon') {
    const rows = ctx.feats.map((f, i) => `<div class="flex items-start gap-4 p-5 bg-white ${p}-rad border border-gray-100">
        <div class="w-11 h-11 shrink-0 ${p}-rad ${p}-grad text-white flex items-center justify-center"><i class="fa-solid fa-${ctx.featIcons[i]}" aria-hidden="true"></i></div>
        <div><h3 class="font-semibold text-gray-900 mb-1">${esc(f[0])}</h3><p class="text-gray-600 text-sm leading-relaxed">${esc(f[1])}</p></div>
      </div>`).join('\n      ');
    return wrap(ctx, 'features', ctx.prefix + '-soft', `<div class="mb-10"><p class="${p}-eyebrow text-xs font-semibold mb-3">WHY US</p><h2 class="${p}-title text-2xl md:text-4xl font-extrabold text-gray-900">${esc(ctx.secTitles.features)}</h2></div>
    <div class="grid md:grid-cols-2 gap-5">
      ${rows}
    </div>`);
  }
  const cells = ctx.feats.map((f, i) => `<div class="text-center p-6">
        <div class="w-12 h-12 mx-auto mb-4 ${p}-rad ${p}-grad text-white text-xl flex items-center justify-center"><i class="fa-solid fa-${ctx.featIcons[i]}" aria-hidden="true"></i></div>
        <h3 class="font-semibold text-gray-900 mb-2">${esc(f[0])}</h3>
        <p class="text-gray-600 text-sm leading-relaxed">${esc(f[1])}</p>
      </div>`).join('\n      ');
  return wrap(ctx, 'features', '', `<div class="text-center mb-10">
      <p class="${p}-eyebrow text-xs font-semibold mb-3">WHY US</p>
      <h2 class="${p}-title text-2xl md:text-4xl font-extrabold text-gray-900">${esc(ctx.secTitles.features)}</h2>
    </div>
    <div class="grid sm:grid-cols-2 lg:grid-cols-${ctx.feats.length >= 4 ? 4 : 3} gap-6">
      ${cells}
    </div>`);
}

// ---------- 数据带 ----------
function stats(ctx) {
  const p = ctx.prefix, s = ctx.statData;
  if (ctx.statVariant === 'bar') {
    const cells = s.map(d => `<div class="flex items-center gap-3"><div class="text-2xl md:text-3xl font-black">${d[0]}</div><div class="text-white/80 text-sm">${d[1]}</div></div>`).join('\n      ');
    return `<section id="${p}-stats" class="py-14 ${p}-grad"><div class="max-w-[1280px] mx-auto px-5"><h2 class="sr-only">${esc(ctx.statsName)}</h2><div class="flex flex-wrap justify-between gap-8 text-white">${cells}</div></div></section>`;
  }
  const cells = s.map(d => `<div><div class="text-3xl font-black mb-1">${d[0]}</div><div class="text-white/80 text-sm">${d[1]}</div></div>`).join('\n      ');
  return `<section id="${p}-stats" class="py-14 ${p}-grad">
  <div class="max-w-[1280px] mx-auto px-5">
    <h2 class="sr-only">${esc(ctx.statsName)}</h2>
    <div class="grid grid-cols-2 md:grid-cols-4 gap-6 text-center text-white">
      ${cells}
    </div>
  </div>
</section>`;
}

// ---------- 更新 ----------
function updates(ctx) {
  const p = ctx.prefix;
  const arts = ctx.updateItems.map(u => `<article class="${p}-card bg-white overflow-hidden border border-gray-100 shadow-lg">
        <div class="${p}-iw relative">${imed(ctx, 'update', u.title, 'w-full ' + (ctx.img === 'manga' ? 'aspect-[3/4]' : 'aspect-video') + ' object-cover')}<span class="absolute top-2 left-2 ${p}-tag px-2 py-0.5 rounded-full text-xs">${esc(u.genre || '')}</span></div>
        <div class="p-5"><div class="flex items-center justify-between"><time class="text-xs font-semibold text-brand">${u.date}</time><span class="text-xs text-gray-400">${esc(u.status || '')}</span></div><p class="text-gray-700 mt-2 text-sm leading-relaxed">${esc(u.text)}</p></div>
      </article>`).join('\n      ');
  return wrap(ctx, 'updates', '', `<div class="text-center mb-10">
      <p class="${p}-eyebrow text-xs font-semibold mb-3">NEW DROPS</p>
      <h2 class="${p}-title text-2xl md:text-4xl font-extrabold text-gray-900">${esc(ctx.updatesName)}</h2>
    </div>
    <div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
      ${arts}
    </div>`);
}

// ---------- 评价 ----------
function reviews(ctx, soft) {
  const p = ctx.prefix;
  const header = `<div class="flex items-end justify-between mb-10 flex-wrap gap-4">
      <div>${(e => e ? `<p class="${p}-eyebrow text-xs font-semibold mb-3">${e}</p>` : '')(G.mini('revEyebrow', ctx.r))}<h2 class="${p}-title text-2xl md:text-4xl font-extrabold text-gray-900">${esc(ctx.secTitles.reviews)}</h2></div>
    </div>`;
  if (ctx.reviewVariant === 'stack') {
    const rows = ctx.reviews.map(r => `<li class="flex gap-4 py-5 border-b border-gray-100 last:border-0">
        <span class="w-10 h-10 shrink-0 rounded-full ${p}-grad text-white flex items-center justify-center font-bold">${esc(r.name[0])}</span>
        <div><p class="text-gray-700 text-sm leading-relaxed">${esc(r.body)}</p><span class="text-gray-400 text-xs">${esc(r.name)} · ${r.date}</span></div>
      </li>`).join('\n      ');
    return wrap(ctx, 'reviews', soft ? `${p}-soft` : '', `${header}
    <ul class="max-w-3xl">
      ${rows}
    </ul>`);
  }
  const figs = ctx.reviews.map(r => `<figure class="bg-white ${p}-rad p-6 border border-gray-100"><blockquote class="text-gray-700 text-sm leading-relaxed">${esc(r.body)}</blockquote><figcaption class="text-gray-400 text-xs mt-2">${esc(r.name)} · ${r.date}</figcaption></figure>`).join('\n      ');
  return wrap(ctx, 'reviews', soft ? `${p}-soft` : '', `${header}
    <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
      ${figs}
    </div>`);
}

// ---------- FAQ ----------
function faq(ctx) {
  const p = ctx.prefix;
  let body;
  if (ctx.faqVariant === 'static') {
    body = ctx.faqs.map(f => `<div class="bg-white ${p}-rad border border-gray-100 p-5"><h3 class="font-semibold text-gray-900 mb-2">${esc(f[0])}</h3><p class="${p}-faqa text-gray-600 text-sm leading-relaxed">${esc(f[1])}</p></div>`).join('\n      ');
  } else {
    body = ctx.faqs.map(f => `<details class="bg-white ${p}-rad border border-gray-100 p-5"><summary class="font-semibold text-gray-900 cursor-pointer">${esc(f[0])}</summary><p class="${p}-faqa text-gray-600 text-sm leading-relaxed mt-3">${esc(f[1])}</p></details>`).join('\n      ');
  }
  return `<section id="${p}-faq" class="${ctx.style.pad}">
  <div class="max-w-[900px] mx-auto px-5">
    <div class="text-center mb-10"><p class="${p}-eyebrow text-xs font-semibold mb-3">FAQ</p><h2 class="${p}-title text-2xl md:text-4xl font-extrabold text-gray-900">常见问题</h2></div>
    <div class="space-y-4">
      ${body}
    </div>
  </div>
</section>`;
}

// ---------- CTA ----------
function cta(ctx) {
  const p = ctx.prefix;
  return `<section id="${p}-cta" class="py-16">
  <div class="max-w-[1280px] mx-auto px-5">
    <div class="${p}-grad ${p}-rad px-8 py-16 text-center text-white">
      <h2 class="${p}-title text-2xl md:text-4xl font-black mb-4">${esc(ctx.secTitles.cta)}</h2>
      <p class="text-white/85 max-w-2xl mx-auto mb-8">${esc(ctx.heroSub)}</p>
      <a href="#${p}-${ctx.firstId}" class="inline-flex items-center px-8 py-3.5 rounded-full bg-white text-gray-900 font-semibold hover:bg-white/90 transition">${ctx.btnPrimary}</a>
    </div>
  </div>
</section>`;
}

// ---------- 频道聚合 ----------
function channels(ctx) {
  const p = ctx.prefix;
  const cells = ctx.channelGroups.map(g => `<div>
        <h3 class="font-semibold text-gray-800 mb-3">${esc(g.title)}</h3>
        <ul class="space-y-2 text-sm">${g.links.map(l => `<li><a href="#${p}-${ctx.firstId}" class="text-gray-500 hover:text-accent transition">${esc(l)}</a></li>`).join('')}</ul>
      </div>`).join('\n      ');
  const tags = ctx.tags.map(t => `<a href="#${p}-${ctx.firstId}" class="px-3.5 py-1.5 rounded-full bg-gray-100 text-gray-600 text-sm hover:bg-gray-200 transition">${esc(t)}</a>`).join('\n      ');
  return `<section id="${p}-channels" class="py-14 border-t border-gray-100">
  <div class="max-w-[1280px] mx-auto px-5">
    <h2 class="text-lg font-bold text-gray-900 mb-6">${esc(ctx.secTitles.channels)}</h2>
    <div class="grid sm:grid-cols-2 md:grid-cols-3 gap-x-10 gap-y-8 mb-10">
      ${cells}
    </div>
    <h3 class="text-sm font-semibold text-gray-700 mb-3">热门关键词</h3>
    <div class="flex flex-wrap gap-2.5">
      ${tags}
    </div>
  </div>
</section>`;
}

// ---------- footer(不放备案行)----------
function footer(ctx) {
  const p = ctx.prefix;
  return `<footer class="bg-[#0f0812] text-white/70 pt-14 pb-5">
  <div class="max-w-[1280px] mx-auto px-5">
    <div class="grid md:grid-cols-4 gap-x-12 gap-y-8 pb-10 border-b border-white/10">
      <div>
        <div class="flex items-center gap-3 mb-4"><img src="https://placehold.co/40x40/${ctx.colors.brand.slice(1)}/white?text=${ctx.logoText}" width="40" height="40" alt="${esc(ctx.keyword)}标志" class="w-8 h-8 ${p}-rad"><span class="text-white font-bold">${esc(ctx.keyword)}</span></div>
        <p class="text-sm leading-relaxed text-white/55">${esc(ctx.footDesc)}</p>
        <p class="text-xs text-white/40 mt-3">${esc(G.mini('rhythm', ctx.r))}</p>
      </div>
      <div><h3 class="text-white font-semibold mb-4 text-sm">${esc(ctx.cats[0])}</h3><ul class="space-y-2.5 text-sm">${ctx.cats.slice(0, 4).map(c => `<li><a href="#${p}-categories" class="hover:text-accent transition">${esc(c)}</a></li>`).join('')}</ul></div>
      <div><h3 class="text-white font-semibold mb-4 text-sm">浏览</h3><ul class="space-y-2.5 text-sm"><li><a href="#${p}-rank" class="hover:text-accent transition">${esc(ctx.rankName)}</a></li><li><a href="#${p}-updates" class="hover:text-accent transition">${esc(ctx.updatesName)}</a></li><li><a href="#${p}-features" class="hover:text-accent transition">功能特色</a></li><li><a href="#${p}-faq" class="hover:text-accent transition">常见问题</a></li></ul></div>
      <div><h3 class="text-white font-semibold mb-4 text-sm">联系我们</h3><p class="text-sm text-white/55 mb-2">合作与建议</p><p class="text-sm mb-1">hello@${ctx.domain}</p><div class="flex gap-2.5 mt-3"><span class="px-3 py-1 rounded-full bg-white/10 text-xs">微信</span><span class="px-3 py-1 rounded-full bg-white/10 text-xs">微博</span></div></div>
    </div>
    <div class="pt-5 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-white/40">
      <p>© ${new Date().getFullYear()} ${esc(ctx.keyword)}${(t => t ? ' · ' + t : '')(G.mini('copy', ctx.r))}</p>
      <p>${esc(ctx.footNote)}</p>
    </div>
  </div>
</footer>`;
}

// ---------- 菜单 IIFE(build_landing 会外置)----------
function menuScript(ctx) {
  const p = ctx.prefix;
  // 三种写法轮换(功能相同),避免各站 app.js 一模一样
  const v = parseInt(R.hashAlpha(p + 'js', 2).charCodeAt(0), 10) % 3;
  if (v === 1) return `<script>
document.addEventListener('DOMContentLoaded', function () {
  const bar = document.querySelector('.${p}-nav');
  const btn = document.getElementById('${p}-burger');
  const box = document.getElementById('${p}-menu');
  const stick = () => bar && bar.classList.toggle('${p}-stuck', window.scrollY > 40);
  window.addEventListener('scroll', stick, { passive: true });
  stick();
  if (btn && box) {
    btn.addEventListener('click', () => box.classList.toggle('hidden'));
    box.querySelectorAll('a').forEach(a => a.addEventListener('click', () => box.classList.add('hidden')));
  }
});
</script>`;
  if (v === 2) return `<script>
(function (w, d) {
  var n = d.querySelector('.${p}-nav'), b = d.getElementById('${p}-burger'), m = d.getElementById('${p}-menu'), t = 0;
  function upd() { t = 0; if (!n) return; if (w.pageYOffset > 40) n.classList.add('${p}-stuck'); else n.classList.remove('${p}-stuck'); }
  w.addEventListener('scroll', function () { if (!t) { t = 1; w.requestAnimationFrame(upd); } }, { passive: true });
  upd();
  if (b && m) {
    b.onclick = function () { m.classList.toggle('hidden'); };
    m.onclick = function (e) { if (e.target && e.target.tagName === 'A') m.classList.add('hidden'); };
  }
})(window, document);
</script>`;
  return `<script>
(function(){
  var nav=document.querySelector('.${p}-nav');
  function onScroll(){ if(window.scrollY>40){nav.classList.add('${p}-stuck');}else{nav.classList.remove('${p}-stuck');} }
  window.addEventListener('scroll',onScroll,{passive:true}); onScroll();
  var burger=document.getElementById('${p}-burger'), menu=document.getElementById('${p}-menu');
  if(burger&&menu){ burger.addEventListener('click',function(){ menu.classList.toggle('hidden'); }); }
})();
</script>`;
}

// ---------- JSON-LD(@graph 打散 + FAQPage)----------
function jsonld(ctx) {
  const b = ctx.base, kw = ctx.keyword;
  const org = { '@type': 'Organization', '@id': b + '#org', name: kw, url: b, logo: `https://placehold.co/48x48/${ctx.colors.brand.slice(1)}/white?text=${ctx.logoText}` };
  if (ctx.hasContact) org.contactPoint = { '@type': 'ContactPoint', contactType: 'customer support', email: 'hello@' + ctx.domain };
  const web = { '@type': 'WebSite', '@id': b + '#website', url: b, name: kw, description: ctx.desc, inLanguage: 'zh-CN', publisher: { '@id': b + '#org' } };
  const page = { '@type': 'WebPage', '@id': b + '#webpage', url: b, name: ctx.title, isPartOf: { '@id': b + '#website' }, inLanguage: 'zh-CN' };
  const graph = ctx.ldOrder === 1 ? [org, web, page] : (ctx.ldOrder === 2 ? [web, org, page] : [web, page, org]);
  const faqLd = { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: ctx.faqs.map(f => ({ '@type': 'Question', name: f[0], acceptedAnswer: { '@type': 'Answer', text: f[1] } })) };
  return `<script type="application/ld+json">
${JSON.stringify({ '@context': 'https://schema.org', '@graph': graph })}
</script>
<script type="application/ld+json">
${JSON.stringify(faqLd)}
</script>`;
}

// 独立播放器板块(视频类首屏没抽到播放器时,放正文靠前,保证"视频站有播放器")
function playerband(ctx) {
  const p = ctx.prefix;
  const vert = ctx.type === '短剧';
  return `<section id="${p}-playerband" class="${ctx.style.pad} ${p}-soft">
  <div class="max-w-[1280px] mx-auto px-5 grid lg:grid-cols-2 gap-10 items-center">
    <div>
      ${head2(ctx, ctx.eyebrow, G.mini('bandTitle', ctx.r), null, G.mini('bandSub', ctx.r))}
      <div class="flex flex-wrap gap-3 mt-2">
        <a href="#${p}-${ctx.firstId}" class="inline-flex items-center px-7 py-3 rounded-full ${p}-grad text-white font-semibold hover:opacity-90 transition">${ctx.btnPrimary}</a>
        <a href="#${p}-rank" class="inline-flex items-center px-7 py-3 rounded-full border border-gray-200 text-gray-700 font-semibold hover:bg-gray-50 transition">看榜单</a>
      </div>
    </div>
    <div>${playerCard(ctx, vert)}</div>
  </div>
</section>`;
}
// 热门标签墙:标签 + 频道名 + 版块名 去重铺成一整墙(大板块,打散骨架用)
function tagwall(ctx) {
  const p = ctx.prefix;
  const words = [...new Set([...ctx.tags, ...ctx.channelGroups.map(g => g.title), ...ctx.dimRows.map(d => d.name)])];
  const sizes = ['text-sm px-4 py-2', 'text-base px-5 py-2.5', 'text-sm px-4 py-2', 'text-lg px-6 py-3'];
  const chips = words.map((w, i) => `<a href="#${p}-${ctx.firstId}" class="inline-flex items-center rounded-full ${i % 3 === 0 ? `${p}-grad text-white` : `${p}-tag`} ${sizes[i % sizes.length]} font-medium hover:opacity-85 transition">${esc(w)}</a>`).join('\n        ');
  return `<section id="${p}-tagwall" class="py-14 ${p}-soft">
  <div class="max-w-[1280px] mx-auto px-5">
    ${head2(ctx, ctx.eyebrow2, pick(['热门标签', '标签速览', '大家都在搜', '热门分类标签', '常用标签', '按标签找', '热搜标签', '标签导航', '大家常点的', '热门方向'], ctx.r), null, G.mini('tagSub', ctx.r))}
    <div class="flex flex-wrap gap-3 items-center">
        ${chips}
    </div>
  </div>
</section>`;
}
// 分类导航入口:一排图标按钮,点进各版块(大板块,打散骨架用)
function catnav(ctx) {
  const p = ctx.prefix;
  const cells = ctx.dimRows.slice(0, 8).map((d, i) => `<a href="#${p}-${d.id}" class="group flex flex-col items-center gap-2.5 p-4 rounded-2xl bg-white border border-gray-100 hover:shadow-lg hover:-translate-y-0.5 transition">
        <span class="w-12 h-12 rounded-full ${p}-grad flex items-center justify-center text-white"><i class="fa-solid fa-${ICONS[i % ICONS.length]}" aria-hidden="true"></i></span>
        <span class="text-sm font-medium text-gray-800 text-center">${esc(d.name)}</span>
      </a>`).join('\n      ');
  return `<section id="${p}-catnav" class="py-14 border-t border-gray-100">
  <div class="max-w-[1280px] mx-auto px-5">
    ${head2(ctx, ctx.eyebrow, pick(['快速导航', '分类入口', '想看什么,一键直达', '全部分类', '栏目导航', '从这里进', '分类一览', '想看哪类', '全部栏目', '找内容从这开始'], ctx.r), null, G.mini('catSub', ctx.r))}
    <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-8 gap-3">
      ${cells}
    </div>
  </div>
</section>`;
}
module.exports = { hero, dimrow, categories, grid, featured, masonry, intro, steps, gaps, rank, features, stats, updates, reviews, faq, cta, channels, tagwall, catnav, playerband, footer, menuScript, jsonld, ICONS };
