# -*- coding: utf-8 -*-
"""_ls_botmany.py — 批量算底部字幕带墨迹（同 _ls_bottom_ink 口径：crop 0,930,1920,150 → 480x38）。"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

for arg in sys.argv[1:]:
    p = Path(arg)
    if not p.exists():
        print(f"{p.name}: MISSING")
        continue
    im = Image.open(p).convert("RGB").crop((0, 930, 1920, 1080)).resize((480, 38))
    px = list(im.getdata())
    bg = Counter(px).most_common(1)[0][0]
    diff = sum(1 for r, g, b in px if abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) > 45)
    print(f"{p.parent.parent.parent.name}/{p.name}: bottom_ink={diff/len(px)*100:.2f}% (gate 0.8%)")
