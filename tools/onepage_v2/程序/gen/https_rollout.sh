#!/bin/bash
# 批量给落地站上 https(dual @+www 不互跳,http→同host https 301)
# 用法: bash https_rollout.sh 域名1 域名2 ...
ACME=/www/wwwroot/codex-acme; mkdir -p "$ACME/.well-known/acme-challenge"
NGDIR=/www/server/panel/vhost/nginx
CERTROOT=/www/server/panel/vhost/cert
STAMP=$(date +%Y%m%d_%H%M%S); VBAK=/root/cc_landing_https_bak_$STAMP; mkdir -p "$VBAK"
DOMAINS="$@"

content_block () {  # $1=server_name $2=root
cat <<EOF
    server_name $1;
    root $2;
    index index.html;
    charset utf-8;
    gzip on; gzip_vary on; gzip_min_length 256; gzip_comp_level 5;
    gzip_types text/css application/javascript image/svg+xml application/json;
    location = /robots.txt { return 404; }
    location = /sitemap.xml { return 404; }
    location ~* \.(?:webp|avif|png|jpe?g|svg|gif|ico|css|js)\$ { expires 10m; access_log off; try_files \$uri =404; }
    location / { expires 10m; try_files \$uri \$uri/ /index.html; }
EOF
}
ssl_block () {  # $1=certdir
cat <<EOF
    ssl_certificate    $1/fullchain.pem;
    ssl_certificate_key    $1/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers EECDH+CHACHA20:EECDH+AES128:RSA+AES128:EECDH+AES256:RSA+AES256:!MD5;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
EOF
}

# ---- Stage A:写临时 80 vhost(内容 + acme 验证目录),备份原 conf ----
for d in $DOMAINS; do
  CONF=$NGDIR/$d.conf
  [ -f "$CONF" ] && cp -f "$CONF" "$VBAK/"
  {
    echo "# CC141-LANDING $d (https staging $STAMP)"
    echo "server {"; echo "    listen 80;"
    content_block "$d" "/www/wwwroot/${d}_at"
    echo "    location ^~ /.well-known/acme-challenge/ { root $ACME; default_type \"text/plain\"; try_files \$uri =404; }"
    echo "}"
    echo "server {"; echo "    listen 80;"
    content_block "www.$d" "/www/wwwroot/$d"
    echo "    location ^~ /.well-known/acme-challenge/ { root $ACME; default_type \"text/plain\"; try_files \$uri =404; }"
    echo "}"
  } > "$CONF"
done
nginx -t 2>/dev/null && nginx -s reload 2>/dev/null && echo "STAGE_A_OK ($(echo $DOMAINS|wc -w) 域)" || { echo "STAGE_A_FAIL"; exit 1; }
sleep 8

# ---- Stage B:逐域名签证+装证(容错)----
OK=""; FAIL=""
for d in $DOMAINS; do
  CERTD=$CERTROOT/$d; mkdir -p "$CERTD"
  _issue () { /root/.acme.sh/acme.sh --issue --server letsencrypt -d "$d" -d "www.$d" -w "$ACME" --keylength ec-256 --ecc >/tmp/acme_$d.log 2>&1; }
  _ok () { grep -q "Cert success\|Domains not changed\|next renewal\|BEGIN CERTIFICATE" /tmp/acme_$d.log; }
  if _issue || _ok || { sleep 10; _issue || _ok; }; then
    /root/.acme.sh/acme.sh --install-cert -d "$d" --ecc --key-file "$CERTD/privkey.pem" --fullchain-file "$CERTD/fullchain.pem" --reloadcmd "nginx -s reload" >>/tmp/acme_$d.log 2>&1
    if [ -s "$CERTD/fullchain.pem" ]; then OK="$OK $d"; else FAIL="$FAIL $d"; fi
  else FAIL="$FAIL $d"; fi
done
echo "签证成功:$OK"
[ -n "$FAIL" ] && echo "签证失败:$FAIL (这些域名保持 http,看 /tmp/acme_<域>.log)"

# ---- Stage C:给签证成功的域名写最终 vhost(80→https 301 + 443 dual);失败的回退临时A块为纯内容80 ----
for d in $OK; do
  CONF=$NGDIR/$d.conf; CERTD=$CERTROOT/$d
  {
    echo "# CC141-LANDING $d (dual @+www no-301 between hosts, https $STAMP)"
    for h in "$d" "www.$d"; do
      echo "server {"; echo "    listen 80;"; echo "    server_name $h;"
      echo "    location ^~ /.well-known/acme-challenge/ { root $ACME; default_type \"text/plain\"; try_files \$uri =404; }"
      echo "    location / { return 301 https://$h\$request_uri; }"
      echo "}"
    done
    echo "server {"; echo "    listen 443 ssl;"; echo "    http2 on;"
    content_block "$d" "/www/wwwroot/${d}_at"; ssl_block "$CERTD"
    echo "    access_log /www/wwwlogs/$d.log combined buffer=32k flush=10s;"; echo "    error_log /www/wwwlogs/$d.error.log;"; echo "}"
    echo "server {"; echo "    listen 443 ssl;"; echo "    http2 on;"
    content_block "www.$d" "/www/wwwroot/$d"; ssl_block "$CERTD"
    echo "    access_log /www/wwwlogs/www.$d.log combined buffer=32k flush=10s;"; echo "    error_log /www/wwwlogs/www.$d.error.log;"; echo "}"
  } > "$CONF"
done
# 失败域名:还原为原始备份(若有),否则保留 StageA 的纯内容80(已能访问)
for d in $FAIL; do [ -f "$VBAK/$d.conf" ] && cp -f "$VBAK/$d.conf" "$NGDIR/$d.conf"; done

if nginx -t 2>/dev/null; then nginx -s reload 2>/dev/null; echo "STAGE_C_OK"; else
  echo "STAGE_C_NGINX_FAIL 回滚本批"; for d in $DOMAINS; do [ -f "$VBAK/$d.conf" ] && cp -f "$VBAK/$d.conf" "$NGDIR/$d.conf"; done; nginx -s reload 2>/dev/null; exit 2
fi
echo "VBAK=$VBAK"
