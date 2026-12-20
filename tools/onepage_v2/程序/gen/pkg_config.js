// 分发包统一配置:读「程序/config.json」(照 config.example.json 填)。所有连服务器/推TG/浏览器的地方都从这里取。
'use strict';
const fs = require('fs'), path = require('path');
const FILE = path.join(__dirname, '..', 'config.json');
let C = {};
try { C = JSON.parse(fs.readFileSync(FILE, 'utf8').replace(/^\uFEFF/, '')); } catch (e) { C = {}; }
const ssh = C.ssh || {};
function need(k, v) { if (!v) { console.error(`config.json 里缺「${k}」,请照 config.example.json 填好再跑`); process.exit(9); } return v; }
const CHROMES = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', (process.env.LOCALAPPDATA || '') + '/Google/Chrome/Application/chrome.exe', '/usr/bin/google-chrome', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'];
module.exports = {
  get KEY() { return need('ssh.key(本机私钥路径)', ssh.key); },
  get HOST() { return need('ssh.host', ssh.host) && `${ssh.user || 'root'}@${ssh.host}`; },
  get PORT() { return String(ssh.port || 22); },
  TG_TOKEN: (C.tg || {}).token || '', TG_CHAT: (C.tg || {}).chat || '',
  CHROME: C.chrome || CHROMES.find(p => { try { return fs.existsSync(p); } catch (e) { return false; } }) || '',
  SPIDER_POOL: !!C.spiderPool,            // 服务器上装了蜘蛛池(spider-monitor)才开,默认关
  TONGJI_DEFAULT: C.tongjiDefault || '',  // 每个新站默认挂的百度统计号(gen/tongji_map.json 里单独写的优先)
};
