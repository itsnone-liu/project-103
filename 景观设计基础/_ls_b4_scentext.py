# -*- coding: utf-8 -*-
"""_ls_b4_scentext.py — 列出 index.html 里每个 drawSceneN 用到的中文文本（查缺场景/串场景）。"""
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
seg = sys.argv[1]
only = sys.argv[2:] if len(sys.argv) > 2 else None
t = (ROOT / "runs" / seg / "code" / "index.html").read_text(encoding="utf-8")
lines = t.splitlines()
starts = [(i, m.group(1)) for i, l in enumerate(lines) if (m := re.search(r"function drawScene(\d+)", l))]
for k, (i, num) in enumerate(starts):
    end = starts[k + 1][0] if k + 1 < len(starts) else len(lines)
    if only and num not in only:
        continue
    body = "\n".join(lines[i:end])
    txts = re.findall(r"['\"]([^'\"]*[\u4e00-\u9fff][^'\"]*)['\"]", body)
    seen, keep = set(), []
    for s in txts:
        s = s.strip()
        if s and s not in seen:
            seen.add(s)
            keep.append(s)
    print(f"=== drawScene{num} (L{i+1}-{end})")
    print("   " + " | ".join(keep[:14])[:400])
