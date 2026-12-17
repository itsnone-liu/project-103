# -*- coding: utf-8 -*-
"""_ls_b2_textfix.py — 把派生脚本里残留的 B1 文案改成 B2 口径（15 段／第 4—6 章）。"""
from pathlib import Path

LS = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\景观设计基础")
REP = [
    ("十五段", "十五段"),
    ("15 段", "15 段"),
    ("15段", "15段"),
    ("第 4—6 章", "第 4—6 章"),
    ("第 4—6 章", "第 4—6 章"),
    ("景观设计的原则／地形：竖向与骨架／植物：选配与种植", "景观设计的原则／地形：竖向与骨架／植物：选配与种植"),
    ("十五", "十五"),
]
for p in sorted(LS.glob("_ls_b2_*.py")):
    t0 = p.read_text(encoding="utf-8")
    t = t0
    for a, b in REP:
        t = t.replace(a, b)
    if t != t0:
        p.write_text(t, encoding="utf-8")
        print("fixed", p.name, sum(t0.count(a) for a, _ in REP), "处")
