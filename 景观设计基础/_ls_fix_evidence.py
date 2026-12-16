# -*- coding: utf-8 -*-
"""_ls_fix_evidence.py — 修对证图版式：1) 去资产别名（消除重复缩略图）2) 放大对证面板"""
import shutil
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SEG = ROOT / "runs" / "ls-7-03"
ASSETS = SEG / "code" / "assets"
KEEP = {"fig-07-04.png", "fig-07-05.png"}

removed = 0
for f in sorted(ASSETS.iterdir()):
    if f.is_file() and f.name not in KEEP:
        f.unlink()
        removed += 1
print(f"removed aliases: {removed}; kept: {sorted(x.name for x in ASSETS.iterdir())}")

p = SEG / "code" / "index.html"
t = p.read_text(encoding="utf-8")
PAIRS = [
    ("box(1205,242,618,425,white,6,rule);",
     "box(1180,232,640,494,white,6,rule);"),
    ('if(more){photo(files[i],1217,254,594,269);photo(more,1217,534,594,121)}\n else photo(files[i],1217,254,594,401);',
     'if(more){photo(files[i],1192,244,616,360);photo(more,1192,614,616,100)}\n else photo(files[i],1192,244,616,470);'),
    ('txt(1215,723,i?"平时全收、暴雨有溢":"溢流口顶面压 0.3 m 线",32,teal,700,"left",605);',
     'txt(1192,760,i?"平时全收、暴雨有溢":"溢流口顶面压 0.3 m 线",32,teal,700,"left",620);'),
    ('txt(1215,788,i?"主算例溢流支  /  6.6 m³":"设计蓄水线与口顶高差  0 m",25,mid,500,"left",600)',
     'txt(1192,806,i?"主算例溢流支  /  6.6 m³":"设计蓄水线与口顶高差  0 m",25,mid,500,"left",620)'),
]
for old, new in PAIRS:
    n = t.count(old)
    assert n == 1, (n, old[:50])
    t = t.replace(old, new)
p.write_text(t, encoding="utf-8")
print("patched evidence layout")
