import os,re,json,difflib,sys
exec(open('/root/cmp2.py').read().split("B='/root")[0])
def card(h,anc,href):
    i=h.find('href="%s"'%href)
    t=re.compile(r'<(\w+)[^>]*class="%s"'%re.escape(anc))
    s=max(m.start() for m in t.finditer(h[:i])); tag=t.match(h,s).group(1)
    d=0
    for m in re.finditer(r'<(/?)%s\b[^>]*>'%tag,h[s:]):
        d+=-1 if m.group(1) else 1
        if d==0: return s,s+m.end()
B='/root/static_update_bak/batch-2026-11-30/'
for ld in sys.argv[1:]:
    a=B+ld+'/index.html'; b='/www/wwwroot/'+ld+'/index.html'
    SA,SC=seq(a),seq(b); A=[x[:2] for x in SA]; C=[x[:2] for x in SC]
    for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,A,C,autojunk=False).get_opcodes():
        if op in('replace','delete'):
            ha=open(a,encoding='utf-8').read(); hb=open(b,encoding='utf-8').read()
            print('==',ld,op,SA[i1:i2],SC[j1:j2])
            s,e=card(ha,SA[i1][0],SA[i1][2]); print('OLD',re.sub(r'\s+',' ',ha[s:e])[:600])
            if j2>j1: s,e=card(hb,SC[j1][0],SC[j1][2]); print('NEW',re.sub(r'\s+',' ',hb[s:e])[:600])
