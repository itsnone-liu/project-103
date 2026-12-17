# -*- coding: utf-8 -*-
"""_fix_b3_banned.py — B3 禁语清理（15 词表）：ls-9-03「层次与氛围」、ls-9-01「复习抓手」。"""
from pathlib import Path

root = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs")

p1 = root / "ls-9-03" / "code" / "index.html"
s1 = p1.read_text(encoding="utf-8")
old1 = 'text("加分项：层次与氛围", 1640, cardY + 190, 24, "#607874", 500);'
assert s1.count(old1) == 1, s1.count(old1)
p1.write_text(s1.replace(old1, 'text("加分项：层次与重点", 1640, cardY + 190, 24, "#607874", 500);'), encoding="utf-8")

p2 = root / "ls-9-01" / "code" / "index.html"
s2 = p2.read_text(encoding="utf-8")
old2 = "text('复习抓手',960,190,42,C.ink,'center',700);"
assert s2.count(old2) == 1, s2.count(old2)
p2.write_text(s2.replace(old2, "text('复习要点',960,190,42,C.ink,'center',700);"), encoding="utf-8")

print("ok")
