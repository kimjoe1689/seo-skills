from cf_lib import *
EXPR2=EXPR.replace('((http.user_agent contains "Windows NT"','((ip.geoip.country ne "CN") and (http.user_agent contains "Windows NT"',1)
EXPR2=EXPR2.rstrip(')')+'))' if False else EXPR2
RULE2={"rules":[{"action":"managed_challenge","description":"PC challenge outside CN; allow CN, mobile, bots, spiders","enabled":True,"expression":"(ip.geoip.country ne \"CN\" and "+EXPR+")"}]}
