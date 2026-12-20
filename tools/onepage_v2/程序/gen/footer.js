// 新版页尾(12-11 用户:「页尾是不是还可以再优化一下」;参考 51吃瓜网 页尾:品牌介绍 + 频道导航 + 服务与支持 + 热门标签 + 版权)
// 去掉以前的假「微信/微博」按钮、标题和第一条链接重复、英文 All rights reserved;不加免责声明(规则:页脚不加免责/演示声明)
// 三种摆法按外壳/随机轮换,颜色沿用各外壳的 gray/白 体系(暗色外壳会自动换色)
'use strict';
const R = require('./render');
const G = require('./textgrammar');
const TS = require('./title_style');
const { pick, pickN } = require('./config');
const esc = R.esc;

function intro(ctx) {
  const P = TS.S[ctx.type] || TS.S.视频;
  const w = pickN(P.topics, 4, ctx.r);
  const s1 = pick(P.s1, ctx.r).replace(/\{A\}/g, w[0]).replace(/\{B\}/g, w[1]).replace(/\{C\}/g, w[2]).replace(/\{D\}/g, w[3]);
  return (ctx.sb || ctx.keyword) + s1;
}

function footer(ctx) {
  const p = ctx.prefix, r = ctx.r, kw = ctx.sb || ctx.keyword; // 页尾用短品牌
  const logo = `<img src="https://placehold.co/40x40/${ctx.colors.brand.slice(1)}/white?text=${ctx.logoText}" width="40" height="40" alt="${esc(kw)}标志" class="w-9 h-9 ${p}-rad">`;
  const text = intro(ctx);
  const chans = ctx.dimRows.slice(0, 5).map(d => [`#${p}-${d.id}`, d.name]);
  const hot = ctx.rankItems.slice(0, 4).map(it => [`#${p}-rank`, it.title]);
  const svc = [[`#${p}-faq`, '常见问题'], [`#${p}-faq`, pick(['新手指南', '操作说明'], r)], [`#${p}-reviews`, pick(['编辑点评', '看点'], r)], [`#${p}-top`, pick(['回到顶部', '收藏本站'], r)]];
  const colTitle = [pick(['频道导航', '内容分类', '栏目导航'], r), pick(['热门推荐', '本周热门', '人气作品'], r), pick(['服务与支持', '帮助中心'], r)];
  // 热门标签:品牌+题材 1 个 + 题材 6 个(多了品牌词密度超),链到页内版块
  const dm = pickN(ctx.tags.filter(t => t !== kw), 7, r);
  const tags = dm.map((t, i) => [i < 1 ? kw + t : t, `#${p}-${ctx.dimRows[i % ctx.dimRows.length].id}`]);
  const year = String(new Date().getFullYear());
  const slogan = (x => /[A-Za-z]/.test(x || '') ? '' : x)(G.mini('copy', r)); // 不要英文 All rights reserved
  const copy = `© ${year} ${esc(/网站?$/.test(kw) ? kw : kw + '网')} 版权所有${slogan ? ' · ' + esc(slogan) : ''}`;
  const mail = `<p class="text-sm text-gray-500 mt-3">${pick(['合作联系', '意见反馈', '商务合作'], r)}：hello@${ctx.domain}</p>`;
  const ul = (title, items) => `<div><p class="text-gray-900 font-semibold text-sm mb-3">${esc(title)}</p><ul class="space-y-2 text-sm text-gray-500">${items.map(([h, t]) => `<li><a href="${h}" class="hover:text-accent">${esc(t)}</a></li>`).join('')}</ul></div>`;
  const tagRow = `<div class="flex flex-wrap items-center gap-2 text-xs text-gray-500"><span class="text-gray-900 font-semibold mr-1">${pick(['热门标签', '热门搜索', '大家在搜'], r)}：</span>${tags.map(([t, h]) => `<a href="${h}" class="px-2.5 py-1 rounded-full border border-gray-200 hover:text-accent">${esc(t)}</a>`).join('')}</div>`;
  const bottom = `<div class="flex flex-col sm:flex-row justify-between gap-2 text-xs text-gray-400"><span>${copy}</span><span>${esc(ctx.footNote)}</span></div>`;

  const v = ctx.shell === 'app' ? 'C' : ctx.shell === 'magazine' ? 'B' : (ctx.host === 'www' ? 'A' : 'B'); // @/www 摆法错开
  let inner;
  if (v === 'A') {        // 左品牌介绍 + 右三列
    inner = `<div class="grid grid-cols-2 md:grid-cols-5 gap-8">
      <div class="col-span-2"><div class="flex items-center gap-3">${logo}<span class="text-lg font-bold text-gray-900">${esc(kw)}</span></div><p class="text-sm text-gray-500 leading-relaxed mt-4">${esc(text)}</p>${mail}</div>
      ${ul(colTitle[0], chans)}
      ${ul(colTitle[1], hot)}
      ${ul(colTitle[2], svc)}
    </div>
    <div class="border-t border-gray-200 mt-10 pt-6">${tagRow}</div>
    <div class="border-t border-gray-200 mt-6 pt-5">${bottom}</div>`;
  } else if (v === 'B') { // 上:品牌一整行;中:三列;下:标签+版权
    inner = `<div class="flex flex-col md:flex-row md:items-end justify-between gap-6 pb-8 border-b border-gray-200">
      <div class="max-w-2xl"><div class="flex items-center gap-3">${logo}<span class="text-xl font-bold text-gray-900">${esc(kw)}</span></div><p class="text-sm text-gray-500 leading-relaxed mt-3">${esc(text)}</p></div>
      <a href="#${p}-top" class="shrink-0 px-5 h-10 inline-flex items-center rounded-full ${p}-grad text-white text-sm font-semibold" style="color:#fff">${esc(pick(['回到顶部', '去首页看看', '收藏本站'], r))}</a>
    </div>
    <div class="grid grid-cols-2 md:grid-cols-4 gap-8 py-8">
      ${ul(colTitle[0], chans)}
      ${ul(colTitle[1], hot)}
      ${ul(colTitle[2], svc)}
      <div><p class="text-gray-900 font-semibold text-sm mb-3">${pick(['联系我们', '关于本站'], r)}</p><p class="text-sm text-gray-500 leading-relaxed">${esc(G.mini('rhythm', r) || '内容持续更新')}</p>${mail}</div>
    </div>
    <div class="border-t border-gray-200 pt-6">${tagRow}</div>
    <div class="mt-6">${bottom}</div>`;
  } else {                // C:居中紧凑(App 外壳)
    const line = items => items.map(([h, t]) => `<a href="${h}" class="hover:text-accent">${esc(t)}</a>`).join('<span class="text-gray-300">·</span>');
    inner = `<div class="text-center max-w-3xl mx-auto">
      <div class="inline-flex items-center gap-3">${logo}<span class="text-lg font-bold text-gray-900">${esc(kw)}</span></div>
      <p class="text-sm text-gray-500 leading-relaxed mt-4">${esc(text)}</p>
      <div class="flex flex-wrap justify-center gap-x-3 gap-y-2 text-sm text-gray-600 mt-6">${line(chans)}</div>
      <div class="flex flex-wrap justify-center gap-x-3 gap-y-2 text-sm text-gray-500 mt-3">${line(svc)}</div>
      ${mail}
    </div>
    <div class="border-t border-gray-200 mt-8 pt-6 [&>div]:justify-center">${tagRow}</div>
    <div class="mt-6 text-center">${bottom}</div>`;
  }
  return `<footer class="bg-white border-t border-gray-200 mt-10">
  <div class="max-w-[1280px] mx-auto px-5 py-12">
    ${inner}
  </div>
</footer>`;
}

module.exports = { footer };
