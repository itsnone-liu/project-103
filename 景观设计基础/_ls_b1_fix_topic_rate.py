# -*- coding: utf-8 -*-
"""_ls_b1_fix_topic_rate.py — 把 topic 头部语速口径改成 B1 实跑值（rate_base=-4）。"""
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SPEC = json.loads((ROOT / "景观设计基础" / "_ls_b1_spec.json").read_text(encoding="utf-8"))
OLD = "TTS 龙小淳（默认语速，rate_base=0；同种子 ls-7-03 实测口径）"
NEW = ("TTS 龙小淳（P103_RATE_BASE=-4，atempo 0.96；默认语速下 1,443—1,472 字只出 287—292 s、"
       "低于 290 s 门槛，故全批统一放慢 4%）")
n = 0
for s in SPEC["segments"]:
    p = ROOT / "runs" / s["seg"] / f"topic-{s['seg']}.md"
    t = p.read_text(encoding="utf-8-sig")
    if OLD in t:
        p.write_text(t.replace(OLD, NEW), encoding="utf-8")
        n += 1
print("patched", n)
