export CFT="${CF_API_TOKEN:?先 export CF_API_TOKEN=令牌 和 CF_ACCOUNT_ID=账户ID}"
for i in $(seq 1 30); do
  python switch.py 15 > switch_w$i.log 2>&1
  if grep -q "edge bad: \[\]" switch_w$i.log || ! grep -q "^wave \[.\+\]" switch_w$i.log; then :; else echo STOP_BAD wave $i; exit 1; fi
  if ! grep -q "^wave \['" switch_w$i.log; then python prep.py >> prep.log 2>&1; python switch.py 15 > switch_x$i.log 2>&1; grep -q "^wave \['" switch_x$i.log || { echo ALLDONE; exit 0; }; fi
done
