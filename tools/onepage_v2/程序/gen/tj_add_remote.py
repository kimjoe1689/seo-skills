# 141 上执行:按「域名:统计号」给 @ 和 www 两个页面在 </head> 前挂百度统计(已挂同号跳过;先备份 .bak_tj)
import os, sys, shutil
SNIP = '''<script>
var _hmt = _hmt || [];
(function() {
  var hm = document.createElement("script");
  hm.src = "https://hm.baidu.com/hm.js?%s";
  var s = document.getElementsByTagName("script")[0]; 
  s.parentNode.insertBefore(hm, s);
})();
</script>
'''
ok = skip = bad = 0
for arg in sys.argv[1:]:
    d, tid = arg.split(':')
    for r in ('/www/wwwroot/%s_at' % d, '/www/wwwroot/%s' % d):
        f = r + '/index.html'
        if not os.path.exists(f): print('缺文件', f); bad += 1; continue
        s = open(f, encoding='utf-8').read()
        if tid in s: skip += 1; continue
        if s.count('</head>') != 1: print('head异常', f); bad += 1; continue
        if not os.path.exists(f + '.bak_tj'): shutil.copy2(f, f + '.bak_tj')
        st = os.stat(f)
        open(f, 'w', encoding='utf-8').write(s.replace('</head>', SNIP % tid + '</head>'))
        os.chown(f, st.st_uid, st.st_gid)
        ok += 1
print('TJ_OK 挂上', ok, '已有跳过', skip, '异常', bad)
