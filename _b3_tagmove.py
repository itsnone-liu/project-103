# -*- coding: utf-8 -*-
"""B3 十五段：把教材图角标从字幕带（y=1022）移到卡片右上外侧（y=118），避免与字幕叠压。"""
import io
import glob
import os

SEGS = ["gc-6-01", "gc-6-02", "gc-6-03", "gc-6-04", "gc-6-05",
        "gc-7-01", "gc-7-02", "gc-7-03", "gc-7-04", "gc-7-05",
        "gc-8-01", "gc-8-02", "gc-8-03", "gc-8-04", "gc-8-05"]
BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs"

for s in SEGS:
    p = os.path.join(BASE, s, "code", "index.html")
    h = io.open(p, encoding="utf-8").read()
    if "TAGY = 1022.0" not in h:
        print(s, "skip (no 1022 tag)")
        continue
    assert h.count("TAGY = 1022.0") == 1, s
    h = h.replace("TAGX = 1230.0, TAGY = 1022.0", "TAGX = 1420.0, TAGY = 118.0")
    io.open(p, "w", encoding="utf-8").write(h)
    print(s, "tag moved")