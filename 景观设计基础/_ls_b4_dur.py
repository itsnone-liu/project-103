# -*- coding: utf-8 -*-
"""_ls_b4_dur.py — 打印 B4 十六段 TTS timing 总时长。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "景观设计基础" / "_ls_b4_spec.json").read_text(encoding="utf-8"))
segs = [s["seg"] for s in SPEC["segments"]]
tot = 0.0
durs = []
for s in segs:
    j = json.loads((ROOT / "audio" / f"timing_{s}.json").read_text(encoding="utf-8"))
    tot += j["total"]
    durs.append(j["total"])
    flag = "" if 280 <= j["total"] <= 330 else "  <-- OUT"
    print(f"{s} total={j['total']:.2f} n={len(j['starts'])}{flag}")
print("sum", round(tot, 2), "min", round(min(durs), 2), "max", round(max(durs), 2))
