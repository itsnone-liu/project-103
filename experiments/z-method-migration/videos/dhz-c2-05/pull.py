# -*- coding: utf-8 -*-
"""抽原分辨率单帧供细看。用法: python pull.py <秒>..."""
import sys
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
FR = BASE / "out" / "frames"
FPS = 24
for arg in sys.argv[1:]:
    t = float(arg)
    i = int(t * FPS)
    p = FR / f"f{i:05d}.jpg"
    im = Image.open(p).convert("RGB")
    out = BASE / "checks" / f"t{t:g}.png"
    im.save(out)
    print(out.name, im.size)
