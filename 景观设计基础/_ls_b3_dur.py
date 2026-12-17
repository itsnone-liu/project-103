# -*- coding: utf-8 -*-
"""_ls_b3_dur.py — 打印 B3 十五段 TTS timing 总时长。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
tot = 0.0
for c in (7, 8, 9):
    for i in range(1, 6):
        s = f"ls-{c}-{i:02d}"
        j = json.loads((ROOT / "audio" / f"timing_{s}.json").read_text(encoding="utf-8"))
        tot += j["total"]
        print(f"{s} total={j['total']:.2f} n={len(j['starts'])}")
print("sum", round(tot, 2), "min", )
