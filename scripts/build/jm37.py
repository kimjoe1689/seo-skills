import json,ssl,socket,datetime,sys
from concurrent.futures import ThreadPoolExecutor
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
B='{{WORKDIR}}/建站批量/batch_37/'
plan=json.load(open(B+'plan.json',encoding='utf-8'))
def exp(h):
    try:
        c=ssl.create_default_context(); 
        with socket.create_connection((h,443),timeout=15) as s:
            with c.wrap_socket(s,server_hostname=h) as t:
                d=t.getpeercert()['notAfter']; return datetime.datetime.strptime(d,'%b %d %H:%M:%S %Y %Z').strftime('%Y-%m-%d')
    except Exception as e: return '未知'
with ThreadPoolExecutor(8) as ex: ex_list=list(ex.map(lambda p: exp(p['domain']),plan))
MAIN={}
for l in open('{{WORKDIR}}/建站批量/batch_37/domains100.txt',encoding='utf-8').read().splitlines():
    x=[t.strip() for t in l.split('	')]
    if len(x)>2 and x[2]: MAIN[x[0]]=x[2]
rows=[]
for i,(p,e) in enumerate(zip(plan,ex_list)):
    typ='漫画' if p['type']=='comic' else '视频'
    tag={'video':'影视站','vid':'视频站','comic':'漫画站','manju':'漫剧站','drama':'短剧站','hanju':'韩剧站'}[p['kind']]
    rows.append([801+i,'2026-11-24',p['root'],p['line'],typ,'www（@ 301→www）',p['ips'][0],'龙名网','','正常','批37(%s)；主品牌：%s；标题：%s；SSL到期 %s'%(tag,p['line'],p['home_title'],e),'https://www.'+p['root']])
cred=service_account.Credentials.from_service_account_file('{{GOOGLE_CRED}}',scopes=['https://www.googleapis.com/auth/spreadsheets'])
s=AuthorizedSession(cred); sid='{{SHEET_ID}}'
rng='JM!A802:L%d'%(802+len(rows)-1)
g=s.get('https://sheets.googleapis.com/v4/spreadsheets/%s/values/%s'%(sid,rng)); print('目标区域现有',g.json().get('values'))
if g.json().get('values'): sys.exit('目标区域非空，停止')
r=s.put('https://sheets.googleapis.com/v4/spreadsheets/%s/values/%s?valueInputOption=USER_ENTERED'%(sid,rng),json={'values':rows})
print(r.status_code,r.text[:200]); print(rows[0]); print(rows[-1]); print(sum(1 for e in ex_list if e=='未知'),'个SSL到期未知')
