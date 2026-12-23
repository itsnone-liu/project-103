# -*- coding: utf-8 -*-
"""dhz-c2-05 渲染驱动：调 103 产线 web2d 适配器（node+puppeteer 捕帧 + nvenc 编码）。
用法: python run_render.py
"""
import sys, json
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent.parent
sys.path.insert(0, str(ROOT))
from pipeline.adapters import web2d

tm = json.loads((ROOT / "audio" / "timing_dhz-c2-05.json").read_text(encoding="utf-8"))
res = web2d.render(BASE, {"total": tm["total"]})
if res["ok"]:
    print("RENDER OK:", res["video"], res.get("meta"))
else:
    print("RENDER FAIL:")
    for e in res["errors"][:10]:
        print("  ", e)
    sys.exit(1)
