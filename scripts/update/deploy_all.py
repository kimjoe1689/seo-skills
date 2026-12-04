# -*- coding: utf-8 -*-
"""批量部署静态站补丁到66服务器(一次SSH流式上传)。
用法: python deploy_all.py <sites.txt: 每行 "batch key">  [--push]
流程: 对每站 diff(build, build_patch) -> 备份线上被改文件 -> tar流上传 -> chown -> 线上校验 -> (--push)向Bing/Yandex推IndexNow"""

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
from seo_config import WORKDIR, SERVER_IP, SSH_PORT, SSH_KEY, SSH, WEST_USER, WEST_API_KEY

import sys, os, re, json, hashlib, subprocess, tarfile, io, datetime

W = WORKDIR
BR = os.path.join(W, '建站批量')
K = SSH_KEY
SSH = ['ssh', '-i', K, '-p', str(SSH_PORT), '-o', 'StrictHostKeyChecking=no', 'root@' + SERVER_IP]
DAY = '2026-11-22'
listf = sys.argv[1]
PUSH = '--push' in sys.argv
ONLY = [a[7:] for a in sys.argv if a.startswith('--only=')]


def tree(d):
    r = {}
    for root, _, fs in os.walk(d):
        for f in fs:
            p = os.path.join(root, f)
            r[os.path.relpath(p, d).replace(os.sep, '/')] = hashlib.md5(open(p, 'rb').read()).hexdigest()
    return r


def root_of(key):
    k = re.sub(r'^(www|ai|mh|hk)_', lambda m: m.group(1) + '.' , key, 1)
    k = k.replace('_', '.')
    return k  # www.xxx.cn / ai.xxx.cn ...


# 线上目录: www.X -> X (apex目录); ai./mh./hk. 保持; 92yy 系列 www_92yy.. -> 92yy..
def live_dir(key):
    h = root_of(key)
    return h[4:] if h.startswith('www.') else h


sites = []
for line in open(listf, encoding='utf-8'):
    p = line.split()
    if len(p) == 2 and (not ONLY or p[1] in ONLY):
        sites.append(p)
manifest = {}
meta = {}
tarbuf = io.BytesIO()
tf = tarfile.open(fileobj=tarbuf, mode='w', format=tarfile.PAX_FORMAT)
for b, k in sites:
    sd = os.path.join(BR, 'batch_' + b, 'sites', k)
    a, p = tree(os.path.join(sd, 'build')), tree(os.path.join(sd, 'build_patch'))
    files = [f for f in p if f not in a or a[f] != p[f]]
    removed = [f for f in a if f not in p]
    assert not removed, (k, removed)
    ld = live_dir(k)
    manifest[ld] = [f for f in files if f in a]  # 需要备份的(已存在)
    spec = json.load(open(os.path.join(sd, 'new_item.json'), encoding='utf-8'))
    sx = open(os.path.join(sd, 'build_patch', 'sitemap.xml'), encoding='utf-8').read()
    base = re.search(r'<loc>(https://[^/]+)/', sx).group(1)
    newid = [f for f in files if re.match(r'(video|drama|comic)/[a-z]\d+/index.html$', f) and f not in a][0].split('/')
    meta[ld] = {'files': files, 'base': base, 'urlp': newid[0], 'newid': newid[1], 'channel': spec['channel'], 'key': k}
    for f in files:
        tf.add(os.path.join(sd, 'build_patch', f.replace('/', os.sep)), arcname=ld + '/' + f)
tf.close()
print('站点', len(sites), '文件', sum(len(v['files']) for v in meta.values()), '包大小 %.1fMB' % (len(tarbuf.getvalue()) / 1e6))

post = r'''
import json,os,sys,shutil,pwd
m=json.load(open("/tmp/deploy_meta.json",encoding="utf-8"))
bak="/root/static_update_bak/batch-%s"%m["_day"]
uid=pwd.getpwnam("www").pw_uid; gid=pwd.getpwnam("www").pw_gid
mode=sys.argv[1]
for ld,v in m.items():
    if ld.startswith("_"): continue
    root="/www/wwwroot/"+ld
    if mode=="backup":
        for f in v["exist"]:
            src=os.path.join(root,f)
            if os.path.exists(src):
                dst=os.path.join(bak,ld,f); os.makedirs(os.path.dirname(dst),exist_ok=True); shutil.copy2(src,dst)
        print("backup",ld,len(v["exist"]))
    else:
        for f in v["files"]:
            p=os.path.join(root,f)
            os.chown(p,uid,gid); os.chmod(p,0o644)
            d=os.path.dirname(p)
            while d.startswith(root) and d!=root:
                if os.stat(d).st_uid==0: os.chown(d,uid,gid)
                d=os.path.dirname(d)
        print("chown",ld,len(v["files"]))
'''
payload = {ld: {'exist': manifest[ld], 'files': meta[ld]['files']} for ld in manifest}
payload['_day'] = DAY
subprocess.run(SSH + ['cat > /tmp/deploy_meta.json && cat > /tmp/deploy_post.py'], input=(json.dumps(payload, ensure_ascii=False) + '\n__SPLIT__\n').encode(), check=False) if False else None
# 分两次小传输: 元数据 + 脚本
r = subprocess.run(SSH + ['cat > /tmp/deploy_meta.json'], input=json.dumps(payload, ensure_ascii=False).encode('utf-8'), capture_output=True)
r = subprocess.run(SSH + ['cat > /tmp/deploy_post.py && python3 /tmp/deploy_post.py backup'], input=post.encode('utf-8'), capture_output=True)
print(r.stdout.decode('utf-8', 'ignore')[-600:], r.stderr.decode('utf-8', 'ignore')[-200:] if r.returncode else '')
r = subprocess.run(SSH + ['cd /www/wwwroot && tar -xf - && python3 /tmp/deploy_post.py chown'], input=tarbuf.getvalue(), capture_output=True)
print(r.stdout.decode('utf-8', 'ignore')[-900:], 'rc=%d' % r.returncode, r.stderr.decode('utf-8', 'ignore')[-300:] if r.returncode else '')
json.dump(meta, open(os.path.join(W, '静态站更新', 'deploy_meta_%s.json' % os.path.basename(listf).split('.')[0]), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---- 线上校验 + 推送 ----
verify = r'''
import json,re,urllib.request,urllib.parse,urllib.error,ssl,os,glob
ctx=ssl.create_default_context();ctx.check_hostname=False;ctx.verify_mode=ssl.CERT_NONE
m=json.load(open("/tmp/deploy_verify.json",encoding="utf-8"))
PUSH=m.pop("_push")
def http(url,data=None,method=None):
    req=urllib.request.Request(url,data=data,method=method,headers={"User-Agent":"Mozilla/5.0","Content-Type":"application/json; charset=utf-8"})
    try:
        r=urllib.request.urlopen(req,timeout=25,context=ctx);return r.getcode(),r.read()
    except urllib.error.HTTPError as e: return e.code,b""
    except Exception as e: return 0,str(e).encode()
for ld,v in m.items():
    base=v["base"]; up=v["urlp"]; nid=v["newid"]
    detail="%s/%s/%s/"%(base,up,nid); chan="%s/channel/%s/"%(base,v["channel"])
    out=[ld]
    c,b=http(detail); out.append("detail=%s"%c)
    t=b.decode("utf-8","ignore")
    ok1=(c==200 and v["title"] in t)
    out.append("新标题=%s"%(v["title"] in t))
    c2,b2=http(base+"/"); ok2=(c2==200 and nid in b2.decode("utf-8","ignore")); out.append("home=%s 含新卡=%s 最近更新=%s"%(c2,nid in b2.decode("utf-8","ignore"),"最近更新" in b2.decode("utf-8","ignore")))
    c3,_=http(chan); c4,b4=http(base+"/sitemap.xml"); out.append("chan=%s sitemap=%s含新=%s"%(c3,c4,nid in b4.decode("utf-8","ignore")))
    img=("/img/%s.jpg"%nid); c5,_=http(base+img); out.append("img=%s"%c5)
    root="/www/wwwroot/"+ld
    key=None
    for f in glob.glob(root+"/*.txt"):
        n=os.path.basename(f)[:-4]
        if re.fullmatch(r"[0-9a-f]{32}",n) and open(f).read().strip()==n: key=n;break
    if PUSH and key and ok1 and ok2:
        loc="%s/%s.txt"%(base,key); kc,kb=http(loc)
        if kc==200 and key.encode() in kb:
            body=json.dumps({"host":base.replace("https://",""),"key":key,"keyLocation":loc,"urlList":[detail,base+"/",chan,base+"/sitemap.xml"]},ensure_ascii=False).encode()
            for nm,ep in (("Bing","https://www.bing.com/indexnow"),("Yandex","https://yandex.com/indexnow")):
                cc,_=http(ep,body,"POST"); out.append("%s=%s"%(nm,cc))
        else: out.append("key文件校验失败")
    elif PUSH: out.append("未推送(无key或校验未过)")
    print(" | ".join(out),flush=True)
'''
vm = {ld: dict(meta[ld], title=json.load(open(os.path.join(BR, 'batch_' + dict((k, b) for b, k in sites)[meta[ld]['key']], 'sites', meta[ld]['key'], 'new_item.json'), encoding='utf-8'))['title']) for ld in meta}
vm['_push'] = PUSH
subprocess.run(SSH + ['cat > /tmp/deploy_verify.json'], input=json.dumps(vm, ensure_ascii=False).encode('utf-8'))
r = subprocess.run(SSH + ['cat > /tmp/deploy_verify.py && python3 /tmp/deploy_verify.py'], input=verify.encode('utf-8'), capture_output=True, timeout=600)
print(r.stdout.decode('utf-8', 'ignore'))
if r.returncode:
    print(r.stderr.decode('utf-8', 'ignore')[-500:])
