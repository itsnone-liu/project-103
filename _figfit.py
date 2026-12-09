# -*- coding: utf-8 -*-
"""按 1320x700 等比适配规则推算教材图实际位置，与成片抽帧做 MAD/corr 比对。"""
import subprocess
import sys

import numpy as np
from PIL import Image

WD = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
FF = WD + r"\tools\ffmpeg\bin\ffmpeg.exe"
seg, t, fig = sys.argv[1], float(sys.argv[2]), sys.argv[3]
iw, ih = Image.open(fig).size
s = min(1320.0 / iw, 700.0 / ih)
w, h = int(round(iw * s)), int(round(ih * s))
x = int(round(300 + (1320 - w) / 2))
y = int(round(130 + (700 - h) / 2))
png = WD + r"\runs\%s\out\_figfit.png" % seg
subprocess.run([FF, "-y", "-loglevel", "error", "-ss", str(t), "-i",
                WD + r"\runs\%s\out\final_%s.mp4" % (seg, seg),
                "-frames:v", "1", png], check=True)
crop = Image.open(png).convert("RGB").crop((x, y, x + w, y + h))
ref = Image.open(fig).convert("RGB").resize((w, h), Image.LANCZOS)
a = np.asarray(crop, dtype=np.float32)
b = np.asarray(ref, dtype=np.float32)
print("%s t=%.1f rect=(%d,%d,%d,%d) bottom=%d MAD=%.2f corr=%.3f" % (
    seg, t, x, y, w, h, y + h, float(np.abs(a - b).mean()),
    float(np.corrcoef(a.ravel(), b.ravel())[0, 1])))