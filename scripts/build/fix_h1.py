# -*- coding: utf-8 -*-
import re, glob, os
def fix(build):
    html = open(build + '/index.html', encoding='utf-8').read()
    m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
    if not m: return None
    n = len(re.sub(r'<[^>]+>', '', m.group(1)))
    # 首页大标题: 字数多就收小
    mx = 34 if n >= 34 else 40
    vw = 2.5 if n >= 34 else 3.0
    pre = html[:m.start()]
    # 找 h1 的父级 class (最近一个带 class 的开标签且未闭合)
    stack = []
    for t in re.finditer(r'<(/?)([a-zA-Z0-9]+)([^>]*)>', pre):
        close, tag, attr = t.group(1), t.group(2).lower(), t.group(3)
        if tag in ('img','br','meta','link','input','source','hr','path','circle','rect','use'): continue
        if attr.endswith('/'): continue
        if close:
            for i in range(len(stack) - 1, -1, -1):
                if stack[i][0] == tag: del stack[i:]; break
        else:
            c = re.search(r'class="([^"]+)"', attr)
            stack.append((tag, c.group(1).split()[0] if c else None))
    cls = next((c for tg, c in reversed(stack) if c), None)
    css = glob.glob(build + '/style.*.css')[0]
    s = open(css, encoding='utf-8').read()
    sel = ('.%s h1' % cls) if cls else 'main h1'
    s += '\narticle p,article span,article a{min-width:0;max-width:100%;overflow-wrap:anywhere}aside article,aside article *{min-width:0!important;max-width:100%!important;overflow-wrap:anywhere}aside a{min-width:0;max-width:100%}'
    open(css, 'w', encoding='utf-8').write(s)
    return sel, n
if __name__ == '__main__':
    import sys; print(fix(sys.argv[1]))
