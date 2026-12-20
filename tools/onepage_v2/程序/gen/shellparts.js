// 外壳专属零件 —— 每种外壳往下滑的部分也长得不一样(带图版块/分类入口/版块标题/好评/页脚)
// section(name, ctx, arg) 返回该外壳自己的版块 HTML;返回 null 表示沿用通用版块
'use strict';
const R = require('./render');
const G = require('./textgrammar');
const { pick } = require('./config');
const esc = R.esc, imed = R.imed;

// ---------- 版块标题(按外壳) ----------
function head(ctx, title, lead, moreHref) {
  const p = ctx.prefix, s = ctx.shell;
  ctx._secN = (ctx._secN || 0) + 1;
  const more = moreHref ? `<a href="${moreHref}" class="text-sm text-gray-500 hover:text-gray-900 shrink-0">${esc(pick(['查看全部', '更多', '全部', '看更多'], ctx.r))} ›</a>` : '';
  if (s === 'magazine') return `<div class="border-t-2 border-gray-900 pt-3 mb-8 flex items-baseline gap-5 flex-wrap">
      <span class="${p}-mono text-xs text-gray-500">No.${String(ctx._secN).padStart(2, '0')}</span>
      <h2 class="${p}-title ${p}-serif text-2xl md:text-3xl text-gray-900">${esc(title)}</h2>
      ${lead ? `<p class="text-sm text-gray-500 ${p}-serif italic">${esc(lead)}</p>` : ''}
    </div>`;
  if (s === 'cinema') return `<div class="flex items-end justify-between gap-4 mb-5">
      <div><h2 class="${p}-title text-xl md:text-2xl font-bold text-gray-900">${esc(title)}</h2>${lead ? `<p class="text-sm text-gray-500 mt-1">${esc(lead)}</p>` : ''}</div>${more}
    </div>`;
  if (s === 'app') return `<div class="flex items-center justify-between gap-4 mb-4">
      <h2 class="${p}-title text-lg md:text-xl font-bold text-gray-900">${esc(title)}</h2>${more}
    </div>${lead ? `<p class="text-sm text-gray-500 -mt-2 mb-4">${esc(lead)}</p>` : ''}`;
  if (s === 'portal') return `<div class="flex items-center justify-between gap-4 mb-4">
      <h2 class="${p}-title text-xl font-bold text-gray-900">${esc(title)}</h2>${more}
    </div>${lead ? `<p class="text-sm text-gray-500 -mt-2 mb-4">${esc(lead)}</p>` : ''}`;
  return null;
}
const sec = (ctx, id, cls, inner, wide) => `<section id="${ctx.prefix}-${id}" class="${cls}">
  <div class="max-w-[${wide ? 1400 : 1280}px] mx-auto px-5">
    ${inner}
  </div>
</section>`;
const meta = (it) => (it.status && it.count && it.status.includes(it.count) ? [it.status] : [it.count, it.status]).filter(Boolean).map(esc).join(' · '); // 状态里已带期数就不重复

// ---------- 带图维度版块 ----------
function dimrow(ctx, row) {
  const p = ctx.prefix, s = ctx.shell, manga = ctx.img === 'manga', to = `#${p}-${ctx.firstId}`;
  const H = head(ctx, row.name, row.lead, `#${p}-rank`);
  if (s === 'cinema') {   // 横滑竖版海报,字压在图下方
    const tiles = row.cards.map(c => `<a href="${to}" class="shrink-0 w-40 md:w-48 group">
        <div class="relative overflow-hidden ${p}-rad">${imed(ctx, 'shelf', c.title + '海报', 'w-full aspect-[3/4] object-cover group-hover:scale-105 transition duration-500')}<span class="absolute top-2 left-2 text-[11px] px-1.5 py-0.5 rounded bg-black/70 text-accent font-bold">${c.tag}</span></div>
        <p class="mt-2 text-sm text-gray-900 truncate">${esc(c.title)}</p><p class="text-xs text-gray-500 truncate">${meta(c)}</p>
      </a>`).join('\n      ');
    return sec(ctx, row.id, 'py-8', `${H}\n    <div class="flex gap-4 overflow-x-auto pb-2">\n      ${tiles}\n    </div>`, true);
  }
  if (s === 'portal') {   // 紧凑宫格:图 + 一行标题 + 一行信息,不放简介
    const tiles = row.cards.map(c => `<a href="${to}" class="block group">
        <div class="relative overflow-hidden rounded-lg">${imed(ctx, manga ? 'shelf' : 'card', c.title + '配图', `w-full ${manga ? 'aspect-[3/4]' : 'aspect-[16/10]'} object-cover`)}<span class="absolute right-1.5 bottom-1.5 text-[11px] px-1.5 rounded bg-black/60 text-white">${esc(c.status)}</span></div>
        <p class="mt-2 text-[15px] text-gray-900 truncate group-hover:text-accent">${esc(c.title)}</p><p class="text-xs text-gray-400">${esc(c.genre || '')} · ${c.tag}</p>
      </a>`).join('\n      ');
    return sec(ctx, row.id, '', `${H}\n    <div class="grid grid-cols-2 sm:grid-cols-3 ${manga ? 'lg:grid-cols-5' : 'lg:grid-cols-4'} gap-4">\n      ${tiles}\n    </div>`);
  }
  if (s === 'magazine') { // 一大图 + 编号文字列表
    const [a, ...rest] = row.cards;
    return sec(ctx, row.id, 'py-12', `${H}
    <div class="grid md:grid-cols-5 gap-8">
      <a href="${to}" class="md:col-span-3 block">${imed(ctx, 'featured', a.title + '配图', `w-full ${manga ? 'aspect-[4/3]' : 'aspect-[16/9]'} object-cover`)}<p class="${p}-serif text-xl text-gray-900 mt-4">${esc(a.title)}</p><p class="text-gray-600 text-sm mt-2 leading-relaxed">${esc(a.blurb)}</p><p class="${p}-mono text-xs text-gray-400 mt-2">${meta(a)} · ${a.tag}</p></a>
      <ol class="md:col-span-2 divide-y divide-gray-200">
        ${rest.map((c, i) => `<li class="py-4 flex gap-4"><span class="${p}-mono text-sm text-gray-400 w-6 shrink-0">${String(i + 2).padStart(2, '0')}</span><a href="${to}" class="block"><span class="${p}-serif text-gray-900 text-lg leading-snug">${esc(c.title)}</span><span class="block text-gray-500 text-sm mt-1 leading-relaxed">${esc(c.blurb)}</span></a></li>`).join('\n        ')}
      </ol>
    </div>`);
  }
  if (s === 'app') {      // 应用商店式条目:小方图 + 标题信息 + 「打开」按钮
    const items = row.cards.map(c => `<div class="flex items-center gap-3 p-3 bg-white ${p}-rad">
        ${imed(ctx, 'thumb', c.title + '图标', 'w-16 h-16 rounded-2xl object-cover shrink-0')}
        <div class="min-w-0 flex-1"><p class="font-semibold text-gray-900 truncate">${esc(c.title)}</p><p class="text-xs text-gray-500 truncate">${esc(c.blurb)}</p><p class="text-xs text-accent mt-0.5">${c.tag} · ${esc(c.status)}</p></div>
        <a href="${to}" class="shrink-0 px-4 h-8 inline-flex items-center rounded-full bg-gray-100 text-sm font-semibold text-gray-900">${esc(pick(['打开', '去看', '查看'], ctx.r))}</a>
      </div>`).join('\n      ');
    return sec(ctx, row.id, 'py-6', `${H}\n    <div class="grid md:grid-cols-2 gap-3">\n      ${items}\n    </div>`);
  }
  return null;
}

// ---------- 「大图 + 文字列表」版块(每三个带图版块里一个用它,所有外壳通用) ----------
// 学别人站:版块样子要换着来(焦点大图/文章卡/列表),不能一路都是一排排海报
function spot(ctx, row) {
  const p = ctx.prefix, manga = ctx.img === 'manga', to = `#${p}-${ctx.firstId}`;
  const H = head(ctx, row.name, row.lead, `#${p}-rank`) || `<div class="mb-6"><h2 class="${p}-title text-2xl md:text-3xl font-extrabold text-gray-900">${esc(row.name)}</h2>${row.lead ? `<p class="text-gray-500 text-sm mt-2">${esc(row.lead)}</p>` : ''}</div>`;
  const [a, ...rest] = row.cards;
  const flip = ctx.r() > 0.5; // 大图在左/在右
  const big = `<a href="${to}" class="lg:col-span-3 block group ${flip ? 'lg:order-2' : ''}">
        <div class="relative overflow-hidden ${p}-rad">${imed(ctx, 'featured', a.title + '配图', `w-full ${manga ? 'aspect-[4/3]' : 'aspect-[16/9]'} object-cover group-hover:scale-105 transition duration-500`)}<span class="absolute left-3 top-3 text-xs px-2 py-1 rounded bg-black/70 text-white">${esc(pick(['焦点', '本期主推', '置顶', '编辑推荐'], ctx.r))}</span></div>
        <p class="text-xl font-bold text-gray-900 mt-4 group-hover:text-accent">${esc(a.title)}</p>
        <p class="text-gray-600 text-sm mt-2 leading-relaxed">${esc(a.blurb)}</p>
        <p class="text-xs text-gray-400 mt-2">${meta(a)} · ${a.tag}</p>
      </a>`;
  const list = `<ul class="lg:col-span-2 space-y-4">
        ${rest.map(c => `<li><a href="${to}" class="flex gap-4 group">${imed(ctx, 'thumb', c.title + '配图', `w-28 ${manga ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover ${p}-rad shrink-0`)}<span class="min-w-0"><span class="block font-semibold text-gray-900 group-hover:text-accent">${esc(c.title)}</span><span class="block text-sm text-gray-500 mt-1 leading-relaxed">${esc(c.blurb)}</span><span class="block text-xs text-gray-400 mt-1">${meta(c)}</span></span></a></li>`).join('\n        ')}
      </ul>`;
  return sec(ctx, row.id, 'py-10', `${H}
    <div class="grid lg:grid-cols-5 gap-8">
      ${big}
      ${list}
    </div>`);
}

// ---------- 分类入口 ----------
function catnav(ctx) {
  const p = ctx.prefix, s = ctx.shell, ds = ctx.dimRows.slice(0, 8);
  const title = pick(['分类', '栏目', '全部分类', '按类型找', '分类入口'], ctx.r), sub = G.mini('catSub', ctx.r);
  if (s === 'portal') return sec(ctx, 'catnav', '', `${head(ctx, title, null)}
    <div class="flex flex-wrap gap-2">${ds.map(d => `<a href="#${p}-${d.id}" class="px-4 py-1.5 rounded-md bg-gray-100 text-gray-700 text-sm hover:text-accent">${esc(d.name)}</a>`).join('')}</div>`);
  if (s === 'cinema') return sec(ctx, 'catnav', 'py-6', `<div class="flex items-center gap-3 overflow-x-auto pb-1"><span class="text-sm text-gray-500 shrink-0">${esc(title)}</span>${ds.map(d => `<a href="#${p}-${d.id}" class="shrink-0 px-4 h-9 inline-flex items-center rounded-full border border-white/20 text-sm text-gray-700 hover:border-white/60">${esc(d.name)}</a>`).join('')}</div>`, true);
  if (s === 'magazine') return sec(ctx, 'catnav', 'py-10', `${head(ctx, pick(['本期目录', '目录', '栏目索引'], ctx.r), sub)}
    <ol class="grid sm:grid-cols-2 gap-x-10">${ds.map((d, i) => `<li class="border-b border-gray-200 py-3 flex items-baseline gap-4"><span class="${p}-mono text-xs text-gray-400">${String(i + 1).padStart(2, '0')}</span><a href="#${p}-${d.id}" class="${p}-serif text-lg text-gray-900 hover:underline">${esc(d.name)}</a></li>`).join('')}</ol>`);
  if (s === 'app') return sec(ctx, 'catnav', 'py-6', `${head(ctx, title, null)}
    <div class="grid grid-cols-4 md:grid-cols-8 gap-4">${ds.map((d, i) => `<a href="#${p}-${d.id}" class="flex flex-col items-center gap-2"><span class="w-14 h-14 rounded-2xl ${p}-grad text-white text-lg font-bold flex items-center justify-center shadow-md" style="filter:hue-rotate(${i * 25}deg)">${esc([...d.name][0])}</span><span class="text-xs text-gray-700 text-center">${esc(d.name)}</span></a>`).join('')}</div>`);
  if (s === 'sidebar') return sec(ctx, 'catnav', 'py-8 lg:hidden', `${head(ctx, title, null) || ''}<div class="grid grid-cols-2 gap-2">${ds.map(d => `<a href="#${p}-${d.id}" class="px-3 py-2 rounded-lg border border-gray-200 text-sm text-gray-700">${esc(d.name)}</a>`).join('')}</div>`);
  return null;
}

// ---------- 好评(文字与 JSON-LD 一致:ctx.reviews 原文) ----------
function reviews(ctx) {
  const p = ctx.prefix, s = ctx.shell;
  if (s === 'magazine') return sec(ctx, 'reviews', 'py-12', `${head(ctx, ctx.secTitles.reviews, esc(ctx.revNote))}
    <div class="grid md:grid-cols-2 gap-x-12 gap-y-8">
      ${ctx.reviews.map(r => `<figure class="border-l-2 border-gray-900 pl-5"><blockquote class="${p}-serif text-lg text-gray-800 leading-relaxed">“${esc(r.body)}”</blockquote><figcaption class="${p}-mono text-xs text-gray-400 mt-2">—— ${esc(r.name)},${r.date}</figcaption></figure>`).join('\n      ')}
    </div>`);
  if (s === 'app') {
    const bars = [5, 4, 3, 2, 1].map((n, i) => `<div class="flex items-center gap-2 text-xs text-gray-400"><span class="w-3">${n}</span><div class="flex-1 h-1.5 rounded-full bg-gray-200"><div class="h-1.5 rounded-full bg-gray-500" style="width:${[78, 15, 4, 2, 1][i]}%"></div></div></div>`).join('');
    return sec(ctx, 'reviews', 'py-6', `${head(ctx, ctx.secTitles.reviews, null)}
    <div class="grid md:grid-cols-3 gap-6 bg-white ${p}-rad p-5">
      <div class="flex items-center"><p class="text-sm text-gray-600 leading-relaxed">${esc(ctx.revNote)}</p></div>
      <div class="md:col-span-2 grid sm:grid-cols-2 gap-3">
        ${ctx.reviews.map(r => `<div class="bg-gray-50 rounded-xl p-4"><div class="flex justify-between text-xs"><span class="font-semibold text-gray-900">${esc(r.name)}</span><span class="text-gray-400">${r.date}</span></div><p class="text-sm text-gray-700 leading-relaxed">${esc(r.body)}</p></div>`).join('\n        ')}
      </div>
    </div>`);
  }
  if (s === 'cinema' || s === 'portal') return sec(ctx, 'reviews', s === 'cinema' ? 'py-10' : '', `${head(ctx, ctx.secTitles.reviews, esc(ctx.revNote))}
    <div class="flex gap-4 overflow-x-auto pb-2">
      ${ctx.reviews.map(r => `<figure class="shrink-0 w-72 bg-white ${p}-rad p-5 border border-gray-100"><blockquote class="text-sm text-gray-700 leading-relaxed mt-2">${esc(r.body)}</blockquote><figcaption class="text-xs text-gray-400 mt-3">${esc(r.name)} · ${r.date}</figcaption></figure>`).join('\n      ')}
    </div>`, s === 'cinema');
  return null;
}

// ---------- 页脚 ----------
function footer(ctx) {
  const p = ctx.prefix, s = ctx.shell;
  const copy = `© ${new Date().getFullYear()} ${esc(ctx.keyword)}${(t => t ? ' · ' + t : '')(G.mini('copy', ctx.r))}`;
  if (s === 'magazine') return `<footer class="border-t-2 border-gray-900 mt-10">
  <div class="max-w-[1280px] mx-auto px-5 py-10 grid md:grid-cols-3 gap-8 text-sm text-gray-600">
    <div><p class="${p}-serif text-2xl text-gray-900">${esc(ctx.keyword)}</p><p class="mt-3 leading-relaxed">${esc(ctx.footDesc)}</p></div>
    <div><p class="${p}-mono text-xs text-gray-400 mb-3">${esc(pick(['栏目', '索引', '导读'], ctx.r))}</p>${ctx.dimRows.slice(0, 5).map(d => `<a href="#${p}-${d.id}" class="block py-1 hover:underline">${esc(d.name)}</a>`).join('')}</div>
    <div><p class="${p}-mono text-xs text-gray-400 mb-3">${esc(pick(['联系', '来信', '合作'], ctx.r))}</p><p>hello@${ctx.domain}</p><p class="mt-3 text-xs text-gray-400">${esc(G.mini('rhythm', ctx.r))}</p></div>
  </div>
  <div class="max-w-[1280px] mx-auto px-5 py-4 border-t border-gray-200 flex flex-wrap justify-between gap-2 text-xs text-gray-400 ${p}-mono"><span>${copy}</span><span>${esc(ctx.footNote)}</span></div>
</footer>`;
  if (s === 'app') return `<footer class="bg-white mt-8">
  <div class="max-w-[1280px] mx-auto px-5 py-10 text-center">
    <div class="inline-flex items-center gap-3"><img src="https://placehold.co/40x40/${ctx.colors.brand.slice(1)}/white?text=${ctx.logoText}" width="40" height="40" alt="${esc(ctx.keyword)}标志" class="w-10 h-10 rounded-xl"><span class="font-bold text-gray-900 text-lg">${esc(ctx.keyword)}</span></div>
    <p class="text-sm text-gray-500 mt-3 max-w-xl mx-auto leading-relaxed">${esc(ctx.footDesc)}</p>
    <div class="flex justify-center gap-3 mt-5"><a href="#${p}-top" class="px-4 h-10 inline-flex items-center rounded-xl bg-gray-900 text-white text-sm">${esc(pick(['手机浏览器打开', '添加到桌面', '收藏本站'], ctx.r))}</a><a href="#${p}-faq" class="px-4 h-10 inline-flex items-center rounded-xl bg-gray-100 text-gray-900 text-sm">${esc(pick(['使用帮助', '常见问题', '新手指南'], ctx.r))}</a></div>
    <p class="text-xs text-gray-400 mt-6">hello@${ctx.domain} · ${esc(G.mini('rhythm', ctx.r))}</p>
    <p class="text-xs text-gray-400 mt-2">${copy} · ${esc(ctx.footNote)}</p>
  </div>
</footer>`;
  return null;
}

function section(name, ctx, arg) {
  if (name === 'dimrow' && arg && arg.form === 'spot') return spot(ctx, arg);
  if (!ctx.shell || ctx.shell === 'classic') return null;
  if (name === 'dimrow') return dimrow(ctx, arg);
  if (name === 'catnav') return catnav(ctx);
  if (name === 'reviews') return reviews(ctx);
  if (name === 'footer') return footer(ctx);
  return null;
}

module.exports = { section, head };
