# -*- coding: utf-8 -*-
"""_quiz_mz_fixpunct.py — 修 analysis 开头「口播说：“……。”。」的重复句号（引号内已有句末标点）。

只动开头这段：把 `。”。` / `？”。` / `！”。` 化简为 `。”` / `？”` / `！”`。
"""
import glob
import io
import json
from pathlib import Path

R = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
fs = sorted(glob.glob(str(R / "runs" / "_quiz_mz" / "mz-*.json")))
n_fix = 0
for f in fs:
    p = Path(f)
    d = json.loads(p.read_text(encoding="utf-8-sig"))
    an = d.get("analysis", "")
    if an.startswith("口播说：“"):
        k = an.find("”", 4)
        if k > 0 and an[k + 1:k + 2] == "。" and an[k - 1] in "。？！":
            an = an[:k + 1] + an[k + 2:]
            d["analysis"] = an
            p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            n_fix += 1
print("fixed", n_fix, "/", len(fs))
