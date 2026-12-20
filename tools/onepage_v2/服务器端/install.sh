#!/bin/bash
# 服务器端一次性安装(宝塔面板 + nginx 的 Linux 服务器,root 运行)
# 用法:把「服务器端」和「素材」两个文件夹整个传到服务器同一目录下,然后: bash 服务器端/install.sh
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd)
echo "== 1. 检查环境"
command -v node >/dev/null || { echo "缺 node(要 16 以上):宝塔软件商店装 Node.js 版本管理器,或 apt/yum 装"; exit 1; }
command -v ffmpeg >/dev/null || { echo "缺 ffmpeg:apt install -y ffmpeg 或 yum install -y ffmpeg"; exit 1; }
command -v python3 >/dev/null || { echo "缺 python3"; exit 1; }
command -v nginx >/dev/null || { echo "缺 nginx(宝塔里装)"; exit 1; }
[ -d /www/server/panel/vhost/nginx ] || { echo "没找到 /www/server/panel/vhost/nginx(需要宝塔面板的 nginx 目录结构)"; exit 1; }
[ -x /root/.acme.sh/acme.sh ] || { echo "== 装 acme.sh(上 https 证书用)"; curl -fsSL https://get.acme.sh | sh -s email=admin@example.com; }
node -v; ffmpeg -version | head -1
echo "== 2. 建目录"
mkdir -p /www/premium-build/landing /www/premium-build/images /root/cc_landing /www/wwwroot/codex-acme/.well-known/acme-challenge
echo "== 3. 放图片素材(约 440MB)"
[ -f "$HERE/素材/images_wl.tar" ] && tar xf "$HERE/素材/images_wl.tar" -C /www/premium-build/images
[ -f "$HERE/素材/landing_imgs.tar" ] && tar xf "$HERE/素材/landing_imgs.tar" -C /www/premium-build/landing
echo "== 4. 放查重脚本"
cp -f "$HERE/服务器端/dup_remote.js" /www/premium-build/landing/dup_remote.js
echo "== 5. 核对"
echo "真人图 $(wc -l < /www/premium-build/images/_wl_big.txt) 张 | 漫画封面 $(ls /www/premium-build/landing/_covers | wc -l) | 横版图 $(ls /www/premium-build/landing/_land | wc -l) | 首屏剧照 $(ls /www/premium-build/landing/_xtasy | wc -l)"
nginx -t && echo "INSTALL_OK 服务器端装好了"
