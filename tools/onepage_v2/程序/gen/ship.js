#!/usr/bin/env node
// 一键流程:每批 预查 → 建站部署 → 上 https → 体检 → 推 TG;每步记进度,断了重跑会从断点接着来
// 用法: node gen/ship.js 6 7 8 9 10        按顺序跑这几批,某批体检不过就停下
//       node gen/ship.js 6 --redo=gate     从某一步重做(precheck|build|exclude|https|gate|tg)
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const ROOT = path.resolve(__dirname, '..');
const PLAN = path.join(ROOT, 'batch_plan.tsv');
const STATE = path.join(__dirname, 'ship_state.json');
const CFG = require('./pkg_config'), KEY = CFG.KEY, HOST = CFG.HOST, PORT = CFG.PORT;
const STEPS = ['precheck', 'build', 'tongji', 'exclude', 'https', 'gate', 'visual', 'tg'];

const argv = process.argv.slice(2);
const batches = argv.filter(a => /^\d+$/.test(a));
const redo = (argv.find(a => a.startsWith('--redo=')) || '').slice(7);
if (!batches.length) { console.error('用法: node gen/ship.js <批次号> [批次号...] [--redo=步骤]'); process.exit(1); }

let state = {}; try { state = JSON.parse(fs.readFileSync(STATE, 'utf8')); } catch (e) {}
const saveState = () => fs.writeFileSync(STATE, JSON.stringify(state, null, 1));
const now = () => new Date().toLocaleString('zh-CN', { hour12: false });
const log = s => console.log(`[${now()}] ${s}`);

function run(cmd, args, opts = {}) {   // 跑子命令,输出实时打印,返回 {code, out}
  const r = cp.spawnSync(cmd, args, { cwd: ROOT, encoding: 'utf8', maxBuffer: 1 << 28, shell: false, ...opts });
  const out = (r.stdout || '') + (r.stderr || '');
  if (!opts.quiet) process.stdout.write(out.split('\n').filter(l => !/post-quantum|store now|openssh\.com|may be vulnerable|upgraded/i.test(l)).join('\n') + '\n');
  return { code: r.status, out };
}
const ssh = (c, o) => run('ssh', ['-i', KEY, '-p', PORT, '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=20', HOST, c], o);
const scp = (l, r) => run('scp', ['-i', KEY, '-P', PORT, '-o', 'BatchMode=yes', l, HOST + ':' + r], { quiet: true });

const domainsOf = b => fs.readFileSync(PLAN, 'utf8').replace(/^\uFEFF/, '').trim().split(/\r?\n/).slice(1).map(l => l.split('\t')).filter(c => c[7] === b).map(c => c[1]);

// 每次开跑前把本地最新的构建脚本/证书脚本同步到 141
log('同步 build_landing.js / https_rollout.sh 到服务器');
if (scp(path.join(ROOT, 'build_landing.js'), '/www/premium-build/landing/build_landing.js').code !== 0) { console.error('同步 build_landing.js 失败'); process.exit(2); }
ssh('mkdir -p /root/cc_landing', { quiet: true });
if (scp(path.join(__dirname, 'https_rollout.sh'), '/root/cc_landing/https_rollout.sh').code !== 0) { console.error('同步 https_rollout.sh 失败'); process.exit(2); }

for (const b of batches) {
  const doms = domainsOf(b);
  if (!doms.length) { console.error(`第 ${b} 批在计划表里没有域名`); process.exit(1); }
  const st = state[b] = state[b] || {};
  if (redo) { const k = STEPS.indexOf(redo); if (k < 0) { console.error('未知步骤 ' + redo); process.exit(1); } STEPS.slice(k).forEach(s => delete st[s]); saveState(); }
  log(`========== 第 ${b} 批:${doms.length} 个域名 ==========`);

  // 12-16 用户:第65~69批用第1批老程序做(gen_old/,对比收录);统计先不挂(这些域名已挪到 tongji_hold.json)
  const OLD = (() => { try { return fs.readFileSync(path.join(__dirname, 'old_batches.txt'), 'utf8').split(/\s+/).includes(b); } catch (e) { return false; } })();
  if (OLD && !st.precheck) { log('① 老程序批次:不做新程序的预查(老程序本身没有这一步)'); st.precheck = now(); saveState(); }
  const SAMEPB = true || ['same_page_batches.txt', 'pair_batches.txt'].some(f => { try { return fs.readFileSync(path.join(__dirname, f), 'utf8').split(/\s+/).includes(b); } catch (e) { return false; } }); // 12-20 双站新批次也一样跳过旧预查
  if (SAMEPB && !st.precheck) { log('① 单页批次:跳过旧预查(建站时已跟服务器上全部线上页面比、挑最低的;上线后体检在服务器上再核一遍)'); st.precheck = now(); saveState(); } // 12-17
  if (!st.precheck) {
    log('① 预查:本地生成,跟已上线页面比文字重复');
    const r = run('node', ['gen/precheck.js', b]);
    const m = r.out.match(/超 20% 的 (\d+) 对/);
    if (r.code !== 0 || !m) { log('预查没跑成功,停下'); process.exit(3); }
    if (+m[1] > 0) { log(`预查有 ${m[1]} 对超过 20%,停下(先别部署)`); process.exit(3); }
    st.precheck = now(); saveState();
  }
  if (!st.build) {
    log('② 建站部署(生成→编译→服务器构建→部署 @+www)');
    const r = run('node', [OLD ? 'gen_old/run_batch.js' : 'gen/run_batch.js', b, ...(st.https ? ['--novhost'] : [])]);   // 已有证书的重做时不动 vhost
    if (OLD) log(OLD ? '  (用的是第1批老程序 gen_old/)' : '');
    if (OLD && /ENC_FAIL|SITE_FAIL/.test(r.out)) { log('老程序有站没建成/TDK 没转码,停下'); process.exit(4); }
    if (!OLD && /ENC_FAIL/.test(r.out)) { log('有站 TDK 转码失败,停下:\n  ' + (r.out.match(/ENC_FAIL.*/g) || []).join('\n  ')); process.exit(4); } // 12-20 新程序也卡
    if (r.code !== 0) { log('建站部署失败,停下'); process.exit(4); }
    const ff = path.join(__dirname, 'build', 'b' + b, 'failed.txt');
    st.failed = fs.existsSync(ff) ? fs.readFileSync(ff, 'utf8').trim().split('\n').filter(Boolean) : [];
    if (st.failed.length) log('有站没建成(已跳过,其他照常):\n  ' + st.failed.join('\n  '));
    st.build = now(); saveState();
  }
  if (!st.tongji) {
    // 12-12 用户:某分组 这批一律挂百度统计(各分组统计号见 gen/tongji_map.json);建完页面就挂(重建会覆盖,所以 redo=build 也会重挂)
    const TJ = (() => { try { return JSON.parse(fs.readFileSync(path.join(__dirname, 'tongji_map.json'), 'utf8')); } catch (e) { return {}; } })();
    const args = doms.filter(d => TJ[d] || CFG.TONGJI_DEFAULT).map(d => d + ':' + (TJ[d] || CFG.TONGJI_DEFAULT));
    if (args.length) {
      log('②a 挂百度统计:' + args.length + ' 个域名(@+www)');
      if (scp(path.join(__dirname, 'tj_add_remote.py'), '/root/cc_landing/tj_add_remote.py').code !== 0) { log('上传统计脚本失败,停下'); process.exit(8); }
      const r = ssh('python3 /root/cc_landing/tj_add_remote.py ' + args.join(' '), { quiet: true });
      log((r.out.match(/TJ_OK.*/) || ['统计挂载结果不明:' + r.out.slice(-200)])[0]);
      if (!/异常 0/.test(r.out)) { log('统计有异常,停下'); process.exit(8); }
    }
    st.tongji = now(); saveState();
  }
  if (!st.exclude && !CFG.SPIDER_POOL) { log('②b 没开蜘蛛池(config.json spiderPool=false),跳过免转名单'); st.exclude = now(); saveState(); }
  if (!st.exclude) {
    // 141 蜘蛛池默认把所有站当"来源站",会把真百度蜘蛛 302 转给池子目标站;新站一上线就加进免转名单(用户 12-11 定的规矩)
    const hosts = doms.flatMap(d => [d, 'www.' + d]).join(' ');
    log('②b 加进蜘蛛池免转名单(防止百度蜘蛛被转走)');
    const r = ssh(`cd /www/server/spider-monitor/data && out=$(python3 - ${hosts} <<'PYEOF'
import json,os,sys,tempfile,time,shutil
p=json.load(open('flow-policy.json'));ex=set(p.get('excluded_hosts',[]))
add=[h for h in sys.argv[1:] if h not in ex]
if add:
    bak='flow-policy.json.bak-'+time.strftime('%Y%m%d')+'-ship'
    if not os.path.exists(bak): shutil.copy2('flow-policy.json',bak)
    p['excluded_hosts']=sorted(ex|set(add))
    fd,tmp=tempfile.mkstemp(dir='.',prefix='.fp-')
    with os.fdopen(fd,'w') as f: json.dump(p,f,indent=2,ensure_ascii=False)
    json.load(open(tmp)); os.chmod(tmp,0o644); os.replace(tmp,'flow-policy.json')
print('EXCL_ADDED',len(add))
PYEOF
); echo "$out"
for h in ${hosts}; do grep -qxF "$h" cc_never_target.txt 2>/dev/null || echo "$h" >> cc_never_target.txt; done  # 新站永不进推送名单(自动补位脚本 cc_pool_refill.py 读这个黑名单)
n=$(python3 -c "import json,sys;ex=set(json.load(open('flow-policy.json'))['excluded_hosts']);print(sum(h in ex for h in sys.argv[1:]))" ${hosts})
echo "EXCL_IN $n"
if [ "$out" != "EXCL_ADDED 0" ]; then systemctl restart spider-monitor && sleep 2; fi; systemctl is-active spider-monitor
cd .. && python3 -c "import pool_policy as P,sys;print('EXCL_DIVERT',sum(P.source_class(h) is not None for h in sys.argv[1:]))" ${hosts}`, { quiet: true });
    const inN = +((r.out.match(/EXCL_IN (\d+)/) || [])[1] || -1), div = +((r.out.match(/EXCL_DIVERT (\d+)/) || [])[1] || -1);
    if (inN !== doms.length * 2 || div !== 0 || !/\nactive/.test(r.out)) { log('免转名单没加成功,停下:\n' + r.out); process.exit(7); }
    const added = +((r.out.match(/EXCL_ADDED (\d+)/) || [])[1] || 0);
    log(`免转名单已确认(本批 ${inN} 个都在名单里,新加 ${added} 个${added ? ',蜘蛛池已重启生效' : ',无需重启'}),本批 0 个会被分流`);
    st.exclude = now(); saveState();
  }
  if (!st.https) {
    const okDoms = doms.filter(d => !(st.failed || []).some(f => f.startsWith(d) || f.startsWith('www.' + d)));
    // 已经有 https 的域名跳过(重出内容时不重复签证书)
    const has = ssh(`for d in ${okDoms.join(' ')}; do grep -q 'listen 443' /www/server/panel/vhost/nginx/$d.conf 2>/dev/null && echo "HAS443:$d"; done`, { quiet: true }).out;
    const need = okDoms.filter(d => !has.includes('HAS443:' + d + '\n') && !has.trim().endsWith('HAS443:' + d));
    if (!need.length) log('③ 这批域名都已经有证书,跳过签证书');
    else {
      log(`③ 上 https:${need.length} 个域名签证书(${okDoms.length - need.length} 个已有证书跳过)`);
      // 12-11:国外签证书方连 141 经常半路超时(主IP最严重)→ 失败的隔 4 分钟自动重试,最多再试 2 轮(Let's Encrypt 每域名每小时最多错 5 次)
      const sleep = ms => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
      let todo = need, okLine = [], failLine = [];
      for (let round = 1; round <= 3 && todo.length; round++) {
        if (round > 1) { log(`证书没签下来的 ${todo.length} 个,等 4 分钟后第 ${round} 次重试:${todo.join(' ')}`); sleep(240000); }
        const r = ssh(`bash /root/cc_landing/https_rollout.sh ${todo.join(' ')}`);
        if (!/STAGE_C_OK/.test(r.out)) { log('证书最后一步没成功(nginx 已自动回滚),停下'); process.exit(5); }
        okLine = okLine.concat((r.out.match(/签证成功:(.*)/) || [, ''])[1].trim().split(/\s+/).filter(Boolean));
        failLine = (r.out.match(/签证失败:(\S.*?)( \(|$)/m) || [, ''])[1].trim().split(/\s+/).filter(Boolean);
        todo = failLine;
      }
      sleep(20000); // nginx reload 生效要几秒,马上体检会误报「证书不对」
      st.certFail = failLine;
      if (failLine.length) log('这些域名证书没签下来(保持 http):' + failLine.join(' '));
      log(`证书签好 ${okLine.length} 个`);
    }
    st.https = now(); saveState();
  }
  if (!st.gate) {
    log('④ 体检(线上实际页面)');
    const r = run('node', ['gen/gate.js', b]);
    if (r.code !== 0) { log(`第 ${b} 批体检不过关,停下;明细见 gen/build/gate_${b}.json。修好后: node gen/ship.js ${b} --redo=gate`); process.exit(6); }
    st.gate = now(); saveState();
  }
  if (!st.visual) {
    // 12-12 用户:「不要再出现之前那种模版内容乱哄哄的」→ 真浏览器打开每页(电脑+手机)量样式是否生效/裂图/溢出,不过就停
    log('④b 视觉自检(真浏览器打开 电脑+手机,看样式生效/图片/溢出)');
    const r = run('node', ['gen/visual_check.js', b]);
    if (r.code !== 0) { log(`第 ${b} 批视觉自检不过关,停下;截图在 gen/build/shots_${b}。修好后: node gen/ship.js ${b} --redo=visual`); process.exit(9); }
    st.visual = now(); saveState();
  }
  if (!st.tg) {
    log('⑤ 推 TG');
    let r;
    for (let i = 0; i < 3; i++) { r = run('node', ['gen/tg_push_batch.cjs', b]); if (/ok=true/.test(r.out)) break; log('TG 推送失败(多半网断了),10 秒后重试'); cp.spawnSync('powershell', ['-NoProfile', '-Command', 'Start-Sleep 10']); }
    if (!/ok=true/.test(r.out)) { log('TG 连续 3 次推不出去;站已上线,稍后补推: node gen/tg_push_batch.cjs ' + b); }
    else { st.tg = now(); saveState(); }
  }
  log(`第 ${b} 批完成 ✅`);
}
log('全部完成');
