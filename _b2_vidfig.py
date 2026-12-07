"""从成片 mp4 抽一帧，裁剪指定区域，与教材图 PNG 做像素比对（MAD/corr）。"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

WD = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FF = WD / "tools" / "ffmpeg" / "bin" / "ffmpeg.exe"

seg, t, box, fig = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
x, y, w, h = (int(v) for v in box.split(","))
out = WD / "runs" / seg / "out" / "_figcheck.jpg"
mp4 = WD / "runs" / seg / "out" / f"final_{seg}.mp4"
subprocess.run([str(FF), "-y", "-loglevel", "error", "-i", str(mp4), "-ss", str(t),
                "-frames:v", "1", "-q:v", "1", str(out)], check=True)
crop = Image.open(out).convert("RGB").crop((x, y, x + w, y + h))
ref = Image.open(fig).convert("RGB").resize(crop.size, Image.LANCZOS)
a = np.asarray(crop, dtype=np.float32)
b = np.asarray(ref, dtype=np.float32)
mad = float(np.abs(a - b).mean())
corr = float(np.corrcoef(a.ravel(), b.ravel())[0, 1])
print(f"{seg} t={t} crop={crop.size} MAD={mad:.2f} corr={corr:.3f}")