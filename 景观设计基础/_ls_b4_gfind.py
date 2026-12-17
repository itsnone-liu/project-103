# -*- coding: utf-8 -*-
"""_ls_b4_gfind.py — 找 index.html 里裸标识符的用法（探针报 ReferenceError: X is not defined）。"""
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
seg, ident = sys.argv[1], sys.argv[2]
p = ROOT / "runs" / seg / "code" / "index.html"
t = p.read_text(encoding="utf-8")
lines = t.splitlines()
pat = re.compile(r"(?<![A-Za-z0-9_$.])" + re.escape(ident) + r"(?![A-Za-z0-9_$])")
n = 0
for i, l in enumerate(lines, 1):
    if pat.search(l):
        n += 1
        print(f"L{i}: {l.strip()[:200]}")
print("seg", seg, "ident", ident, "hits", n, "total_lines", len(lines))
