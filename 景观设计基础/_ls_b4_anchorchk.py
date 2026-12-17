# -*- coding: utf-8 -*-
"""_ls_b4_anchorchk.py — 校验 B4 spec 的 anchors 是否逐字出现在对应章节文本（含行号）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CH = ROOT / "景观设计基础" / "_chapters"
spec = json.loads((ROOT / "景观设计基础" / "_ls_b4_spec.json").read_text(encoding="utf-8"))
bad = 0
for s in spec["segments"]:
    lines = (CH / s["chapter"]).read_text(encoding="utf-8").splitlines()
    for a in s["anchors"]:
        hits = [i + 1 for i, l in enumerate(lines) if a in l]
        if not hits:
            bad += 1
            print(f"MISS {s['seg']} anchor {a!r}")
        else:
            print(f"ok   {s['seg']} {a!r} lines={hits[:6]}")
print("MISSING", bad)
