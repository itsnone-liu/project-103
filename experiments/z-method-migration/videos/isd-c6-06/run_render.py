# -*- coding: utf-8 -*-
"""isd-c6-06 渲染驱动（astra 自由创作·内容域实验）。"""
import sys, json
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent.parent
sys.path.insert(0, str(ROOT))
from pipeline.adapters import web2d

tm = json.loads((ROOT / "audio" / "timing_isd-c6-06.json").read_text(encoding="utf-8"))
res = web2d.render(BASE, {"total": tm["total"]})
if res["ok"]:
    print("RENDER OK:", res["video"], res.get("meta"))
else:
    print("RENDER FAIL:")
    for e in res["errors"][:10]:
        print("  ", e)
    sys.exit(1)
