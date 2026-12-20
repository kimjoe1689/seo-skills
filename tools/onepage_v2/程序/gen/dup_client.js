// 12-16 让 141 服务器自己比重复(gen/dup_remote.js),返回 { pairs:[[a,b,s]], oldFound, missing, hashes };失败返回 null(gate 退回老办法从 https 拉)
'use strict';
const { spawnSync } = require('child_process');
const hostsOf = r => (r.st === 'atonly' ? [r.dom] : ['www.' + r.dom, r.dom]);
module.exports = function remoteDup(rows, others, th, hashes) {
  const body = JSON.stringify({ th, hashes: !!hashes,
    mine: rows.flatMap(r => hostsOf(r).map(host => ({ host, dom: r.dom, kw: r.kw }))),
    old: others.flatMap(r => hostsOf(r).map(host => ({ host, dom: r.dom, kw: r.kw }))) });
  const x = spawnSync('ssh', ['-i', require('./pkg_config').KEY, '-p', require('./pkg_config').PORT, '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=20', require('./pkg_config').HOST, 'node /www/premium-build/landing/dup_remote.js'],
    { input: body, maxBuffer: 256e6, timeout: 600000, encoding: 'utf8' });
  try { return JSON.parse(x.stdout); } catch (e) { console.log('  (服务器比重复失败,改回从网上拉:', (x.stderr || x.error || '').toString().slice(0, 200), ')'); return null; }
};
// 12-17 拉线上所有页面的汉字串(去品牌词),生成新站时本机比 → { host: zhText }
module.exports.dump = function (others) {
  const body = JSON.stringify({ dump: true, old: others.flatMap(r => hostsOf(r).map(host => ({ host, dom: r.dom, kw: r.kw }))) });
  const x = spawnSync('ssh', ['-i', require('./pkg_config').KEY, '-p', require('./pkg_config').PORT, '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=20', require('./pkg_config').HOST, 'node /www/premium-build/landing/dup_remote.js'],
    { input: body, maxBuffer: 512e6, timeout: 900000, encoding: 'utf8' });
  return JSON.parse(x.stdout);
};
