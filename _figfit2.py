# -*- coding: utf-8 -*-
"""从成片抽帧，检查教材图是否真的画在给定矩形内（与源图做相关）。

用法: python _figfit2.py <seg> <t> <figpng> [x y w h]
不给矩形时，按 9 章版面默认 (318,234,1284,512)。
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

BASE = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FF = BASE / "tools" / "ffmpeg" / "bin" / "ffmpeg.exe"
seg, t, fig = sys.argv[1], float(sys.argv[2]), sys.argv[3]
if len(sys.argv) >= 8:
    x, y, w, h = [int(v) for v in sys.argv[4:8]]
else:
    x, y, w, h = 318, 234, 1284, 512
mp4 = BASE / "runs" / seg / "out" / ("final_%s.mp4" % seg)
png = BASE / "runs" / seg / "out" / "_figfit2.png"
subprocess.run([str(FF), "-y", "-loglevel", "error", "-ss", str(t), "-i", str(mp4),
                "-frames:v", "1", str(png)], check=True)
f = np.asarray(Image.open(png).convert("L"), dtype=float)
g = np.asarray(Image.open(fig).convert("L").resize((w, h)), dtype=float)
crop = f[y:y + h, x:x + w]
corr = float(np.corrcoef(crop.ravel(), g.ravel())[0, 1])
mad = float(np.abs(crop - g).mean())
print("%s t=%.1f rect=(%d,%d,%d,%d) bottom=%d MAD=%.2f corr=%.3f" % (
    seg, t, x, y, w, h, y + h, mad, corr))