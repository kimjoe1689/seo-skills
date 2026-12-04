# -*- coding: utf-8 -*-
"""IndexNow 推送入口（凭据读仓库根 config.json）。

推荐使用技能包流水线:
  python skill/premium-site-builder/scripts/pipeline/indexnow.py --batch NN

本脚本保留兼容调用；SSH 目标来自 config.json 的 server.*。
用法: python push_only.py "root|base|urlp|newid|channel" ...
"""
import os, sys, json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')))
from seo_config import SERVER_IP, SSH_PORT, SSH_KEY, SSH

items = [a for a in sys.argv[1:] if not a.startswith('--')]
print('push_only: items=%d target=root@%s:%s key=%s' % (len(items), SERVER_IP, SSH_PORT, bool(SSH_KEY)))
print('请改用: python skill/premium-site-builder/scripts/pipeline/indexnow.py --batch <批次>')
if not items:
    sys.exit(0)
# 兼容：把条目写入临时计划提示，避免静默吞掉
print(json.dumps({'server': SERVER_IP, 'items': items}, ensure_ascii=False))
