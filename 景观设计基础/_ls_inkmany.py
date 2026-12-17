# -*- coding: utf-8 -*-
"""_ls_inkmany.py — 批量算正文墨迹（同 _ls_body_ink 口径：crop 0,120,1920,840 → 480x180）。"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

for arg in sys.argv[1:]:
    p = Path(arg)
    if not p.exists():
        print(f"{p.name}: MISSING")
        continue
    im = Image.open(p).convert("RGB").crop((0, 120, 1920, 840)).resize((480, 180))
    px = list(im.getdata())
    bg = Counter(px).most_common(1)[0][0]
    diff = sum(1 for r, g, b in px if abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) > 40)
    print(f"{p.parent.parent.parent.name}/{p.name}: body_ink={diff/len(px)*100:.2f}%")
