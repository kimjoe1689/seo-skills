def card(h,anc,href):
    t=re.compile(r'<(\w+)[^>]*class="%s"'%re.escape(anc))
    for m0 in t.finditer(h):
        s=m0.start(); tag=m0.group(1); d=0
        for m in re.finditer(r'<(/?)%s\b[^>]*>'%tag,h[s:]):
            d+=-1 if m.group(1) else 1
            if d==0: e=s+m.end(); break
        a=re.search(r'<a [^>]*href="([^"]+)"',h[s:e])
        if a and a.group(1)==href: return s,e
