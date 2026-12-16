# -*- coding: utf-8 -*-
"""_ine_frames.py — 按句号采帧＋拼图（供 VLM 复核）"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
sys.path.insert(0, str(ROOT))
from pipeline.qa import FFMPEG
from PIL import Image

sid = sys.argv[1] if len(sys.argv) > 1 else "ine-3-02"
pick = [int(x) for x in (sys.argv[2].split(",") if len(sys.argv) > 2 else
                         "1,7,10,14,19,24,28,31,33,37,40,44,46,49,51,54".split(","))]
wd = ROOT / "runs" / sid
video = wd / "out" / f"final_{sid}.mp4"
timing = json.loads((ROOT / "audio" / f"timing_{sid}.json").read_text(encoding="utf-8"))
s, e = timing["starts"], timing["ends"]
out = wd / "out" / "review"
out.mkdir(exist_ok=True)
tiles = []
for n in pick:
    t = (s[n - 1] + e[n - 1]) / 2
    png = out / f"f{n:02d}.jpg"
    subprocess.run([str(FFMPEG), "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(video),
                    "-frames:v", "1", "-q:v", "2", str(png)], capture_output=True)
    if png.exists():
        tiles.append((n, t, png))
        print("frame", n, round(t, 2))
# 两张 2x4 拼图
for k in range(0, len(tiles), 8):
    chunk = tiles[k:k + 8]
    sheet = Image.new("RGB", (2 * 800, 4 * 450), "white")
    for i, (n, t, png) in enumerate(chunk):
        im = Image.open(png).resize((800, 450))
        sheet.paste(im, ((i % 2) * 800, (i // 2) * 450))
    p = out / f"sheet_{k // 8 + 1}.jpg"
    sheet.save(p, quality=88)
    print("sheet", p)
