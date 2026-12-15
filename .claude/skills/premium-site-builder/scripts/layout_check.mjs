// Headless layout assertions over the Chrome DevTools Protocol (Node >= 22: global WebSocket/fetch, no npm deps).
// usage: node layout_check.mjs <devtools-port> <base-url> <pages-json>   -> prints one JSON result line
const [port, base, pagesJson] = process.argv.slice(2);
const pages = JSON.parse(pagesJson);
const VIEWPORTS = [
  { name: 'pc', width: 1440, height: 900, mobile: false, dsf: 1 },
  { name: 'mobile', width: 390, height: 844, mobile: true, dsf: 3 },
];
const origin = new URL(base).origin;

const ver = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json();
const ws = new WebSocket(ver.webSocketDebuggerUrl);
await new Promise((ok, bad) => { ws.onopen = ok; ws.onerror = bad; });
let seq = 0;
const waiters = new Map();
const listeners = [];
ws.onmessage = (m) => {
  const msg = JSON.parse(m.data);
  if (msg.id && waiters.has(msg.id)) {
    const w = waiters.get(msg.id); waiters.delete(msg.id);
    msg.error ? w.bad(new Error(msg.error.message)) : w.ok(msg.result);
  } else if (msg.method) listeners.forEach((f) => f(msg));
};
const send = (method, params = {}, sessionId) => new Promise((ok, bad) => {
  const id = ++seq; waiters.set(id, { ok, bad });
  ws.send(JSON.stringify({ id, method, params, sessionId }));
});

// Runs inside the page. Returns {player, problems[]}
const PROBE = `(() => {
  const vw = innerWidth, vh = innerHeight, P = [];
  const vis = (el) => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05; };
  const desc = (el) => el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).split(' ')[0] : '') +
    (el.textContent ? '「' + el.textContent.trim().slice(0, 16) + '」' : '');
  let player = null;
  const v = document.querySelector('main video');
  if (document.querySelector('aside video')) P.push('播放器位于侧栏 aside 中');
  if (v) {
    v.scrollIntoView({ block: 'center' });
    const r = v.getBoundingClientRect();
    player = { w: Math.round(r.width), h: Math.round(r.height) };
    const ratio = r.width / r.height;
    if (Math.abs(ratio - 16 / 9) > 0.06) P.push('播放器比例 ' + ratio.toFixed(2) + ' 不是 16:9');
    if (vw >= 1200 && r.width < 640) P.push('电脑端播放器宽度 ' + Math.round(r.width) + 'px < 640px');
    if (vw < 600 && r.width < vw * 0.85) P.push('手机端播放器宽度 ' + Math.round(r.width) + 'px 太小');
    if (r.right > vw + 1 || r.left < -1) P.push('播放器超出屏幕');
    // nothing may sit on top of the control bar
    probe: for (const fx of [0.08, 0.3, 0.5, 0.7, 0.92]) for (const dy of [8, 22, 36]) {
      const x = r.left + r.width * fx, y = r.bottom - dy;
      if (y < 0 || y > vh) continue;
      const el = document.elementFromPoint(x, y);
      if (el && el !== v && !v.contains(el)) { P.push('播放器控制条被遮挡：' + desc(el)); break probe; }
    }
    window.scrollTo(0, 0);
  }
  // horizontal overflow of the page
  if (document.documentElement.scrollWidth > vw + 1) {
    const off = [...document.querySelectorAll('body *')].filter((e) => { const r = e.getBoundingClientRect();
      if (!(r.right > vw + 1 && vis(e))) return false;
      for (let p = e.parentElement; p; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') return false; }
      return true; });
    P.push('页面横向溢出 ' + document.documentElement.scrollWidth + 'px：' + off.slice(0, 3).map(desc).join(' / '));
  }
  // floating fixed elements (bubbles) in the lower part of a phone screen
  if (vw < 600) for (const e of document.querySelectorAll('body *')) {
    const s = getComputedStyle(e);
    if ((s.position === 'fixed' || s.position === 'sticky') && vis(e)) { const r = e.getBoundingClientRect();
      if (r.bottom > vh - 160 && r.top > vh * 0.4) P.push('手机端底部悬浮元素：' + desc(e)); }
  }
  // text over media, and cards over cards
  const media = [...document.querySelectorAll('img,video')].filter(vis);
  const texts = [...document.querySelectorAll('h1,h2,h3,p,figcaption,nav a,header a,li > a,dt,dd,time')].filter(vis);
  const hit = (a, b) => { const x = Math.min(a.right, b.right) - Math.max(a.left, b.left), y = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
    return x > 4 && y > 4 ? x * y : 0; };
  let n = 0;
  for (const t of texts) { const tr = t.getBoundingClientRect();
    for (const m of media) { if (t.contains(m) || m.contains(t)) continue;
      if (hit(tr, m.getBoundingClientRect()) > 40) { if (n++ < 3) P.push('文字压在图片/视频上：' + desc(t)); break; } } }
  const cards = [...document.querySelectorAll('main article')].filter(vis);
  let k = 0;
  for (let i = 0; i < cards.length; i++) for (let j = i + 1; j < cards.length; j++) {
    const a = cards[i], b = cards[j]; if (a.contains(b) || b.contains(a)) continue;
    if (hit(a.getBoundingClientRect(), b.getBoundingClientRect()) > 40 && k++ < 3) P.push('卡片互相重叠：' + desc(a) + ' × ' + desc(b)); }
  return { player, problems: P };
})()`;

const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
const S = (m, p) => send(m, p, sessionId);
let errors = [];
listeners.push((msg) => {
  if (msg.sessionId !== sessionId) return;
  const sameOrigin = (u) => !u || u.startsWith(origin);
  if (msg.method === 'Runtime.exceptionThrown') {
    const d = msg.params.exceptionDetails;
    errors.push('JS 异常：' + ((d.exception && d.exception.description) || d.text).split('\n')[0]);
  } else if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error') {
    errors.push('console.error：' + msg.params.args.map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 160));
  } else if (msg.method === 'Log.entryAdded' && msg.params.entry.level === 'error' && sameOrigin(msg.params.entry.url)) {
    errors.push('控制台错误：' + msg.params.entry.text.slice(0, 160) + ' ' + (msg.params.entry.url || ''));
  }
});
await S('Runtime.enable'); await S('Log.enable'); await S('Page.enable'); await S('Network.enable');
await S('Network.setBlockedURLs', { urls: ['*://hm.baidu.com/*'] });
const out = [];
for (const vp of VIEWPORTS) {
  await S('Emulation.setDeviceMetricsOverride', { width: vp.width, height: vp.height, deviceScaleFactor: vp.dsf, mobile: vp.mobile });
  await S('Emulation.setTouchEmulationEnabled', { enabled: vp.mobile });
  for (const pg of pages) {
    errors = [];
    const loaded = new Promise((ok) => { const f = (m) => { if (m.sessionId === sessionId && m.method === 'Page.loadEventFired') { listeners.splice(listeners.indexOf(f), 1); ok(); } }; listeners.push(f); });
    await S('Page.navigate', { url: base + pg.url });
    await Promise.race([loaded, new Promise((ok) => setTimeout(ok, 15000))]);
    await new Promise((ok) => setTimeout(ok, 400));
    const r = await S('Runtime.evaluate', { expression: PROBE, returnByValue: true });
    const v = r.result.value || { player: null, problems: ['探针执行失败'] };
    out.push({ viewport: vp.name, url: pg.url, kind: pg.kind, player: v.player, problems: [...new Set(v.problems.concat(errors))] });
  }
}
console.log(JSON.stringify(out));
await send('Target.closeTarget', { targetId });
ws.close();
process.exit(0);
