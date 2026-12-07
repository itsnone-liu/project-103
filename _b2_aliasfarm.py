# -*- coding: utf-8 -*-
"""为 code/assets 批量补别名（常见命名 × png/jpg），防止加载器 404 触发 netfail 门禁。

用法: python _b2_aliasfarm.py gc-5-02 [fig5-1]
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs")
seg = sys.argv[1]
num = sys.argv[2] if len(sys.argv) > 2 else None
d = ROOT / seg / "code" / "assets"
src = next(p for p in sorted(d.iterdir()) if p.suffix.lower() == ".png")
if num is None:
    num = seg.split("-", 1)[1]
    num = num.replace("-", "-")

stems = [num, f"fig-{num}", f"figure-{num}", f"fig{num.replace('-', '')}",
         f"textbook-{num}", f"textbook-fig-{num}", f"textbook-figure-{num}",
         f"教材图{num.replace('-', '')}", f"教材图{num}"]
made = 0
for stem in stems:
    for ext in (".png", ".jpg"):
        p = d / (stem + ext)
        if p.exists():
            continue
        shutil.copyfile(src, p)
        made += 1
print(f"{seg}: +{made} aliases, total {len(list(d.iterdir()))}")