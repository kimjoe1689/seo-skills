#!/bin/bash
# Atomic, fail-closed static-site deploy. Runs ON the server: bash atomic_deploy.sh <PKG_DIR>
#
# PKG_DIR (uploaded by deploy_atomic.py):
#   sites.txt              one line per site: "<prefix> <host> <root_domain> <dir>"
#   sites/<host>/...       the built site
#   manifests/<host>.json  {relative_path: size} captured before upload
#   confs/<dir>.conf       vhost rendered by nginx_conf.py (#BR#/#LIM#/#NOAD# markers)
#   limits.conf            http-level limit zones
#   stage_check.py         same self-check that ran locally
#
# Guarantees:
#   * the server config is never left broken: baseline `nginx -t` must pass before anything is touched;
#     each vhost is swapped in alone, tested, and restored on failure; one reload (HUP) at the end.
#   * a site directory is replaced with renameat2(RENAME_EXCHANGE) - one atomic syscall - so visitors
#     see either the old or the new release, never a half-copied tree; the old one is kept for rollback.
#   * after the reload every site must answer 200 on / from the origin, otherwise its directory and
#     vhost are rolled back automatically.
# Output: lines "##SITE <host> <OK|FAIL|ROLLBACK|SKIP> <detail>" plus "##SUMMARY".
set -u
PKG=${1:?usage: atomic_deploy.sh PKG_DIR}
WWW=${WWW:-/www/wwwroot}
VH=${VH:-/www/server/panel/vhost/nginx}
CERT=${CERT:-/www/server/panel/vhost/cert}
NGINX_BIN=${NGINX_BIN:-nginx}  # not "NGINX": nginx reads that env var as inherited sockets
ACME=${ACME:-/root/.acme.sh/acme.sh}
PY=${PY:-python3}
OWNER=${OWNER-www:www}
KEEP=${KEEP:-3}
RELOAD=${RELOAD:-1}
WAIT=${WAIT:-300}
NOAD_LIST=${NOAD_LIST:-/root/no_ad_1000.txt}  # legacy sub_filter marker list (old servers)
# Server-wide s2s ad injection (s2s_sub_filter.conf, Lua) skips hosts listed here; the list is read by
# init_by_lua, so it only takes effect on reload. A deployed site that is not listed gets the injected
# script on mobile and is redirected away. NOAD_AUTO=1 adds every switched site (root + www) before the HUP.
NOAD_HOSTS=${NOAD_HOSTS:-/www/server/nginx/conf/s2s_no_ad_hosts.txt}
NOAD_AUTO=${NOAD_AUTO:-1}
UA_M='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
UA_D='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
CHECK_HTTP=${CHECK_HTTP:-1}
TS=$(date +%Y%m%d_%H%M%S)
BK=$PKG/bak; mkdir -p "$BK"
trap 'rm -f "$PKG/acme_dns.env"' EXIT  # DNS API credentials never outlive the run
REL=$WWW/.seo_releases; STG=$WWW/.seo_stage
mkdir -p "$REL" "$STG"
NGT_LOG=$PKG/nginx_t.log
PENDING=${PENDING:-/root/seo_cert_pending.txt}  # read by seo_cert_retry.sh (hourly certbot retries, never self-signed)

say() { echo "##SITE $1 $2 ${3:-}"; }
ngt() { $NGINX_BIN -t >"$NGT_LOG" 2>&1; }
ngt_tail() { tail -2 "$NGT_LOG" | tr '\n' ' '; }

case "$WWW" in /*/?*) ;; *) echo "##FATAL WWW 路径异常: $WWW"; exit 2;; esac

# ---------------------------------------------------------------- 0. baseline
if ! ngt; then
  echo "##FATAL 服务器现有 nginx 配置本身未通过 nginx -t，不做任何改动: $(ngt_tail)"; exit 3
fi

# ---------------------------------------------------------------- 1. feature probes
H2NEW=0
NV=$($NGINX_BIN -v 2>&1 | sed -n 's#.*nginx/\([0-9.]*\).*#\1#p')
if [ -n "$NV" ] && [ "$(printf '%s\n1.25.1\n' "$NV" | sort -V | head -1)" = "1.25.1" ]; then H2NEW=1; fi
BR=0
if $NGINX_BIN -V 2>&1 | grep -qE -- '--add-module=[^ ]*brotli'; then BR=1;
elif $NGINX_BIN -T 2>/dev/null | grep -qE '^[[:space:]]*load_module[^;]*brotli'; then BR=1; fi
LIM=0
if $NGINX_BIN -T 2>/dev/null | grep -qF "include $VH/*.conf"; then
  LF=$VH/0.seo_limits.conf
  [ -f "$LF" ] && cp -p "$LF" "$BK/0.seo_limits.conf"
  cp "$PKG/limits.conf" "$LF"
  if ngt; then LIM=1; else
    if [ -f "$BK/0.seo_limits.conf" ]; then cp -p "$BK/0.seo_limits.conf" "$LF"; else rm -f "$LF"; fi
    ngt || { echo "##FATAL 恢复限流配置后 nginx -t 仍失败: $(ngt_tail)"; exit 4; }
    echo "##NOTE 限流配置未通过 nginx -t，已撤回，本次不启用 limit_req/limit_conn"
  fi
fi
echo "##FEATURES nginx=$NV http2_on=$H2NEW brotli=$BR limits=$LIM"

adapt() { # conf host root
  local f=$1 r=$3
  if [ $H2NEW = 0 ]; then sed -i -e 's/listen 443 ssl;/listen 443 ssl http2;/' -e '/^[[:space:]]*http2 on;/d' "$f"; fi
  if [ $BR = 1 ]; then sed -i 's/^\([[:space:]]*\)#BR# /\1/' "$f"; else sed -i '/#BR# /d' "$f"; fi
  if [ $LIM = 1 ]; then sed -i 's/^\([[:space:]]*\)#LIM# /\1/' "$f"; else sed -i '/#LIM# /d' "$f"; fi
  if [ -f "$NOAD_LIST" ] && grep -qxF "$r" "$NOAD_LIST"; then sed -i 's/^\([[:space:]]*\)#NOAD# /\1/' "$f"; else sed -i '/#NOAD# /d' "$f"; fi
}

# Formal certificates only. A certificate counts as present when ALL hold:
#   leaf is not self-signed (issuer != subject), chains to a trusted CA (system store, or $CA_FILE for tests),
#   private key matches, SAN covers every host, valid for > CERT_MIN_DAYS more days.
# Nothing in this skill ever generates a self-signed certificate; a failing one is re-issued via ACME.
CERT_WHY=""
has_cert() { # dir host [root]
  local pem=$CERT/$1/fullchain.pem key=$CERT/$1/privkey.pem
  CERT_WHY="无证书"
  [ -s "$pem" ] && [ -s "$key" ] || return 1
  command -v openssl >/dev/null 2>&1 || { CERT_WHY="服务器缺 openssl，无法校验"; return 1; }
  local subj iss san h
  subj=$(openssl x509 -in "$pem" -noout -subject -nameopt RFC2253 2>/dev/null) || { CERT_WHY="证书无法解析"; return 1; }
  iss=$(openssl x509 -in "$pem" -noout -issuer -nameopt RFC2253 2>/dev/null)
  [ "${subj#subject=}" = "${iss#issuer=}" ] && { CERT_WHY="自签名证书"; return 1; }
  openssl verify ${CA_FILE:+-CAfile "$CA_FILE"} -untrusted "$pem" "$pem" >/dev/null 2>&1 || { CERT_WHY="证书链不受信任"; return 1; }
  [ "$(openssl x509 -in "$pem" -noout -pubkey 2>/dev/null | openssl sha256)" = "$(openssl pkey -in "$key" -pubout 2>/dev/null | openssl sha256)" ] \
    || { CERT_WHY="私钥与证书不匹配"; return 1; }
  san=$(openssl x509 -in "$pem" -noout -ext subjectAltName 2>/dev/null | tr -d ' ' | tr ',' '\n')
  for h in "$2" ${3:+"$3"}; do echo "$san" | grep -qxF "DNS:$h" || { CERT_WHY="证书不含 $h"; return 1; }; done
  openssl x509 -in "$pem" -noout -checkend $(( ${CERT_MIN_DAYS:-7} * 86400 )) >/dev/null 2>&1 || { CERT_WHY="证书 ${CERT_MIN_DAYS:-7} 天内过期"; return 1; }
  CERT_WHY=""
}

issue_cert() { # pre host root dir -> 0 when a formal certificate is installed
  local pre=$1 host=$2 root=$3 dir=$4 doms main log=$PKG/acme_$4.log
  if [ "$pre" = www ] || [ "$pre" = @ ]; then doms="-d $host -d $root"; else doms="-d $host"; fi
  main=$host
  if [ -x "$ACME" ]; then
    local mode="--webroot $WWW/$dir"
    if [ -n "${ACME_DNS:-}" ]; then  # DNS-01: provider hook such as dns_ali / dns_cf / dns_dp, credentials from acme_dns.env
      mode="--dns $ACME_DNS"
      [ -n "${ACME_DNS_SLEEP:-}" ] && mode="$mode --dnssleep $ACME_DNS_SLEEP"
    fi
    [ -n "${ACME_EMAIL:-}" ] && $ACME --register-account -m "$ACME_EMAIL" --server letsencrypt >/dev/null 2>&1
    (
      if [ -n "${ACME_DNS:-}" ] && [ -f "$PKG/acme_dns.env" ]; then set -a; . "$PKG/acme_dns.env"; set +a; fi
      $ACME --issue $doms $mode --keylength 2048 --server letsencrypt
      rc=$?; [ $rc = 0 ] || [ $rc = 2 ] || exit $rc   # 2 = still valid, nothing to renew
      $ACME --install-cert -d "$main" --key-file "$CERT/$dir/privkey.pem" --fullchain-file "$CERT/$dir/fullchain.pem" \
        --reloadcmd "$NGINX_BIN -t && $NGINX_BIN -s reload"
    ) >"$log" 2>&1
  elif command -v certbot >/dev/null 2>&1 && { [ -n "${CERTBOT_EMAIL:-}" ] || [ "${CERTBOT:-0}" = 1 ]; }; then
    # certbot from the distro (EPEL): webroot HTTP-01; links point at /etc/letsencrypt/live so renewals take effect
    local who="--register-unsafely-without-email"; [ -n "${CERTBOT_EMAIL:-}" ] && who="-m $CERTBOT_EMAIL"
    certbot certonly --webroot -w "$WWW/$dir" $doms --cert-name "$main" $who --agree-tos --non-interactive \
      --keep-until-expiring --key-type rsa --rsa-key-size 2048 --deploy-hook "$NGINX_BIN -t && $NGINX_BIN -s reload" >"$log" 2>&1 \
      && [ -s "/etc/letsencrypt/live/$main/fullchain.pem" ] \
      && rm -f "$CERT/$dir/fullchain.pem" "$CERT/$dir/privkey.pem" \
      && ln -s "/etc/letsencrypt/live/$main/fullchain.pem" "$CERT/$dir/fullchain.pem" \
      && ln -s "/etc/letsencrypt/live/$main/privkey.pem" "$CERT/$dir/privkey.pem"
  else
    echo "既没有 $ACME，也没有可用的 certbot（需 CERTBOT=1 或 CERTBOT_EMAIL）" >"$log"
  fi
  chmod 600 "$CERT/$dir/privkey.pem" 2>/dev/null
  if [ "$pre" = www ] || [ "$pre" = @ ]; then has_cert "$dir" "$host" "$root"; else has_cert "$dir" "$host"; fi
}

exchange() { # a b -> atomically swap two paths (same filesystem)
  $PY - "$1" "$2" <<'PYEOF'
import ctypes, os, sys
try:
    libc = ctypes.CDLL(None, use_errno=True)
    fn = libc.renameat2
except (OSError, AttributeError):
    sys.exit(2)
AT_FDCWD, RENAME_EXCHANGE = -100, 2
r = fn(AT_FDCWD, os.fsencode(sys.argv[1]), AT_FDCWD, os.fsencode(sys.argv[2]), RENAME_EXCHANGE)
sys.exit(0 if r == 0 else 3)
PYEOF
}

swap_in() { # staged live -> prints old-release path (or "-" for a new site); returns 0/1
  local s=$1 p=$2 old=$3
  if [ ! -e "$p" ]; then mv "$s" "$p" && echo "-" && return 0; return 1; fi
  if exchange "$s" "$p"; then mv "$s" "$old" && echo "$old" && return 0; fi
  # renameat2 unavailable (old kernel/glibc/filesystem): two renames, microseconds apart
  mv "$p" "$old" && mv "$s" "$p" && echo "$old" && echo "##NOTE $p 用两次 rename 切换（内核不支持原子交换）" >&2 && return 0
  [ -e "$p" ] || mv "$old" "$p"
  return 1
}

restore_conf() { # dir
  if [ -f "$BK/$1.conf" ]; then cp -p "$BK/$1.conf" "$VH/$1.conf"; else rm -f "$VH/$1.conf"; fi
}

# ---------------------------------------------------------------- 2. certificates for new hosts
NEED_CERT=""
while read -r pre host root dir; do
  [ -z "${host:-}" ] && continue
  if [ "$pre" = www ] || [ "$pre" = @ ]; then has_cert "$dir" "$host" "$root"; else has_cert "$dir" "$host"; fi \
    || { NEED_CERT="$NEED_CERT $pre:$host:$root:$dir"; echo "##NOTE $host 需要签发证书：$CERT_WHY"; }
done < "$PKG/sites.txt"
NOCERT=" "
if [ -n "$NEED_CERT" ]; then
  TMPS=""
  for it in $NEED_CERT; do
    IFS=: read -r pre host root dir <<<"$it"
    mkdir -p "$WWW/$dir/.well-known/acme-challenge" "$CERT/$dir"
    if [ ! -f "$VH/$dir.conf" ]; then
      names=$host; { [ "$pre" = www ] || [ "$pre" = @ ]; } && names="$root $host"
      printf 'server {\n    listen 80;\n    server_name %s;\n    location ^~ /.well-known/acme-challenge/ { root %s/%s; allow all; }\n    location / { return 404; }\n}\n' "$names" "$WWW" "$dir" > "$VH/$dir.conf"
      TMPS="$TMPS $dir"
    fi
  done
  if [ -n "$TMPS" ]; then
    if ngt; then
      [ "$RELOAD" = 1 ] && { $NGINX_BIN -s reload; sleep 10; }
    else
      for d in $TMPS; do rm -f "$VH/$d.conf"; done
      ngt; echo "##NOTE 临时 80 端口 vhost 未通过 nginx -t，已撤回"
    fi
  fi
  for it in $NEED_CERT; do
    IFS=: read -r pre host root dir <<<"$it"
    issue_cert "$pre" "$host" "$root" "$dir" || { NOCERT="$NOCERT$host "; echo "##NOTE $host 证书未就绪（$CERT_WHY），该站跳过，已记入 $PENDING 等待重试"
      grep -qxF "$root" "$PENDING" 2>/dev/null || echo "$root" >>"$PENDING"; }
  done
fi

# ---------------------------------------------------------------- 3. stage, verify, vhost, swap
DONE=""
while read -r pre host root dir; do
  [ -z "${host:-}" ] && continue
  case "$dir" in ""|*/*|.*) say "$host" FAIL "目录名异常: $dir"; continue;; esac
  if [[ "$NOCERT" == *" $host "* ]]; then say "$host" SKIP "没有正式证书（见 acme_$dir.log），未改动"; continue; fi
  SRC=$PKG/sites/$host; P=$WWW/$dir; S=$STG/$dir.$TS
  if [ ! -d "$SRC" ]; then say "$host" FAIL "包里没有站点目录"; continue; fi
  out=$($PY "$PKG/stage_check.py" "$SRC" --manifest "$PKG/manifests/$host.json" 2>&1) || { say "$host" FAIL "自检未过: $(echo "$out" | sed -n 2p)"; continue; }
  rm -rf "$S"; mkdir -p "$S"
  cp -a "$SRC/." "$S/"
  if [ -d "$P" ]; then  # keep what lives only on the server: ACME, IndexNow keys, Bing auth, panel ini
    [ -d "$P/.well-known" ] && [ ! -e "$S/.well-known" ] && cp -a "$P/.well-known" "$S/"
    for f in "$P"/*.txt "$P/BingSiteAuth.xml" "$P/.user.ini"; do
      [ -f "$f" ] || continue
      b=$(basename "$f")
      if [ "$b" = BingSiteAuth.xml ] || [ "$b" = .user.ini ] || [[ "$b" =~ ^[0-9a-f]{32}\.txt$ ]]; then
        [ -e "$S/$b" ] || cp -p "$f" "$S/$b"
      fi
    done
  fi
  [ -n "$OWNER" ] && chown -R "$OWNER" "$S" 2>/dev/null
  find "$S" -type d -exec chmod 755 {} + ; find "$S" -type f -exec chmod 644 {} +
  out=$($PY "$PKG/stage_check.py" "$S" 2>&1) || { rm -rf "$S"; say "$host" FAIL "暂存目录复检未过: $(echo "$out" | sed -n 2p)"; continue; }

  [ -f "$VH/$dir.conf" ] && cp -p "$VH/$dir.conf" "$BK/$dir.conf"
  cp "$PKG/confs/$dir.conf" "$PKG/confs/$dir.conf.final"; adapt "$PKG/confs/$dir.conf.final" "$host" "$root"
  cp "$PKG/confs/$dir.conf.final" "$VH/$dir.conf"
  if ! ngt; then
    err=$(ngt_tail); restore_conf "$dir"
    ngt || { echo "##FATAL 回滚 $dir.conf 后 nginx -t 仍失败: $(ngt_tail)"; exit 5; }
    rm -rf "$S"; say "$host" FAIL "nginx -t 未通过，已还原该站配置: $err"; continue
  fi

  mkdir -p "$REL/$dir"
  old=$(swap_in "$S" "$P" "$REL/$dir/$TS") || { restore_conf "$dir"; ngt; rm -rf "$S"; say "$host" FAIL "目录切换失败，已还原配置"; continue; }
  DONE="$DONE $host|$dir|$old"
  # prune by release name (timestamp), never by mtime: cp -a keeps build-time mtimes.
  # The release just retired ($old) is the rollback target and is always kept.
  for d in $(ls -1d "$REL/$dir"/* 2>/dev/null | sort -r | tail -n +$((KEEP + 1))); do
    [ "$d" = "$old" ] && continue
    chattr -i "$d/.user.ini" 2>/dev/null; rm -rf "$d"
  done
done < "$PKG/sites.txt"

# ---------------------------------------------------------------- 4. one reload, then verify or roll back
noad_add() { # host... -> appends the missing host names to $NOAD_HOSTS (backup first); takes effect on the next reload
  [ "$NOAD_AUTO" = 1 ] || return 0
  if [ ! -f "$NOAD_HOSTS" ]; then
    grep -rqs 's2s_no_ad_hosts' "$(dirname "$NOAD_HOSTS")" && touch "$NOAD_HOSTS" \
      || { echo "##NOTE 服务器没有 s2s 广告注入（未找到 $NOAD_HOSTS），无需加免广告名单"; return 0; }
  fi
  cp -p "$NOAD_HOSTS" "$BK/s2s_no_ad_hosts.txt.$TS"
  [ -s "$NOAD_HOSTS" ] && [ -n "$(tail -c1 "$NOAD_HOSTS")" ] && echo >> "$NOAD_HOSTS"
  local n=0 h
  for h in "$@"; do
    h=$(echo "$h" | tr 'A-Z' 'a-z')
    grep -qxF "$h" "$NOAD_HOSTS" || { echo "$h" >> "$NOAD_HOSTS"; n=$((n + 1)); }
  done
  echo "##NOTE 免广告名单新增 $n 个主机名（$NOAD_HOSTS，原文件备份 $BK/s2s_no_ad_hosts.txt.$TS）"
}
noad_check() { # host -> 0 when the mobile home page is byte-identical to the desktop one (nothing injected)
  local h=$1 m d
  m=$(curl -s ${CA_FILE:+--cacert "$CA_FILE"} -m 15 -A "$UA_M" --resolve "$h:443:127.0.0.1" "https://$h/" 2>/dev/null | md5sum)
  d=$(curl -s ${CA_FILE:+--cacert "$CA_FILE"} -m 15 -A "$UA_D" --resolve "$h:443:127.0.0.1" "https://$h/" 2>/dev/null | md5sum)
  [ "$m" = "$d" ]
}
reload() {
  [ "$RELOAD" = 1 ] || return 0
  ngt || { echo "##FATAL 重载前 nginx -t 失败: $(ngt_tail)"; return 1; }
  local pid old t0 busy p
  pid=$(ps -eo pid,args 2>/dev/null | awk '/nginx: master process/ && !/awk/ {print $1; exit}')
  if [ -z "$pid" ]; then $NGINX_BIN -s reload; sleep 3; return 0; fi
  old=$(ps -o pid= --ppid "$pid" 2>/dev/null)
  kill -HUP "$pid"
  # Wait until no worker of the previous generation still accepts connections, otherwise the
  # post-reload check could be answered by the old configuration (big nginx can take minutes).
  t0=$(date +%s)
  while :; do
    busy=0
    for p in $old; do
      ps -o args= -p "$p" 2>/dev/null | grep -q 'worker process$' && busy=1
    done
    [ $busy = 0 ] && break
    if [ $(( $(date +%s) - t0 )) -ge "$WAIT" ]; then echo "##NOTE 旧 worker ${WAIT}s 内未退出，继续检查"; break; fi
    sleep 1
  done
}
# Origin checks run with TLS verification ON (no -k): a self-signed/untrusted/mismatched cert reads as failure.
code() { curl -s ${CA_FILE:+--cacert "$CA_FILE"} -m 15 -o /dev/null -w '%{http_code}' --resolve "$1:443:127.0.0.1" "https://$1/" 2>/dev/null; }
hop() { # url -> "code location" for one request, answered by this server
  local h=${1#*://}; h=${h%%/*}; local port=80; case $1 in https:*) port=443;; esac
  curl -s ${CA_FILE:+--cacert "$CA_FILE"} -m 15 -o /dev/null -w '%{http_code} %{redirect_url}' --resolve "$h:$port:127.0.0.1" "$1" 2>/dev/null
}
check_site() { # host -> prints the reason and returns 1 when the release is not acceptable
  local h=$1 c u r list want="https://$1/"
  c=$(code "$h"); [ "$c" = 200 ] || { echo "https://$h/ 返回 $c（已校验证书）"; return 1; }
  if [[ $h == www.* ]]; then list="http://${h#www.}/ http://$h/ https://${h#www.}/"; else list="http://$h/"; fi
  for u in $list; do
    r=$(hop "$u"); [ "$r" = "301 $want" ] || { echo "$u 得到「$r」，应一跳 301 到 $want"; return 1; }
  done
}

if [ -n "$DONE" ]; then
  NH=""
  for it in $DONE; do
    h=${it%%|*}; NH="$NH $h"; [[ $h == www.* ]] && NH="$NH ${h#www.}"
  done
  noad_add $NH
  reload || exit 6
  if [ "$RELOAD" = 1 ] && [ "$CHECK_HTTP" = 1 ]; then
    first=${DONE# }; first=${first%%|*}
    t0=$(date +%s)
    while [ "$(code "$first")" != 200 ] && [ $(( $(date +%s) - t0 )) -lt "$WAIT" ]; do sleep 5; done
  fi
  RB=0
  for it in $DONE; do
    IFS='|' read -r host dir old <<<"$it"
    why=""
    if [ "$CHECK_HTTP" = 1 ]; then why=$(check_site "$host") && why=""; fi
    if [ -z "$why" ]; then
      say "$host" OK "release=$TS"
      if [ "$CHECK_HTTP" = 1 ] && [ "$RELOAD" = 1 ] && [ -f "$NOAD_HOSTS" ]; then
        if noad_check "$host"; then echo "##NOAD $host ok"; else echo "##NOAD $host FAIL 手机 UA 首页与电脑 UA 不一致（仍被注入广告/跳转，检查 $NOAD_HOSTS）"; fi
      fi
      continue
    fi
    P=$WWW/$dir
    if [ "$old" != "-" ] && [ -d "$old" ]; then
      if exchange "$old" "$P"; then mv "$old" "$old.failed"; else mv "$P" "$old.failed" && mv "$old" "$P"; fi
      msg="已回滚目录和配置"
    elif [ "$old" = "-" ]; then
      mv "$P" "$REL/$dir/$TS.failed" 2>/dev/null; msg="新站，已撤下目录并还原配置"
    else
      msg="上一版目录不存在，保留新目录，只还原配置"
    fi
    restore_conf "$dir"; RB=1
    say "$host" ROLLBACK "上线验收未过：$why；$msg"
  done
  if [ $RB = 1 ]; then reload || exit 7; fi
fi
echo "##SUMMARY ts=$TS"
