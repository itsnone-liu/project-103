# -*- coding: utf-8 -*-
"""_ls_ink1.py — 对单张已有截图算正文墨迹（与 _ls_body_ink.py 同口径：crop 1920:720:0:120 → 480×180）。"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

p = Path(sys.argv[1])
im = Image.open(p).convert("RGB").crop((0, 120, 1920, 840)).resize((480, 180))
px = list(im.getdata())
bg = Counter(px).most_common(1)[0][0]
diff = sum(1 for r, g, b in px if abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) > 40)
print(f"{p.name}: body_ink={diff/len(px)*100:.2f}% bg={bg}")
