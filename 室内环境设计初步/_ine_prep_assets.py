# -*- coding: utf-8 -*-
"""_ine_prep_assets.py — 把读本配图按多别名拷进 runs/<sid>/code/assets/
用法: python _ine_prep_assets.py ine-3-02 03-02 03-06
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SRC = ROOT / "室内环境设计初步" / "_figures" / "png"

sid = sys.argv[1]
ids = sys.argv[2:]
wd = ROOT / "runs" / sid
assets = wd / "code" / "assets"
assets.mkdir(parents=True, exist_ok=True)
for fid in ids:
    ch, num = fid.split("-")
    n = int(num)
    src = SRC / f"fig-{ch}-{num}.png"
    if not src.exists():
        print("MISSING", src); continue
    names = {
        f"fig-{ch}-{num}", f"fig-{int(ch)}-{n}", f"fig{ch}{num}", f"fig{int(ch)}{n}",
        f"{int(ch)}-{n}", f"{ch}-{num}", f"figure-{int(ch)}-{n}", f"figure-{ch}-{num}",
        f"fig-{ch}-{num}_fig", f"图{int(ch)}-{n}", f"图 {int(ch)}-{n}",
    }
    for nm in names:
        for ext in (".png", ".jpg"):
            tgt = assets / (nm + ext)
            shutil.copyfile(src, tgt)
    print("ok", fid, "->", len(names) * 2, "aliases")
