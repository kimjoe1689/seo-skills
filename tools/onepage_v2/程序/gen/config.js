// 拼站器总配置 —— 类型 / 配色池 / 字体池 / 风格预设 / 骨架池
// 配合 build_landing.js(141)做发布构建；本文件只管"写什么稿"的零件定义。
'use strict';

// ===== 7 种类型:配图(photo=真人写真+Xtasy / manga=漫画封面)、原生词、跨型禁词 =====
const TYPES = {
  视频: { img: 'photo', unit: '部', native: ['在线观看', '高清', '片库', '追看', '收藏', '更新'], ban: ['章节', '话', '条漫', '追漫'] },
  短剧: { img: 'photo', unit: '集', native: ['追剧', '追更', '集', '竖屏', '首播', '剧场'], ban: ['章节', '话', '条漫', '追漫', '直播'] },
  vlog: { img: 'photo', unit: '期', native: ['随看', '陪看', '记录', '日常', '更新', '收藏'], ban: ['章节', '话', '条漫', '追漫'] },
  社区: { img: 'photo', unit: '帖', native: ['社区', '发帖', '板块', '置顶', '广场', '圈子'], ban: ['章节', '话', '条漫', '追漫'] },
  动漫: { img: 'manga', unit: '话', native: ['追番', '新番', '连载', '话', '在线看', '收藏'], ban: ['直播', '开播', '追剧'] },
  漫画: { img: 'manga', unit: '话', native: ['漫画', '章节', '话', '追漫', '条漫', '连载'], ban: ['直播', '开播', '短剧', '追剧'] },
  吃瓜: { img: 'photo', unit: '条', native: ['吃瓜', '围观', '爆料', '话题', '热榜', '投稿'], ban: ['章节', '话', '条漫', '追漫'] },
  图库: { img: 'photo', unit: '组', native: ['图库', '写真', '合集', '高清组图', '精选', '收藏'], ban: ['章节', '话', '条漫', '追漫', '直播'] },
};

// 全局禁用字眼(交付前 grep 扫 0)
const BAN_WORDS = ['深夜', '预警', '演绎', '摆拍', '虚构'];

// ===== 配色池:brand(主)/accent(强调),16 对,跨色系 =====
const COLORS = [
  { brand: '#1296db', accent: '#13c2c2' }, // 青
  { brand: '#7c3aed', accent: '#f43f5e' }, // 紫玫
  { brand: '#ea580c', accent: '#db2777' }, // 橙粉
  { brand: '#0891b2', accent: '#f59e0b' }, // 蓝橙
  { brand: '#dc2626', accent: '#f97316' }, // 红橙
  { brand: '#059669', accent: '#0d9488' }, // 绿
  { brand: '#2563eb', accent: '#7c3aed' }, // 蓝紫
  { brand: '#c026d3', accent: '#6366f1' }, // 品红靛
  { brand: '#e11d48', accent: '#fb7185' }, // 玫瑰
  { brand: '#16a34a', accent: '#84cc16' }, // 草绿
  { brand: '#9333ea', accent: '#ec4899' }, // 紫粉
  { brand: '#0d9488', accent: '#f43f5e' }, // 青玫
  { brand: '#d97706', accent: '#dc2626' }, // 琥珀红
  { brand: '#4f46e5', accent: '#06b6d4' }, // 靛青
  { brand: '#be123c', accent: '#9333ea' }, // 绯紫
  { brand: '#0284c7', accent: '#10b981' }, // 天蓝翠
];

// ===== 字体池(自托管/系统栈,不挂外部 CDN):见 VARIATION_RULES C2 =====
const FONTS = [
  `"PingFang SC","Microsoft YaHei",system-ui,-apple-system,sans-serif`,
  `"Microsoft YaHei","PingFang SC",system-ui,-apple-system,sans-serif`,
  `"Source Han Sans SC","Noto Sans SC","PingFang SC",sans-serif`,
  `"Hiragino Sans GB","PingFang SC","Microsoft YaHei",system-ui,sans-serif`,
  `"PingFang SC","Heiti SC","Microsoft YaHei",system-ui,sans-serif`,
];
// 标题字(部分风格用衬线/区别于正文)
const TITLE_FONTS = [
  null, // 跟正文一致
  `"Noto Serif SC","Songti SC",serif`,
  `"STZhongsong","Songti SC",serif`,
];

// ===== 风格预设:圆角/阴影/间距/导航/标题字index =====
const STYLES = [
  { key: 'sharp', radius: '0.25rem', shadow: 'none', pad: 'py-12', nav: 'solid', titleFont: 0 },
  { key: 'soft', radius: '0.75rem', shadow: '0 8px 24px -8px rgba(0,0,0,.12)', pad: 'py-16', nav: 'glass', titleFont: 0 },
  { key: 'round', radius: '1.25rem', shadow: '0 12px 32px -10px rgba(0,0,0,.18)', pad: 'py-20', nav: 'underline', titleFont: 0 },
  { key: 'mag', radius: '0.5rem', shadow: '0 2px 0 rgba(0,0,0,.06)', pad: 'py-16', nav: 'solid', titleFont: 1 },
];

// ===== 骨架池:12 套 =====
// 核心8块每套必含(check_all 要求):rank features stats updates reviews faq cta channels
// 差异化=换顺序 + 加不同额外块(categories/grid/featured/masonry/intro/steps/gaps)+ 组件版式
const SKELETONS = [
  ['hero', 'categories', 'rank', 'gaps', 'features', 'stats', 'updates', 'reviews', 'faq', 'cta', 'channels'],
  ['hero', 'grid', 'features', 'rank', 'stats', 'updates', 'reviews', 'faq', 'cta', 'channels'],
  ['hero', 'rank', 'categories', 'updates', 'stats', 'features', 'reviews', 'faq', 'cta', 'channels'],
  ['hero', 'featured', 'categories', 'rank', 'updates', 'stats', 'features', 'reviews', 'faq', 'cta', 'channels'],
  ['hero', 'categories', 'features', 'updates', 'rank', 'reviews', 'stats', 'faq', 'cta', 'channels'],
  ['hero', 'intro', 'categories', 'updates', 'rank', 'reviews', 'features', 'stats', 'faq', 'cta', 'channels'],
  ['hero', 'categories', 'updates', 'rank', 'features', 'reviews', 'stats', 'faq', 'cta', 'channels'],
  ['hero', 'featured', 'rank', 'categories', 'stats', 'updates', 'features', 'faq', 'reviews', 'cta', 'channels'],
  ['hero', 'features', 'categories', 'rank', 'updates', 'reviews', 'stats', 'faq', 'cta', 'channels'],
  ['hero', 'stats', 'categories', 'rank', 'features', 'updates', 'reviews', 'faq', 'cta', 'channels'],
  ['hero', 'masonry', 'features', 'rank', 'stats', 'categories', 'updates', 'reviews', 'faq', 'cta', 'channels'],
  ['hero', 'intro', 'categories', 'steps', 'rank', 'updates', 'features', 'reviews', 'stats', 'faq', 'cta', 'channels'],
];

// hero 版式 3 种 / 卡片 3 种 / 榜单 3 种 / 数据带 2 种 / faq 2 种
const VARIANTS = {
  hero: ['full', 'shelf', 'split'],
  card: ['cover', 'landscape', 'textlist'],
  rank: ['numlist', 'medal', 'hscroll'],
  stats: ['grid4', 'bar'],
  faq: ['details', 'static'],
};

// 种子化随机:同一 seed 稳定复现
function rng(seed) {
  let s = 0; for (const c of String(seed)) s = (s * 131 + c.charCodeAt(0)) >>> 0;
  return () => { s = (s * 1103515245 + 12345) >>> 0; return s / 4294967296; };
}
function pick(arr, r) { return arr[Math.floor(r() * arr.length)]; }
function pickN(arr, n, r) { const a = arr.slice(); const o = []; while (o.length < n && a.length) o.push(a.splice(Math.floor(r() * a.length), 1)[0]); return o; }

module.exports = { TYPES, BAN_WORDS, COLORS, FONTS, TITLE_FONTS, STYLES, SKELETONS, VARIANTS, rng, pick, pickN };
