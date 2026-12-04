import os,re,json,difflib
from html.parser import HTMLParser
VOID={'img','br','hr','meta','link','input','source','wbr','area','col','embed','param','track'}
class P(HTMLParser):
    def __init__(s): super().__init__(); s.st=[]; s.seq=[]
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='a' and re.match(r'^/(video|drama|comic)/[^/]+/$',a.get('href') or ''):
            anc=next((c for tt,c in reversed(s.st) if c),'')
            s.seq.append((anc,a.get('class') or '',a['href']))
        if t not in VOID: s.st.append((t,a.get('class') or ''))
    def handle_endtag(s,t):
        for i in range(len(s.st)-1,-1,-1):
            if s.st[i][0]==t: del s.st[i:]; break
def seq(p):
    x=P(); x.feed(open(p,encoding='utf-8',errors='ignore').read()); return x.seq
B='/root/static_update_bak/batch-2026-11-30/'; out=[]
for ld in sorted(os.listdir(B)):
    a=B+ld+'/index.html'; b='/www/wwwroot/'+ld+'/index.html'
    if not(os.path.exists(a) and os.path.exists(b)): continue
    A=[(x[0],x[1]) for x in seq(a)]; C=[(x[0],x[1]) for x in seq(b)]
    sm=difflib.SequenceMatcher(None,A,C,autojunk=False)
    rep=[(A[i1:i2],C[j1:j2]) for op,i1,i2,j1,j2 in sm.get_opcodes() if op in('replace','delete')]
    out.append([ld,len(rep),rep[:3]])
json.dump(out,open('/root/home_slotdiff_1130.json','w'),ensure_ascii=False)
bad=[x for x in out if x[1]]
print('compared',len(out),'slot-changed',len(bad))
for x in out:
    if x[0]=='htmv3.cn': print('htmv3',x[1],x[2][:2])
for x in bad[:12]: print(x[0],x[1],str(x[2][:1])[:300])
