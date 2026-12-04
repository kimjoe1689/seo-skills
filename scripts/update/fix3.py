import os,re,json,difflib,sys,shutil
exec(open('/root/cmp2.py').read().split("B='/root")[0])
exec(open("/root/card.py").read())
B='/root/static_update_bak/batch-2026-11-30/'
def info(c):
    f=lambda p:(re.search(p,c,re.S) or [None,None])[1]
    return dict(href=f(r'href="([^"]+)"'),t=f(r'data-t="([^"]+)"') or f(r'title="([^"]+)"'),cat=f(r'data-cat="([^"]+)"'),img=f(r'<img src="([^"]+)"'),date=f(r'(\d{4}-\d{2}-\d{2})'),tail=' · 最近更新' if '· 最近更新' in c else '')
for ld in sys.argv[1:]:
    a=B+ld+'/index.html'; b='/www/wwwroot/'+ld+'/index.html'
    ha=open(a,encoding='utf-8').read(); hb=open(b,encoding='utf-8').read()
    SA,SC=seq(a),seq(b)
    ops=[o for o in difflib.SequenceMatcher(None,[x[:2] for x in SA],[x[:2] for x in SC],autojunk=False).get_opcodes() if o[0]=='replace']
    reps=[]
    for op,i1,i2,j1,j2 in ops:
        for k in range(min(i2-i1,j2-j1)):
            os_,oe=card(ha,SA[i1+k][0],SA[i1+k][2]); ns,ne=card(hb,SC[j1+k][0],SC[j1+k][2])
            old=ha[os_:oe]; o=info(old); n=info(hb[ns:ne])
            c=old.replace(o['href'],n['href']).replace(o['t'],n['t'])
            if o['cat'] and n['cat']: c=c.replace(o['cat'],n['cat'])
            if o['img'] and n['img']: c=c.replace(o['img'],n['img'])
            if o['date'] and n['date']: c=c.replace(o['date'],n['date'])
            if n['tail'] and n['date']: c=re.sub(re.escape(n['date'])+r'(</\w+>)?',lambda m:m.group(0)+n['tail'],c,count=1)
            reps.append((ns,ne,c))
    for ns,ne,c in sorted(reps,reverse=True): hb=hb[:ns]+c+hb[ne:]
    if reps:
        shutil.copy2(b,b+'.bak_fix1130'); open(b,'w',encoding='utf-8').write(hb); os.system('chown www:www '+b)
    print(ld,'fixed',len(reps))
