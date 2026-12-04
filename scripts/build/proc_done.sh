#!/bin/bash
# 对已写完且校验OK、尚未构建的站: 渲染短片(视频站)+构建
cd "{{WORKDIR}}/建站批量/batch_37"
export PYTHONUTF8=1
TODO=$(python - <<'PY'
import json,os,subprocess,sys
p=json.load(open('plan.json',encoding='utf-8'))
out=[]
for x in p:
    d='sites/%s/'%x['key']
    if os.path.exists(d+'content.json') and not os.path.exists(d+'build/index.html'):
        s='validate_comic32.py' if x['type']=='comic' else 'validate_video32.py'
        r=subprocess.run([sys.executable,s,x['key']],capture_output=True,text=True,encoding='utf-8')
        if r.stdout.split('\n')[0].endswith(' OK'): out.append(x['key'])
print(','.join(out))
PY
)
echo "待构建: $TODO"
[ -z "$TODO" ] && exit 0
python "{{SKILL_DIR}}/scripts/pipeline/render_media.py" --batch 37 --only "$TODO" --workers 3 2>&1 | tail -1
python rebuild32.py "$TODO" 2>&1 | tail -3
