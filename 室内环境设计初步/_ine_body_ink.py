# -*- coding: utf-8 -*-
"""_ine_body_ink.py — 检查成片（无字幕 video.mp4）正文区是否出现“只有标题”的空帧。"""
import json
import pathlib
import subprocess
import sys
from collections import Counter

ROOT = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
sys.path.insert(0, str(ROOT))
from pipeline.qa import FFMPEG
from PIL import Image

sids = sys.argv[1:] or [p.name for p in (ROOT / "runs").glob("ine-*") if p.is_dir()]
for sid in sids:
    wd = ROOT / "runs" / sid
    video = wd / "out" / "video.mp4"
    timing = ROOT / "audio" / f"timing_{sid}.json"
    if not video.exists() or not timing.exists():
        print(f"{sid}: skip")
        continue
    tj = json.loads(timing.read_text(encoding="utf-8"))
    total = float(tj["total"])
    starts = tj["starts"]
    ends = tj["ends"]
    out = wd / "out" / "bodycheck"
    out.mkdir(exist_ok=True)
    rows = []
    for idx in range(len(starts)):
        t = (float(starts[idx]) + float(ends[idx])) / 2
        if t > total - 0.5:
            continue
        png = out / f"b{idx+1:02d}.png"
        subprocess.run([str(FFMPEG), "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(video),
                        "-frames:v", "1", "-vf", "crop=1920:720:0:120,scale=480:180", str(png)],
                       capture_output=True)
        if not png.exists():
            continue
        im = Image.open(png).convert("RGB")
        px = list(im.getdata())
        bg = Counter(px).most_common(1)[0][0]
        diff = sum(1 for r, g, b in px if abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) > 40)
        frac = diff / len(px)
        rows.append((idx + 1, round(t, 1), round(frac * 100, 2)))
    rows.sort(key=lambda r: r[2])
    empt = [r for r in rows if r[2] < 1.2]
    print(f"{sid}: n={len(rows)} min5={rows[:5]} empty={empt[:10]}")
