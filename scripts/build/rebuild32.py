import os, re, subprocess, shutil, sys, json, concurrent.futures as cf
B='{{WORKDIR}}/建站批量/batch_37/'
SK='{{SKILL_DIR}}/scripts/'
plan=json.load(open(B+'plan.json',encoding='utf-8'))
only=set(sys.argv[1].split(',')) if len(sys.argv)>1 else None
env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8')
def run(p):
    k=p['key']; d=B+'sites/'+k+'/'
    shutil.rmtree(d+'build',ignore_errors=True)
    c1=['python',SK+'build_site.py','--content',d+'content.json','--assets',d+'assets','--type',p['type'],'--template-index',str(p['tpl']),'--out',d+'build']
    r1=subprocess.run(c1,capture_output=True,text=True,encoding='utf-8',errors='replace',env=env)
    if not os.path.exists(d+'build/index.html'): return k,'BUILD_FAIL',(r1.stdout+r1.stderr)[-200:]
    sys.path.insert(0,B); import fix_h1; fix_h1.fix(d+'build')
    c2=['python',SK+'check_site.py','--site',d+'build','--line',p['line'],'--type',p['type']]
    r2=subprocess.run(c2,capture_output=True,text=True,encoding='utf-8',errors='replace',env=env)
    out=r2.stdout+r2.stderr; m=re.search(r'错误数[：: ]*(\d+)',out)
    return k,('OK' if m and m.group(1)=='0' else 'CHECK_FAIL'),out.strip()[-300:]
bad=[]
with cf.ThreadPoolExecutor(6) as ex:
    for k,st,msg in ex.map(run,[p for p in plan if not only or p['key'] in only]):
        print(k,st,'' if st=='OK' else msg,flush=True)
        if st!='OK': bad.append(k)
print('完成 失败',len(bad),bad)
