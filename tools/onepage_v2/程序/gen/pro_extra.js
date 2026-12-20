// 12-12 用户:「有一部分内容不够丰富」「样式只换了配色,一眼看上去还是一样」
// ① 加厚:最近更新时间线 / 特色亮点 / 频道介绍 / 题材说明 —— 每块 2~3 种排法,文字由碎片拼(跨站不撞句)
// ② 同一套版面里每站不同的「样貌参数」look:圆角、版块间距、内容宽度、小标题装饰、卡片质感、背景处理、字重
// ③ 通用「图文列表」排法,各家族随机拿来替换部分带图版块
'use strict';
const R = require('./render');
const { pick, pickN } = require('./config');
const esc = R.esc, imed = R.imed;

const NOUN = { 视频: ['片子', '看'], 短剧: ['短剧', '追'], vlog: ['视频', '看'], 社区: ['帖子', '逛'], 动漫: ['番剧', '追'], 漫画: ['漫画', '读'], 吃瓜: ['热点', '看'], 图库: ['图集', '翻'], 博主: ['作品', '看'] };
const nv = ctx => NOUN[ctx.type] || NOUN.视频;
const J = (r, ...parts) => parts.map(x => pick(x, r)).join('');

// ---------------- 样貌参数(同一家族里每站不同) ----------------
function pickLook(r) {
  return {
    rad: pick([0, 6, 12, 18, 26], r),               // 卡片圆角 px
    pad: pick(['40px', '56px', '72px', '88px'], r),  // 版块上下间距
    width: pick(['1080px', '1200px', '1280px', '1360px'], r),
    head: pick(['bar', 'line', 'dot', 'num', 'plain', 'under'], r), // 小标题装饰
    card: pick(['border', 'shadow', 'flat', 'ring'], r),
    bg: pick(['plain', 'alt', 'dots', 'grid', 'warm'], r),
    weight: pick([700, 800, 900], r),
    imgRad: pick([0, 4, 10, 16], r),
    gap: pick(['14px', '18px', '24px'], r),
  };
}
function lookCss(ctx, accent, dark) {
  const p = ctx.prefix, k = ctx.pro.look; if (!k) return '';
  const S = `.${p}-x`;
  const line = dark ? 'rgba(255,255,255,.12)' : 'rgba(15,23,42,.10)';
  const headCss = {
    bar: `${S} h2.${p}-title{padding-left:14px;border-left:5px solid ${accent};}`,
    line: `${S} h2.${p}-title{display:flex;align-items:center;gap:14px;}${S} h2.${p}-title::after{content:"";flex:1;height:1px;background:${line};}`,
    dot: `${S} h2.${p}-title::before{content:"";display:inline-block;width:.5em;height:.5em;border-radius:50%;background:${accent};margin-right:.45em;vertical-align:.12em;}`,
    num: `${S} main{counter-reset:sec;}${S} h2.${p}-title::before{counter-increment:sec;content:counter(sec,decimal-leading-zero);font-size:.55em;color:${accent};margin-right:.6em;vertical-align:.35em;letter-spacing:.05em;}`,
    plain: '',
    under: `${S} h2.${p}-title{display:inline-block;background:linear-gradient(transparent 62%, ${accent}33 62%);}`,
  }[k.head];
  const cardCss = {
    border: '', shadow: `${S} .${p}-card,${S} .${p}-box,${S} .${p}-ex{box-shadow:0 10px 30px -14px rgba(15,23,42,.35);border-color:transparent!important;}`,
    flat: `${S} .${p}-card,${S} .${p}-box,${S} .${p}-ex{box-shadow:none!important;border-color:transparent!important;background:${dark ? 'rgba(255,255,255,.04)' : 'rgba(15,23,42,.035)'}!important;}`,
    ring: `${S} .${p}-card,${S} .${p}-box,${S} .${p}-ex{box-shadow:0 0 0 2px ${accent}22;}`,
  }[k.card];
  const bgCss = {
    plain: '', alt: `${S} main>section:nth-of-type(even){background:${dark ? 'rgba(255,255,255,.025)' : 'rgba(15,23,42,.025)'};}`,
    dots: `body${S}{background-image:radial-gradient(${dark ? 'rgba(255,255,255,.05)' : 'rgba(15,23,42,.06)'} 1px,transparent 1px);background-size:22px 22px;}`,
    grid: `body${S}{background-image:linear-gradient(${line} 1px,transparent 1px),linear-gradient(90deg,${line} 1px,transparent 1px);background-size:48px 48px;}`,
    warm: dark ? '' : `body${S}{background-color:#fbf8f3;}`,
  }[k.bg];
  return `
${S} .${p}-card,${S} .${p}-box,${S} .${p}-tile,${S} .${p}-ex{border-radius:${k.rad}px;}
${S} main>section:not([id$="-top"]){padding-top:${k.pad};padding-bottom:${k.pad};}
${S} .max-w-7xl,${S} .max-w-6xl,${S} .max-w-\\[1400px\\]{max-width:${k.width};}
${S} h2.${p}-title{font-weight:${k.weight};}
${S} main img{border-radius:${k.imgRad}px;}
${S} .${p}-exg{gap:${k.gap};}
${headCss || ''}${cardCss || ''}${bgCss || ''}`;
}

// ---------------- 文字碎片 ----------------
function chanText(ctx, w) {
  const r = ctx.r, [n, a] = nv(ctx);
  return J(r,
    [`${w}这一栏`, `${w}频道`, `想${a}${w}的`, `${w}专区`, `说到${w}`],
    ['收了', '整理了', '放着', '攒了'],
    [`不少口碑好的${n}`, `近期热度最高的一批`, `新老${n}各一部分`, `大家反复点开的那些`, `按题材排好的${n}`],
    ['，', '；'],
    ['每周都会补新的。', '冷门好内容也没漏。', '点进去就能直接开始。', '更新状态写得很清楚。', '第一次来可以从这里挑。', '收藏起来回头找很方便。']);
}
function topicText(ctx, t) {
  const r = ctx.r, [n, a] = nv(ctx);
  return J(r,
    [`${t}类的${n}`, `${t}这一块`, `喜欢${t}的`, `${t}方向的内容`],
    ['，', '：'],
    ['节奏和风格差别挺大', '这里按热度和新旧分开放', '入门的和进阶的都有', '评分高的排在最前', '这段时间更新得最勤'],
    ['，'],
    [`适合想一次${a}个够的人。`, '挑起来不费劲。', '可以先从排行前几个开始。', '每一项都标了更新到哪。', '想找同类的往下翻就是。']);
}
function featText(ctx, f) {
  const r = ctx.r;
  return f[1].replace(/[。.]?$/, '') + J(r, ['，', '；'], ['这是很多人留下来的原因。', '用过的都说省心。', '细节上下了不少功夫。', '平时用起来感觉很明显。', '不用额外设置。']);
}
const moreUpdates = ctx => ctx.rankItems.slice(0, 4).map((x, i) => ({ date: ['2026-12-05', '2026-12-04', '2026-12-03', '2026-12-02'][i], title: x.title, text: `${x.title}${pick(['补了新内容', '更新到最新', '整理成合集', '修好了清晰度'], ctx.r)}，${x.tag}`, status: x.status }));

// ---------------- 加厚版块(tone: dark/light) ----------------
function head(ctx, eye, title, sub, dark) {
  const p = ctx.prefix;
  return `<div class="mb-7"><p class="text-xs font-bold tracking-widest uppercase ${p}-acc">${esc(eye)}</p><h2 class="${p}-title text-2xl sm:text-3xl mt-1 ${dark ? 'text-white' : ''}">${esc(title)}</h2>${sub ? `<p class="text-sm mt-2 max-w-3xl ${dark ? 'text-zinc-400' : 'opacity-70'}">${esc(sub)}</p>` : ''}</div>`;
}
const wrap = (ctx, id, inner) => `<section id="${ctx.prefix}-${id}"><div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">${inner}</div></section>`;
const exBox = (ctx, dark) => `${ctx.prefix}-ex ${dark ? 'bg-white/5 border border-white/10' : 'bg-white border border-slate-200'}`;

function updates(ctx, dark) {
  const p = ctx.prefix, r = ctx.r, items = ctx.updateItems.concat(moreUpdates(ctx)), v = Math.floor(r() * 3);
  const sub = dark ? 'text-zinc-400' : 'text-slate-500';
  const title = pick(['最近更新', '更新记录', '这几天上了什么', '近期上新'], r);
  let inner;
  if (v === 0) inner = `<ol class="relative border-l-2 ${dark ? 'border-white/15' : 'border-slate-200'} ml-2 space-y-6">${items.map(x => `<li class="pl-6 relative"><span class="absolute -left-[9px] top-1.5 w-4 h-4 rounded-full ${p}-accbg"></span><p class="text-xs ${sub}">${x.date} · ${esc(x.status)}</p><p class="font-bold mt-1">${esc(x.title)}</p><p class="text-sm ${sub} mt-1 leading-relaxed">${esc(x.text)}</p></li>`).join('')}</ol>`;
  else if (v === 1) inner = `<div class="overflow-x-auto"><table class="w-full text-sm"><thead><tr class="${sub} text-left border-b ${dark ? 'border-white/10' : 'border-slate-200'}"><th class="py-3 pr-4 font-semibold">日期</th><th class="py-3 pr-4 font-semibold">内容</th><th class="py-3 pr-4 font-semibold">说明</th><th class="py-3 font-semibold">状态</th></tr></thead><tbody>${items.map(x => `<tr class="border-b ${dark ? 'border-white/5' : 'border-slate-100'}"><td class="py-3 pr-4 whitespace-nowrap ${sub}">${x.date.slice(5)}</td><td class="py-3 pr-4 font-semibold whitespace-nowrap">${esc(x.title)}</td><td class="py-3 pr-4 ${sub}">${esc(x.text)}</td><td class="py-3 whitespace-nowrap ${p}-acc">${esc(x.status)}</td></tr>`).join('')}</tbody></table></div>`;
  else inner = `<div class="grid sm:grid-cols-2 lg:grid-cols-4 ${p}-exg gap-4">${items.map(x => `<div class="${exBox(ctx, dark)} p-5"><p class="text-xs ${p}-acc font-bold">${x.date.slice(5).replace('-', '月')}日</p><p class="font-bold mt-2">${esc(x.title)}</p><p class="text-sm ${sub} mt-1.5 leading-relaxed">${esc(x.text)}</p></div>`).join('')}</div>`;
  return wrap(ctx, 'updates', head(ctx, pick(['UPDATES', 'LATEST', 'CHANGELOG'], r), title, pick(['按日期列出最近补进来的内容，每天都会往这里加。', '最近几天新上和更新的，按时间排好了。', '想知道有什么新东西，看这里最快。'], r), dark) + inner);
}
function feats(ctx, dark) {
  const p = ctx.prefix, r = ctx.r, v = Math.floor(r() * 3), sub = dark ? 'text-zinc-400' : 'text-slate-600';
  const fs = ctx.feats.map(f => [f[0], featText(ctx, f)]);
  const title = pick(['为什么常来这里', '用着顺手的几点', '我们做得比较好的地方', '几个小细节'], r);
  let inner;
  if (v === 0) inner = `<div class="grid sm:grid-cols-2 lg:grid-cols-4 ${p}-exg gap-5">${fs.map((f, i) => `<div class="${exBox(ctx, dark)} p-6"><span class="inline-flex w-11 h-11 rounded-xl ${p}-grad items-center justify-center text-lg font-black">${['✓', '★', '↻', '◎'][i % 4]}</span><h3 class="font-bold text-lg mt-4">${esc(f[0])}</h3><p class="text-sm ${sub} mt-2 leading-relaxed">${esc(f[1])}</p></div>`).join('')}</div>`;
  else if (v === 1) inner = `<div class="grid md:grid-cols-2 gap-x-12">${fs.map((f, i) => `<div class="flex gap-5 py-5 border-b ${dark ? 'border-white/10' : 'border-slate-200'}"><span class="text-4xl font-black ${p}-acc leading-none w-14 shrink-0">0${i + 1}</span><div><h3 class="font-bold text-lg">${esc(f[0])}</h3><p class="text-sm ${sub} mt-1.5 leading-relaxed">${esc(f[1])}</p></div></div>`).join('')}</div>`;
  else inner = `<div class="grid lg:grid-cols-[1fr_1.4fr] gap-10 items-center"><div class="overflow-hidden">${imed(ctx, ctx.img === 'manga' ? 'shelf' : 'card', '特色配图', `w-full ${ctx.img === 'manga' ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}</div><ul class="space-y-5">${fs.map(f => `<li class="flex gap-4"><span class="mt-1.5 w-2.5 h-2.5 rounded-full ${p}-accbg shrink-0"></span><div><h3 class="font-bold">${esc(f[0])}</h3><p class="text-sm ${sub} mt-1 leading-relaxed">${esc(f[1])}</p></div></li>`).join('')}</ul></div>`;
  return wrap(ctx, 'feats', head(ctx, pick(['FEATURES', 'WHY US', 'HIGHLIGHTS'], r), title, null, dark) + inner);
}
function channels(ctx, dark) {
  const p = ctx.prefix, r = ctx.r, v = Math.floor(r() * 3), sub = dark ? 'text-zinc-400' : 'text-slate-600';
  const gs = ctx.channelGroups.slice(0, 6).map(g => ({ ...g, txt: chanText(ctx, g.title) }));
  const title = pick(['频道导览', '按频道找', '热门频道', '分频道看'], r);
  let inner;
  if (v === 0) inner = `<div class="grid sm:grid-cols-2 lg:grid-cols-3 ${p}-exg gap-4">${gs.map(g => `<div class="${exBox(ctx, dark)} p-5"><h3 class="font-bold text-lg">${esc(g.title)}</h3><p class="text-sm ${sub} mt-1.5 leading-relaxed">${esc(g.txt)}</p><div class="flex flex-wrap gap-2 mt-3">${g.links.map(l => `<a href="#${p}-${ctx.firstId}" class="text-xs px-2.5 py-1 rounded-full ${dark ? 'bg-white/10' : 'bg-slate-100'}">${esc(l)}</a>`).join('')}</div></div>`).join('')}</div>`;
  else if (v === 1) inner = `<div class="divide-y ${dark ? 'divide-white/10' : 'divide-slate-200'}">${gs.map(g => `<div class="py-4 grid md:grid-cols-[160px_1fr_auto] gap-2 md:gap-6 items-baseline"><h3 class="font-bold">${esc(g.title)}</h3><p class="text-sm ${sub} leading-relaxed">${esc(g.txt)}</p><a href="#${p}-${ctx.firstId}" class="text-sm font-semibold ${p}-acc whitespace-nowrap">${esc(g.links[0])} →</a></div>`).join('')}</div>`;
  else inner = `<div class="grid md:grid-cols-2 ${p}-exg gap-6">${gs.map((g, i) => `<div class="flex gap-4 items-start"><span class="w-10 h-10 shrink-0 rounded-lg ${i % 2 ? p + '-accbg' : p + '-grad'} flex items-center justify-center font-black text-sm">${esc([...g.title][0])}</span><div><h3 class="font-bold">${esc(g.title)} <span class="text-xs font-normal ${sub}">· ${esc(g.links[1])}</span></h3><p class="text-sm ${sub} mt-1 leading-relaxed">${esc(g.txt)}</p></div></div>`).join('')}</div>`;
  return wrap(ctx, 'channels', head(ctx, pick(['CHANNELS', 'BROWSE', 'EXPLORE'], r), title, null, dark) + inner);
}
function topics(ctx, dark) {
  const p = ctx.prefix, r = ctx.r, v = Math.floor(r() * 2), sub = dark ? 'text-zinc-400' : 'text-slate-600';
  const ts = pickN(ctx.tags.filter(t => t !== (ctx.sb || ctx.keyword)), 6, r).map(t => [t, topicText(ctx, t)]);
  const title = pick(['题材说明', '各类内容怎么挑', '题材小科普', '按题材看'], r);
  const inner = v === 0
    ? `<dl class="grid md:grid-cols-2 lg:grid-cols-3 gap-x-10 gap-y-6">${ts.map(t => `<div><dt class="font-bold flex items-center gap-2"><span class="w-1.5 h-5 ${p}-accbg rounded"></span>${esc(t[0])}</dt><dd class="text-sm ${sub} mt-2 leading-relaxed">${esc(t[1])}</dd></div>`).join('')}</dl>`
    : `<div class="grid md:grid-cols-2 ${p}-exg gap-3">${ts.map((t, i) => `<details class="${exBox(ctx, dark)} px-5 py-4" ${i < 2 ? 'open' : ''}><summary class="font-bold cursor-pointer">${esc(t[0])}</summary><p class="text-sm ${sub} mt-2 leading-relaxed">${esc(t[1])}</p></details>`).join('')}</div>`;
  return wrap(ctx, 'topics', head(ctx, pick(['TOPICS', 'GENRES', 'GUIDE'], r), title, null, dark) + inner);
}
// 通用图文列表(替换部分带图版块的排法)
function listRow(ctx, row, dark) {
  const p = ctx.prefix, r = ctx.r, m = ctx.img === 'manga', sub = dark ? 'text-zinc-400' : 'text-slate-500';
  const cols = (r() > 0.5 || ctx.pro.fam === 'sidebar') ? 'md:grid-cols-2' : 'md:grid-cols-2 xl:grid-cols-3'; // 侧边栏风中间栏窄,三列会把标题挤成省略号
  return `<section id="${p}-${row.id}"><div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">${head(ctx, pick(['LIST', 'PICKS', 'COLLECTION', 'SERIES'], r), row.name, row.lead, dark)}
  <div class="grid ${cols} ${p}-exg gap-4">${row.cards.slice(0, 6).map(x => `<a href="#${p}-${ctx.firstId}" class="${exBox(ctx, dark)} flex gap-4 p-3 items-center">${imed(ctx, m ? 'shelf' : 'card', x.title + '配图', `w-24 sm:w-28 shrink-0 ${m ? 'aspect-[3/4]' : 'aspect-[4/3]'} object-cover`)}<div class="min-w-0"><p class="text-[11px] font-bold ${p}-acc">${esc(x.genre || '')}</p><p class="font-bold truncate">${esc(x.title)}</p><p class="text-xs ${sub} mt-1 line-clamp-2">${esc(x.blurb)}</p><p class="text-xs ${sub} mt-1">${esc(x.status)} · ${x.tag}</p></div></a>`).join('')}</div></div></section>`;
}

// 把加厚版块按随机位置插进家族的版块序列(hero 后、faq 前)
function weave(ctx, body, dark) {
  const r = ctx.r, extra = [updates(ctx, dark), feats(ctx, dark), channels(ctx, dark), topics(ctx, dark)];
  const out = body.slice();
  for (const x of extra) { const k = 2 + Math.floor(r() * Math.max(1, out.length - 3)); out.splice(Math.min(k, out.length - 1), 0, x); }
  return out;
}
// 带图版块的排法换掉一部分(每站 1~2 个改成图文列表)
function mixRows(ctx, rows, renderFn, dark) {
  const r = ctx.r, n = 1 + Math.floor(r() * 2), idx = new Set(pickN(rows.map((_, i) => i).filter(i => i > 0), Math.min(n, rows.length - 1), r));
  return rows.map((row, i) => idx.has(i) ? listRow(ctx, row, dark) : renderFn(row, i));
}
// 同一家族里版块顺序再打散一点(只动中间段,首屏/问答/页尾不动)
function shuffleMid(ctx, arr, keepHead, keepTail) {
  const r = ctx.r, a = arr.slice(), mid = a.splice(keepHead, a.length - keepHead - keepTail);
  for (let i = mid.length - 1; i > 0; i--) { if (r() < 0.55) { const j = Math.floor(r() * (i + 1)); [mid[i], mid[j]] = [mid[j], mid[i]]; } }
  return a.slice(0, keepHead).concat(mid, a.slice(keepHead));
}

module.exports = { pickLook, lookCss, updates, feats, channels, topics, listRow, weave, mixRows, shuffleMid };
