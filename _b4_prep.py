# -*- coding: utf-8 -*-
"""B4 预处理：把教材图放进 runs/<seg>/code/assets 并补全别名（png/jpg 双份）。

用法: python _b4_prep.py gc-9-01 9-1
若 code/assets 已有图，只补别名。
"""
import shutil
import sys
from pathlib import Path

BASE = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
seg, num = sys.argv[1], sys.argv[2]
src = BASE / "构成" / "_figures" / "png" / ("fig-%s.png" % num)
assert src.exists(), src
d = BASE / "runs" / seg / "code" / "assets"
d.mkdir(parents=True, exist_ok=True)

stems = [num, "fig-%s" % num, "figure-%s" % num, "fig%s" % num.replace("-", ""),
         "textbook-%s" % num, "textbook-fig-%s" % num, "textbook-figure-%s" % num,
         "教材图%s" % num.replace("-", ""), "教材图%s" % num]
made = 0
for stem in stems:
    for ext in (".png", ".jpg"):
        p = d / (stem + ext)
        if p.exists():
            continue
        shutil.copyfile(src, p)
        made += 1
print("%s: fig-%s copied, +%d aliases, total %d" % (seg, num, made, len(list(d.iterdir()))))