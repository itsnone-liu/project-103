# -*- coding: utf-8 -*-
"""_ls_b1_botbox.py — 定位底部字幕带（y>=930）里到底是哪块像素在"墨"。"""
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
sys.path.insert(0, str(ROOT))
from pipeline.qa import FFMPEG
from PIL import Image

sid = sys.argv[1]
t = sys.argv[2] if len(sys.argv) > 2 else "21"
wd = ROOT / "runs" / sid
out = wd / "out" / "review"
out.mkdir(parents=True, exist_ok=True)
png = out / f"bot_{sid}_{t}.png"
subprocess.run([str(FFMPEG), "-y", "-loglevel", "error", "-ss", t, "-i", str(wd / "out" / "video.mp4"),
                "-frames:v", "1", "-vf", "crop=1920:150:0:930", str(png)], capture_output=True)
im = Image.open(png).convert("RGB")
w, h = im.size
px = im.load()
bg = Counter(im.getdata()).most_common(1)[0][0]
xs, ys = [], []
cnt = 0
for y in range(h):
    for x in range(w):
        r, g, b = px[x, y]
        if abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) > 40:
            cnt += 1
            xs.append(x); ys.append(y)
print(f"{sid} t={t} bg={bg} ink={cnt} ({cnt/(w*h)*100:.2f}%) x=[{min(xs) if xs else -1},{max(xs) if xs else -1}] y=[{min(ys) if ys else -1},{max(ys) if ys else -1}]")
# 按 x 分箱看分布（每 120px 一箱）
bins = Counter(x // 120 for x in xs)
print("x-bins(120px):", sorted(bins.items()))
left = [(x, y) for x, y in zip(xs, ys) if x < 240]
if left:
    lx = [p[0] for p in left]; ly = [p[1] for p in left]
    print(f"left-240: n={len(left)} x=[{min(lx)},{max(lx)}] y=[{min(ly)},{max(ly)}]")
    print("  col hist(每10px):", sorted(Counter(v // 10 for v in lx).items())[:24])
    print("  row hist(每10px):", sorted(Counter(v // 10 for v in ly).items()))
    print("  sample rgb:", [px[x, y] for x, y in left[:6]])
