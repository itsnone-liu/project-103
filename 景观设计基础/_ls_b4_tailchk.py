# -*- coding: utf-8 -*-
"""_ls_b4_tailchk.py — 抽查每段代码里「今天就能做」「下一段」两个收尾屏被绑在哪个句号上（查整体错位）。"""
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
for seg in sys.argv[1:]:
    t = (ROOT / "runs" / seg / "code" / "index.html").read_text(encoding="utf-8")
    lines = t.splitlines()
    hits = []
    for i, ln in enumerate(lines, 1):
        if "今天就能做" in ln or ("下一段" in ln and "ls-" not in ln) or "下一段" in ln:
            hits.append((i, ln.strip()[:150]))
    print(f"=== {seg} ({len(hits)} hits)")
    seen = set()
    for i, ln in hits[:8]:
        if ln in seen:
            continue
        seen.add(ln)
        print(f"  L{i}: {ln}")
