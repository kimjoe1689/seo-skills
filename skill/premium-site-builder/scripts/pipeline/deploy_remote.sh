#!/bin/bash
# 在66服务器上运行。输入: /tmp/batch_hosts.txt (每行: 组 域名 根域名 IP) 和 /tmp/batch_sites.tar (每个域名一个目录)
# 组=www: 站点 www.<root>, 目录 /www/wwwroot/<root>, 根域名301到www, 证书需覆盖 root+www
# 组=hk/mh/ai: 站点 <host>, 目录 /www/wwwroot/<host>
set -u
V=/www/server/panel/vhost; CERT=$V/cert; VH=$V/nginx; ACME=/root/.acme.sh/acme.sh
TS=$(date +%Y%m%d_%H%M%S); BK=/www/backup_conf/$TS; mkdir -p $BK
STAGE=/tmp/batch_stage; rm -rf $STAGE; mkdir -p $STAGE; for f in /tmp/batch_sites_*.tar; do tar -xf $f -C $STAGE; done; rm -f /tmp/batch_sites_*.tar
CHANGED=""

mkconf_www() { # root www
  R=$1; W=$2
  NOAD=''; grep -qxF "$R" /root/no_ad_1000.txt 2>/dev/null && NOAD="sub_filter '</body>' '</body>';"  # 用户指令: 1000条名单内的域名先不加广告(覆盖66全局s2s注入)
  cat > $VH/$R.conf <<EOF
server {
    listen 80;
    server_name $R $W;
    location ^~ /.well-known/acme-challenge/ { root /www/wwwroot/$R; allow all; }
    location / { return 301 https://$W\$request_uri; }
}
server {
    listen 443 ssl;
    http2 on;
    server_name $R;
    ssl_certificate $CERT/$R/fullchain.pem;
    ssl_certificate_key $CERT/$R/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    return 301 https://$W\$request_uri;
}
server {
    listen 443 ssl;
    http2 on;
    server_name $W;
    $NOAD
    root /www/wwwroot/$R;
    charset utf-8;
    ssl_certificate $CERT/$R/fullchain.pem;
    ssl_certificate_key $CERT/$R/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 1d;
    location ~* ^/(site\.json|DEPLOY\.txt|nginx\.conf|upload\.sh)\$ { deny all; }
    location ^~ /.well-known/ { allow all; }
    location ~ /\. { deny all; }
    location ~* \.(?:webp|avif|png|jpe?g|svg|gif)\$ { expires 365d; add_header Cache-Control "public, immutable"; access_log off; try_files \$uri =404; }
    location ~* \.(?:css|js)\$ { expires 30d; add_header Cache-Control "public"; access_log off; try_files \$uri =404; }
    index index.html;
    location / {
        try_files \$uri \$uri/ =404;
    }
    access_log /www/wwwlogs/$R.log combined buffer=32k flush=10s;
    error_log /www/wwwlogs/$R.error.log;
}
EOF
}

place() { # host dir
  H=$1; D=$2; P=/www/wwwroot/$D
  case "$P" in /www/wwwroot/?*) ;; *) echo "路径异常 $P"; return 1;; esac
  mkdir -p $P
  owner=$(stat -c %U:%G $P)
  chattr -i $P/.user.ini 2>/dev/null || true
  find $P -mindepth 1 -not -path "$P/.well-known*" -not -regex ".*/[0-9a-f]\{32\}\.txt" -delete
  cp -a $STAGE/$H/. $P/
  chown -R $owner $P
  find $P -type d -exec chmod 755 {} +
  find $P -type f -exec chmod 644 {} +
}

# 新域名预置: 没有vhost的先建80端口临时vhost(供acme验证)和证书目录, 统一reload一次
NEWTMP=0
while read g h r ip; do
  [ -z "$h" ] && continue
  [ "$g" = www ] || continue
  if [ ! -f $VH/$r.conf ]; then
    mkdir -p /www/wwwroot/$r/.well-known/acme-challenge $CERT/$r
    cat > $VH/$r.conf <<EOF
server {
    listen 80;
    server_name $r $h;
    location ^~ /.well-known/acme-challenge/ { root /www/wwwroot/$r; allow all; }
    location / { return 404; }
}
EOF
    NEWTMP=1
  fi
done < /tmp/batch_hosts.txt
if [ $NEWTMP = 1 ]; then
  if nginx -t 2>&1 | tail -1 | grep -q successful; then nginx -s reload; sleep 15; else echo "临时vhost nginx -t失败"; nginx -t 2>&1 | tail -3; exit 1; fi
fi

while read g h r ip; do
  [ -z "$h" ] && continue
  if [ "$g" = www ]; then
    D=$r
    mkdir -p /www/wwwroot/$r/.well-known/acme-challenge
    if ! openssl x509 -in $CERT/$r/fullchain.pem -noout -ext subjectAltName 2>/dev/null | grep -q "DNS:$h"; then
      $ACME --issue -d $r -d $h --webroot /www/wwwroot/$r --keylength 2048 --server letsencrypt > /tmp/acme_$r.log 2>&1
      if openssl x509 -in /root/.acme.sh/${r}/fullchain.cer -noout -ext subjectAltName 2>/dev/null | grep -q "DNS:$h"; then
        cp $CERT/$r/fullchain.pem $BK/$r.fullchain.pem 2>/dev/null; cp $CERT/$r/privkey.pem $BK/$r.privkey.pem 2>/dev/null
        $ACME --install-cert -d $r --key-file $CERT/$r/privkey.pem --fullchain-file $CERT/$r/fullchain.pem > /dev/null 2>&1
        echo "[证书] $r 已签发 root+www"
      else
        echo "[证书失败] $r: $(grep -iE 'error|invalid|fail' /tmp/acme_$r.log | tail -1 | cut -c1-160)  -> 跳过部署"
        continue
      fi
    fi
    cp $VH/$r.conf $BK/$r.conf 2>/dev/null
    place $h $D && mkconf_www $r $h && CHANGED="$CHANGED $r.conf" && echo "[部署] $h"
  else
    D=$h
    cp $VH/$h.conf $BK/$h.conf 2>/dev/null
    place $h $D || continue
    f=$VH/$h.conf
    sed -i -E 's#^([[:space:]]*)index index\.php( index\.html)?;#\1index index.html;#' $f
    sed -i -E 's#try_files \$uri \$uri/ /(router|index)\.php\?\$query_string;#try_files $uri $uri/ =404;#' $f
    CHANGED="$CHANGED $h.conf"; echo "[部署] $h"
  fi
done < /tmp/batch_hosts.txt

if nginx -t 2>&1 | tail -1 | grep -q successful; then
  nginx -s reload && echo "nginx 已 reload"
else
  echo "nginx -t 失败, 回滚配置"; nginx -t 2>&1 | tail -3
  for c in $CHANGED; do [ -f $BK/$c ] && cp $BK/$c $VH/$c; done
  nginx -t 2>&1 | tail -1; exit 1
fi
sleep 8
echo "---- 本机验证 ----"
while read g h r ip; do
  [ -z "$h" ] && continue
  c=$(curl -sk -m 20 --resolve $h:443:$ip -o /tmp/_i.html -w "%{http_code}" https://$h/)
  s=$(curl -sk -m 20 --resolve $h:443:$ip -o /dev/null -w "%{http_code}" https://$h/sitemap.xml)
  n=$(curl -sk -m 20 --resolve $h:443:$ip -o /dev/null -w "%{http_code}" https://$h/not-exist-xyz)
  extra=""
  if [ "$g" = www ]; then extra=" 根域301=$(curl -sk -m 20 --resolve $r:443:$ip -o /dev/null -w '%{http_code}>%{redirect_url}' https://$r/)"; fi
  echo "$h 首页=$c sitemap=$s 随机=$n$extra"
done < /tmp/batch_hosts.txt
rm -rf $STAGE
