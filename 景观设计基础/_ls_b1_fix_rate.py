# -*- coding: utf-8 -*-
"""_ls_b1_fix_rate.py — 把 topic 成片规格里的 TTS 语速表述改成实测口径（默认语速，同种子 ls-7-03）。"""
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SPEC = json.loads((ROOT / "景观设计基础" / "_ls_b1_spec.json").read_text(encoding="utf-8"))
OLD = "TTS 龙小淳 speech_rate 0.92"
NEW = "TTS 龙小淳（默认语速，rate_base=0；同种子 ls-7-03 实测口径）"
n = 0
for sp in SPEC["segments"]:
    p = ROOT / "runs" / sp["seg"] / f"topic-{sp['seg']}.md"
    t = p.read_text(encoding="utf-8")
    if OLD in t:
        p.write_text(t.replace(OLD, NEW), encoding="utf-8")
        n += 1
print("patched", n)
