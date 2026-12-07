# -*- coding: utf-8 -*-
"""5-01 对证位（cover 裁切＋zoom 推拉）比对：在 zoom 网格上找最佳匹配。

用法: python _b2_cover.py gc-5-01 126 240,175,1440,640 fig-5-7.png
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

WD = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FF = WD / "tools" / "ffmpeg" / "bin" / "ffmpeg.exe"

seg, t, box, fig = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
x, y, w, h = (int(v) for v in box.split(","))
out = WD / "runs" / seg / "out" / "_covercheck.jpg"
mp4 = WD / "runs" / seg / "out" / f"final_{seg}.mp4"
subprocess.run([str(FF), "-y", "-loglevel", "error", "-i", str(mp4), "-ss", str(t),
                "-frames:v", "1", "-q:v", "1", str(out)], check=True)
a = np.asarray(Image.open(out).convert("RGB").crop((x, y, x + w, y + h)), dtype=np.float32)
img = Image.open(WD / "构成" / "_figures" / "png" / fig).convert("RGB")
iw, ih = img.size
best = (1e9, None)
for k in range(900, 1121):
    z = k / 1000
    s = max(w / iw, h / ih) * z
    sw, sh = iw * s, ih * s
    if sw < w or sh < h:
        continue
    sx, sy = (iw - sw) / 2, (ih - sh) / 2
    c = img.crop((round(sx), round(sy), round(sx + sw), round(sy + sh))).resize((w, h), Image.LANCZOS)
    b = np.asarray(c, dtype=np.float32)
    mad = float(np.abs(a - b).mean())
    if mad < best[0]:
        best = (mad, (z, float(np.corrcoef(a.ravel(), b.ravel())[0, 1])))
print(f"{seg} t={t} best MAD={best[0]:.2f} at zoom={best[1][0]:.3f} corr={best[1][1]:.3f}")