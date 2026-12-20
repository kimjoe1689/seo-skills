// 推一批域名到 TG(用法: node gen/tg_push_batch.cjs <批次号> [done前缀文字])
const fs = require('fs');
const batch = process.argv[2];
const isOld = (() => { try { return fs.readFileSync(__dirname + '/old_batches.txt', 'utf8').split(/\s+/).includes(String(batch)); } catch (e) { return false; } })();
const note = process.argv[3] || (isOld ? '用第1批老程序做(对比收录)+ 已上 https;百度统计先没挂,等通知再挂' : '已重出(满版+真实维度词)+ 已上 https(绿锁)');
const CFG = require('./pkg_config'), token = CFG.TG_TOKEN, chat = CFG.TG_CHAT;
if (!token || !chat) { console.log('config.json 没填 tg.token / tg.chat,跳过推 TG'); process.exit(0); }
const rows = fs.readFileSync(require('path').join(__dirname, '..', 'batch_plan.tsv'), 'utf8').trim().split(/\r?\n/).slice(1)
  .map(l => l.split('\t')).filter(r => r[7] === String(batch));
let msg = `✅ 落地站 第${batch}批(${rows.length}个域名)完成\n${note}\n\n`;
rows.forEach(r => {
  const [idx, domain, kw, ip, type, img, status] = r;
  const tag = status === 'atonly' ? '(仅@新建,老www保留)' : '';
  msg += `${idx}. https://www.${domain} — ${kw} [${type}]${tag}\n`;
});
msg += `\n每个域名 @ 和 www 两套不同的站;6-8 个带图版块、整页 40+ 图;标题/描述走8类目词库;版块名+标签+频道全用真实维度词。`;
(async () => {
  const res = await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ chat_id: chat, text: msg, disable_web_page_preview: true }),
  });
  const j = await res.json();
  console.log('TG ok=' + j.ok, 'msg_id=' + (j.result && j.result.message_id));
  if (!j.ok) console.log(JSON.stringify(j));
})();
