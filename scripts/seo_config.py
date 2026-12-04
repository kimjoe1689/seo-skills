# -*- coding: utf-8 -*-
"""仓库根脚本统一配置入口：转发到 skill/.../pipeline/config.py。"""
from __future__ import annotations

import os
import sys

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
_PIPE = os.path.join(_ROOT, 'skill', 'premium-site-builder', 'scripts', 'pipeline')
if _PIPE not in sys.path:
    sys.path.insert(0, _PIPE)

from config import *  # noqa: F401,F403
