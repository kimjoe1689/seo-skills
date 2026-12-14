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
NOAD_LIST=${NOAD_LIST:-/root/no_ad_1000.txt}
CHECK_HTTP=${CHECK_HTTP:-1}
TS=$(date +%Y%m%d_%H%M%S)
BK=$PKG/bak; mkdir -p "$BK"
REL=$WWW/.seo_releases; STG=$WWW/.seo_stage
mkdir -p "$REL" "$STG"
NGT_LOG=$PKG/nginx_t.log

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

has_cert() { # dir host [root]
  local pem=$CERT/$1/fullchain.pem
  [ -s "$pem" ] || return 1
  command -v openssl >/dev/null 2>&1 || return 0
  local san; san=$(openssl x509 -in "$pem" -noout -ext subjectAltName 2>/dev/null) || return 1
  echo "$san" | grep -q "DNS:$2" || return 1
  [ -z "${3:-}" ] || echo "$san" | grep -q "DNS:$3" || return 1
  openssl x509 -in "$pem" -noout -checkend 86400 >/dev/null 2>&1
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
  if [ "$pre" = www ] || [ "$pre" = @ ]; then has_cert "$dir" "$host" "$root" || NEED_CERT="$NEED_CERT $pre:$host:$root:$dir"
  else has_cert "$dir" "$host" || NEED_CERT="$NEED_CERT $pre:$host:$root:$dir"; fi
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
    if [ -x "$ACME" ]; then
      if [ "$pre" = www ] || [ "$pre" = @ ]; then doms="-d $root -d $host"; else doms="-d $host"; fi
      $ACME --issue $doms --webroot "$WWW/$dir" --keylength 2048 --server letsencrypt >"$PKG/acme_$dir.log" 2>&1
      main=${doms#-d }; main=${main%% *}
      $ACME --install-cert -d "$main" --key-file "$CERT/$dir/privkey.pem" --fullchain-file "$CERT/$dir/fullchain.pem" >/dev/null 2>&1
    fi
    if { [ "$pre" = www ] || [ "$pre" = @ ]; } && has_cert "$dir" "$host" "$root"; then :;
    elif [ "$pre" != www ] && [ "$pre" != @ ] && has_cert "$dir" "$host"; then :;
    else NOCERT="$NOCERT$host "; fi
  done
fi

# ---------------------------------------------------------------- 3. stage, verify, vhost, swap
DONE=""
while read -r pre host root dir; do
  [ -z "${host:-}" ] && continue
  case "$dir" in ""|*/*|.*) say "$host" FAIL "目录名异常: $dir"; continue;; esac
  if [[ "$NOCERT" == *" $host "* ]]; then say "$host" SKIP "证书签发失败（见 acme_$dir.log），未改动"; continue; fi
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
code() { curl -sk -m 15 -o /dev/null -w '%{http_code}' --resolve "$1:443:127.0.0.1" "https://$1/" 2>/dev/null; }

if [ -n "$DONE" ]; then
  reload || exit 6
  if [ "$RELOAD" = 1 ] && [ "$CHECK_HTTP" = 1 ]; then
    first=${DONE# }; first=${first%%|*}
    t0=$(date +%s)
    while [ "$(code "$first")" != 200 ] && [ $(( $(date +%s) - t0 )) -lt "$WAIT" ]; do sleep 5; done
  fi
  RB=0
  for it in $DONE; do
    IFS='|' read -r host dir old <<<"$it"
    c=200
    if [ "$CHECK_HTTP" = 1 ]; then c=$(code "$host"); fi
    if [ "$c" = 200 ]; then say "$host" OK "release=$TS"; continue; fi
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
    say "$host" ROLLBACK "上线后首页 HTTP $c，$msg"
  done
  if [ $RB = 1 ]; then reload || exit 7; fi
fi
echo "##SUMMARY ts=$TS"
