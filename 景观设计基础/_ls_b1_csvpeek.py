# -*- coding: utf-8 -*-
"""_ls_b1_csvpeek.py — 打印台账 CSV 里 景观设计基础 一行的各字段（截断）。"""
import csv
from pathlib import Path

p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\课程课件完成情况台账_v1.csv")
rows = list(csv.reader(p.read_text(encoding="utf-8-sig").splitlines()))
hdr = rows[0]
for r in rows[1:]:
    if r and r[0].strip() == "景观设计基础":
        for h, v in zip(hdr, r):
            print(f"[{h}] len={len(v)} :: {v[:160]}")
