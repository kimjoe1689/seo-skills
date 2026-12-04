import json,urllib.request,time,os
T=os.environ.get('CFT') or os.environ['CF_API_TOKEN']; ACC=os.environ['CF_ACCOUNT_ID']
B='https://api.cloudflare.com/client/v4'
def cf(method,path,body=None):
    for t in range(4):
        try:
            req=urllib.request.Request(B+path,method=method,data=None if body is None else json.dumps(body).encode(),headers={'Authorization':'Bearer '+T,'Content-Type':'application/json'})
            try: r=urllib.request.urlopen(req,timeout=40).read()
            except urllib.error.HTTPError as e: r=e.read()
            return json.loads(r)
        except Exception as e:
            err={'success':False,'errors':[str(e)]}; time.sleep(3)
    return err
SPIDERS=["bot","spider","crawl","slurp","sogou","360","yisou","baidu","bing","google","yandex","petal","bytedance","toutiao","shenma","yahoo","duckduck","naver","seznam","apple"]
EXPR='((http.user_agent contains "Windows NT" or http.user_agent contains "Macintosh" or http.user_agent contains "X11" or http.user_agent contains "CrOS") and not http.user_agent contains "Mobile" and not http.user_agent contains "Android" and not http.user_agent contains "iPhone" and not http.user_agent contains "iPad" and not cf.client.bot and not http.request.uri.path contains "robots.txt" and not http.request.uri.path contains "sitemap" ' + ' '.join('and not lower(http.user_agent) contains "%s"'%x for x in SPIDERS) + ')'
RULE={"rules":[{"action":"managed_challenge","description":"PC challenge, allow mobile, verified bots and spider UAs","enabled":True,"expression":EXPR}]}
