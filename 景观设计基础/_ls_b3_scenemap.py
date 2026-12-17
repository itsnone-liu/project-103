# -*- coding: utf-8 -*-
"""_ls_b3_scenemap.py — 把 index.html 的场景时间区段与 topic 句号对应，列出每场景实际句 idx 区间与代码分支条件。"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
for sid in sys.argv[1:]:
    code = (ROOT / "runs" / sid / "code" / "index.html").read_text(encoding="utf-8")
    tj = json.loads((ROOT / "audio" / f"timing_{sid}.json").read_text(encoding="utf-8"))
    starts, ends = tj["starts"], tj["ends"]
    mids = [(s + e) / 2 for s, e in zip(starts, ends)]
    # 场景分界（renderFrame 里的 if (time < X)）
    m = re.search(r"function renderFrame\(t\)\s*\{(.*?)\n\}", code, re.S)
    body = m.group(1) if m else ""
    bounds = [float(x) for x in re.findall(r"time\s*<\s*([\d.]+)", body)]
    fns = re.findall(r"(scene\w+)\(time", body)
    print(f"=== {sid}  scenes={fns} bounds={bounds}")
    edges = [0.0] + bounds + [max(ends)]
    for k, fn in enumerate(fns):
        a, b = edges[k], edges[k + 1]
        sents = [i + 1 for i, t in enumerate(mids) if a <= t < b]
        fm = re.search(rf"function {fn}\((.*?)\n\}}\n", code, re.S)
        fb = fm.group(1) if fm else ""
        conds = re.findall(r"(?:if|else if)\s*\(([^)]*idx[^)]*)\)|else\s*\{", fb)
        conds = [c if isinstance(c, str) and c else "else" for c in conds]
        print(f"  {fn}: t[{a:.2f},{b:.2f}) sents {sents[0] if sents else '-'}..{sents[-1] if sents else '-'} "
              f"({len(sents)}句) branches={conds}")
