# -*- coding: utf-8 -*-
"""_ls_b3_ledger_peek.py — 打印四本台账里将被 B3 回填的现状片段。"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
md = (ROOT / "课程课件完成情况台账_v1.md").read_text(encoding="utf-8")
for i, l in enumerate(md.splitlines(), 1):
    if l.startswith("| 景观设计基础 |") and "**32**" in l:
        print("=== MD row", i, "len", len(l))
        print(l)
    if "B2—B4 30 段待排产" in l:
        print("=== 待排产 line", i)
        print(l[:400])
    if "后续每次更新必须在此表追加一行" in l:
        print("=== anchor line", i, l)
print("=== MD last 变更 row:")
rows = [l for l in md.splitlines() if l.startswith("| 2026-12-18 | 景观设计基础（13898） | **视频课件 B2")]
for r in rows:
    print(r[:300], "...len", len(r))

cp = ROOT / "课程课件完成情况台账_v1.csv"
rows = list(csv.reader(cp.read_text(encoding="utf-8-sig").splitlines()))
hdr = rows[0]
idx = next(i for i, r in enumerate(rows) if r and r[0] == "景观设计基础")
print("=== CSV idx", idx, "hdr", hdr)
for k, v in zip(hdr, rows[idx]):
    print(f"  {k} = {v[:300]}")

print("=== 交接记录 headings:")
h = (ROOT / "交接记录_景观设计基础_v1.md").read_text(encoding="utf-8")
for l in h.splitlines():
    if l.startswith("## "):
        print(" ", l)
print("=== 文件存储台账 markers:")
f = (ROOT / "文件存储与网盘归档台账_v1.md").read_text(encoding="utf-8")
for l in f.splitlines():
    if l.startswith("> **2026-12-18 增量"):
        print(" ", l[:120])
