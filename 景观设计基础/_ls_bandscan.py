# -*- coding: utf-8 -*-
"""_ls_bandscan.py — 找出字幕带（y>=930）里到底画了什么：按 x 分箱统计墨迹像素。"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

for arg in sys.argv[1:]:
    p = Path(arg)
    im = np.asarray(Image.open(p).convert("RGB")).astype(int)
    band = im[930:, :, :]
    bg = Counter(map(tuple, band.reshape(-1, 3))).most_common(1)[0][0]
    d = np.abs(band - np.array(bg)).sum(axis=2)
    mask = d > 45
    ys, xs = np.nonzero(mask)
    print(f"== {p.parent.parent.parent.name}/{p.name} bg={bg} frac={mask.mean()*100:.2f}% px={len(xs)}")
    if len(xs) == 0:
        continue
    print(f"   y {ys.min()+930}..{ys.max()+930}  x {xs.min()}..{xs.max()}")
    # 按 120px 分箱
    bins = np.histogram(xs, bins=np.arange(0, 1921, 120))[0]
    print("   xbins:", " ".join(f"{i*120}:{c}" for i, c in enumerate(bins) if c > 0))
    cols = Counter(xs).most_common(5)
    print("   top x:", cols)
    rows = Counter(ys).most_common(5)
    print("   top y:", [(int(y) + 930, c) for y, c in rows])
