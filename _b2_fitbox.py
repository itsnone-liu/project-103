# -*- coding: utf-8 -*-
"""通用：给定视频裁剪区与“按 s 缩放后居中并裁剪到 box”的渲染模型，搜索最佳 s。

用法: python _b2_fitbox.py <png|seg:t> box=410,250,1100,570 fig-5-3.png smin smax
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

WD = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FF = WD / "tools" / "ffmpeg" / "bin" / "ffmpeg.exe"

src, box, fig, smin, smax = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
box = box.split("=")[-1]
x, y, w, h = (int(v) for v in box.split(","))
if ":" in src and not src.lower().endswith(".png"):
    seg, t = src.split(":")
    jpg = WD / "runs" / seg / "out" / "_fitbox.jpg"
    subprocess.run([str(FF), "-y", "-loglevel", "error", "-i", str(WD / "runs" / seg / "out" / f"final_{seg}.mp4"),
                    "-ss", t, "-frames:v", "1", "-q:v", "1", str(jpg)], check=True)
    src = str(jpg)
a = np.asarray(Image.open(src).convert("RGB").crop((x, y, x + w, y + h)), dtype=np.float32)
img = Image.open(WD / "构成" / "_figures" / "png" / fig).convert("RGB")
iw, ih = img.size
best = (1e9, None)
s = smin
while s <= smax + 1e-9:
    dw, dh = iw * s, ih * s
    canvas = Image.new("RGB", (w, h), (255, 255, 255))
    canvas.paste(img.resize((round(dw), round(dh)), Image.LANCZOS),
                 (round((w - dw) / 2), round((h - dh) / 2)))
    b = np.asarray(canvas, dtype=np.float32)
    mad = float(np.abs(a - b).mean())
    if mad < best[0]:
        best = (mad, round(s, 4))
    s += 0.002
mad, s = best
print(f"{fig} box={w}x{h} best MAD={mad:.2f} at scale={s}")