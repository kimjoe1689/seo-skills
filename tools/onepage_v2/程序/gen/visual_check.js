// 12-12 上线后视觉自检(用户:「不要再出现之前那种模版内容乱哄哄的」)
// 真浏览器打开每个页面(电脑 1366 + 手机 390),量:样式是否生效(网格/弹性布局在不在、大标题字号)、图片加载、横向溢出、页面高度;并存缩略截图
// 用法: node gen/visual_check.js <批次号>      有问题退出码 1
'use strict';
const cp = require('child_process'), fs = require('fs'), path = require('path'), http = require('http'), os = require('os');
const B = process.argv[2];
const PLAN = path.join(__dirname, '..', 'batch_plan.tsv');
const doms = fs.readFileSync(PLAN, 'utf8').replace(/^\uFEFF/, '').trim().split(/\r?\n/).slice(1).map(l => l.split('\t')).filter(c => c[7] === B).map(c => c[1])
  // 12-14:--only=域名,域名 只复查这几个(网速慢时单站超时,不用整批 40 张重截)
  .filter(d => { const o = (process.argv.find(a => a.startsWith('--only=')) || '').slice(7); return !o || o.split(',').includes(d); });
const OUT = path.join(__dirname, 'build', 'shots_' + B); fs.mkdirSync(OUT, { recursive: true });
const CHROME = require('./pkg_config').CHROME, PORT = 9336; if (!CHROME) { console.error('找不到 Chrome,请在 config.json 填 chrome 路径'); process.exit(9); }
const getJSON = u => new Promise((r, j) => http.get(u, s => { let d = ''; s.on('data', x => d += x); s.on('end', () => { try { r(JSON.parse(d)); } catch (e) { j(e); } }); }).on('error', j));
const sleep = ms => new Promise(r => setTimeout(r, ms));
// 12-16 单张图核实:最多试 3 次,每次 60 秒;要 200、大于 150 字节、文件头是真图片(webp/jpg/png/gif/svg)
function imgOnce(u) {
  return new Promise(r => {
    const q = require('https').get(u, { headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0', 'Accept-Encoding': 'identity' }, timeout: 60000 }, s => {
      const c = []; s.on('data', d => c.push(d)); s.on('end', () => { const b = Buffer.concat(c), h = b.slice(0, 12).toString('latin1');
        r(s.statusCode === 200 && b.length > 150 && (/^RIFF....WEBP/s.test(h) || h.startsWith('\xff\xd8') || h.startsWith('\x89PNG') || h.startsWith('GIF8') || /<svg/i.test(b.slice(0, 300).toString()))); });
      s.on('error', () => r(false)); });
    q.on('timeout', () => { q.destroy(); }); q.on('error', () => r(false));
  });
}
async function imgOK(u) { for (let i = 0; i < 3; i++) { if (await imgOnce(u)) return true; await sleep(2000); } return false; }
(async () => {
  // 12-12 第31批:内存紧时无头 Chrome 30 秒内没起来 → 先清掉上次残留的检查用 Chrome,每次用新的临时目录,起不来最多重试 3 次(每次等 60 秒)
  try { cp.execSync(`powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"Name='chrome.exe'\\" | Where-Object { $_.CommandLine -match 'cc_vcheck' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"`, { stdio: 'ignore' }); } catch (e) {}
  let ch, tabs;
  for (let attempt = 1; attempt <= 3 && !(tabs && tabs.find(t => t.type === 'page')); attempt++) {
    ch = cp.spawn(CHROME, ['--headless=new', '--disable-gpu', '--disable-extensions', '--renderer-process-limit=2', '--js-flags=--max-old-space-size=256', '--remote-debugging-port=' + PORT, '--user-data-dir=' + path.join(os.tmpdir(), 'cc_vcheck_' + process.pid + '_' + attempt), 'about:blank'], { stdio: 'ignore' });
    for (let i = 0; i < 120; i++) { try { tabs = await getJSON(`http://127.0.0.1:${PORT}/json`); if (tabs.find(t => t.type === 'page')) break; } catch (e) {} await sleep(500); }
    if (!(tabs && tabs.find(t => t.type === 'page'))) { console.log(`检查用浏览器第${attempt}次没起来,重试`); try { cp.execSync('taskkill /F /T /PID ' + ch.pid, { stdio: 'ignore' }); } catch (e) {} }
  }
  if (!(tabs && tabs.find(t => t.type === 'page'))) { console.log('VISUAL 检查用浏览器 3 次都没起来(多半内存不够),不是站点问题'); process.exit(2); }
  const ws = new WebSocket(tabs.find(t => t.type === 'page').webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const P = {}; ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && P[d.id]) { P[d.id](d.result || {}); delete P[d.id]; } };
  // 12-12 第15批卡死在某一页(页面里的 Promise 一直不返回)→ 每个指令最多等 60 秒,超时当这页有问题记下来继续
  let VTO = 60000; // 12-14 晚上网速慢(服务器本机 0.02 秒,到本机要 5~20 秒):重试那次放宽到 120 秒
  const send = (m, p = {}) => Promise.race([new Promise(r => { const i = ++id; P[i] = r; ws.send(JSON.stringify({ id: i, method: m, params: p })); }), sleep(VTO).then(() => ({ timeout: true }))]);
  await send('Page.enable');
  const bad = [];
  // 12-15 用户同意:每个域名只抽 @ 或 www 其中一个(轮流),电脑+手机都看 → 每批 20 次而不是 40 次;--full 或 --only 时全看
  const FULL = process.argv.includes('--full') || process.argv.some(a => a.startsWith('--only='));
  const pick = (d, i) => FULL ? [d, 'www.' + d] : [((i + Number(B)) % 2) ? 'www.' + d : d];
  for (const [i, d] of doms.entries()) for (const host of pick(d, i)) for (const dev of ['pc', 'mob']) {
    const mob = dev === 'mob';
    await send('Emulation.setDeviceMetricsOverride', { width: mob ? 390 : 1366, height: mob ? 844 : 900, deviceScaleFactor: 1, mobile: mob });
    await send('Emulation.setUserAgentOverride', { userAgent: mob ? 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 Safari/604.1' : 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36' });
    // 12-14 第42/43批:内存紧时偶尔一页 60 秒超时,页面本身 2 秒能开 → 超时自动再试一次(最多 2 次)
    let ev;
    for (let tryN = 0; tryN < 2; tryN++) {
    if (tryN) { VTO = 120000; console.log(`  ↻ ${dev} ${host} 超时,重试一次`); await send('Page.stopLoading'); await sleep(5000); }
    await send('Page.navigate', { url: `https://${host}/?vc=${Date.now()}` }); await sleep(3500);
    ev = await send('Runtime.evaluate', { returnByValue: true, awaitPromise: true, expression: `(async()=>{
      document.querySelectorAll('img').forEach(i=>i.loading='eager');
      for(let y=0;y<document.documentElement.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,120))} scrollTo(0,0);
      await Promise.race([Promise.all([...document.images].map(i=>i.decode().catch(()=>0))),new Promise(r=>setTimeout(r,25000))]);
      // 12-16 网慢时浏览器同时拉几十张图会有几张没拉到(同样的图单独下载全部正常)→ 没出来的图逐张重拉两次,两次都不出才算真裂图
      const T0=Date.now();
      for(let k=0;k<2&&Date.now()-T0<25000;k++){const bad=[...document.images].filter(i=>!i.naturalWidth&&i.getAttribute('src'));if(!bad.length)break;
        await Promise.race([Promise.all(bad.map(i=>{const s=i.getAttribute('src').replace(/[?&]rt=\\d+$/,'');i.src=s+(s.includes('?')?'&':'?')+'rt='+k;return i.decode().catch(()=>0)})),new Promise(r=>setTimeout(r,25000-(Date.now()-T0)))]);}
      const all=[...document.querySelectorAll('body *')];
      const grid=all.filter(e=>getComputedStyle(e).display==='grid').length, flex=all.filter(e=>getComputedStyle(e).display==='flex').length;
      const h1=document.querySelector('h1'), h1fs=h1?parseFloat(getComputedStyle(h1).fontSize):0;
      const imgs=[...document.images], broken=imgs.filter(i=>!i.naturalWidth).length;
      const tiny=imgs.filter(i=>{const b=i.getBoundingClientRect();return i.naturalWidth&&b.width>60&&b.height<8}).length;
      const W=document.documentElement.clientWidth, sw=document.documentElement.scrollWidth;
      const secs=document.querySelectorAll('section').length;
      const brokenSrc=[...new Set(imgs.filter(i=>!i.naturalWidth).map(i=>(i.currentSrc||i.src||'').replace(/[?&]rt=\\d+$/,'')))];
      return {grid,flex,h1fs,imgs:imgs.length,broken,brokenSrc,tiny,over:sw>W+1,H:document.documentElement.scrollHeight,secs,title:document.title.length}})()` });
    if (!ev.timeout) break;
    }
    VTO = 60000;
    const v = (ev.result && ev.result.value) || {};
    const P2 = [];
    if (ev.timeout) P2.push('页面 60 秒没加载完(卡住)');
    if (!(v.grid + v.flex >= 30 && v.grid >= 3)) P2.push(`网格${v.grid}+弹性${v.flex}个布局,太少(样式可能没生效)`); // 影视App风海报横滑用弹性布局,网格少是正常的
    if (!(v.h1fs >= (mob ? 18 : 22))) /* 12-12 老版外壳手机大标题本来就是 20px */ P2.push(`大标题字号${v.h1fs}px(样式没生效)`);
    if (!(v.imgs >= 12)) P2.push(`图片只有${v.imgs}张`);
    const W2 = [];
    if (v.broken) { // 12-16 网慢:浏览器里没出来的图,逐张单独下载核实(要 200 + 是完整的图片文件);核实不了的才算真裂图
      const srcs = v.brokenSrc || [], real = [];
      let k = 0; await Promise.all(Array.from({ length: 4 }, async () => { while (k < srcs.length) { const s = srcs[k++]; if (!s || !/^https?:/.test(s) || !(await imgOK(s))) real.push(s || '(空地址)'); } }));
      if (real.length || !srcs.length) P2.push(`裂图${real.length || v.broken}张${real.length ? '(单独下载也不对:' + real.slice(0, 3).map(s => s.replace(/^https?:\/\/[^/]+/, '')).join(' ') + ')' : ''}`);
      else W2.push(`网慢:浏览器里${v.broken}张图没加载完,逐张单独下载核实全部正常`);
    }
    if (v.tiny) P2.push(`被压扁的图${v.tiny}张`);
    if (v.over) P2.push('横向溢出');
    if (!(v.H >= (mob ? 4000 : 2500))) P2.push(`页面高度只有${v.H}`);
    if (!(v.secs >= 8)) P2.push(`版块只有${v.secs}个`);
    const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 50, captureBeyondViewport: true, clip: { x: 0, y: 0, width: mob ? 390 : 1366, height: Math.min(v.H || 900, mob ? 12000 : 9000), scale: mob ? 0.4 : 0.35 } });
    if (shot.data) fs.writeFileSync(path.join(OUT, `${dev}_${host}.jpg`), Buffer.from(shot.data, 'base64'));
    console.log(`${P2.length ? '✗' : '✓'} ${dev} ${host} 网格${v.grid} 弹性${v.flex} 标题${v.h1fs}px 图${v.imgs} 高${v.H}${P2.length ? ' → ' + P2.join(';') : ''}${W2.length ? ' (提醒:' + W2.join(';') + ')' : ''}`);
    if (P2.length) bad.push(`${dev} ${host}: ${P2.join(';')}`);
  }
  try { await send('Browser.close'); } catch (e) {} ws.close(); try { cp.execSync('taskkill /F /T /PID ' + ch.pid, { stdio: 'ignore' }); } catch (e) {} // 12-12:只 kill 主进程会留下一堆无头 Chrome 子进程吃内存
  console.log(`VISUAL 第${B}批 ${doms.length * (FULL ? 4 : 2)} 次检查,问题 ${bad.length} 个;截图在 ${OUT}`);
  process.exit(bad.length ? 1 : 0);
})();
