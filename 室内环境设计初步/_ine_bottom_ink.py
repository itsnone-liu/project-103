# -*- coding: utf-8 -*-
"""_ine_bottom_ink.py — 检查成片（无字幕 video.mp4）底部 y>=930 是否有内容压字幕区。"""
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
    out = wd / "out" / "botcheck"
    out.mkdir(exist_ok=True)
    bad = []
    maxfrac = 0.0
    meanfrac = 0.0
    n = 0
    picks = list(range(0, len(starts), 3))
    for idx in picks:
        t = float(starts[idx]) + 2.0
        if t > total - 1:
            continue
        png = out / f"s{idx:02d}.png"
        subprocess.run([str(FFMPEG), "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(video),
                        "-frames:v", "1", "-vf", "crop=1920:150:0:930,scale=480:38", str(png)],
                       capture_output=True)
        if not png.exists():
            continue
        im = Image.open(png).convert("RGB")
        px = list(im.getdata())
        bg = Counter(px).most_common(1)[0][0]
        diff = sum(1 for r, g, b in px if abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) > 45)
        frac = diff / len(px)
        n += 1
        meanfrac += frac
        if frac > maxfrac:
            maxfrac = frac
        if frac > 0.008:
            bad.append((idx + 1, round(t, 1), round(frac * 100, 2)))
    print(f"{sid}: frames={n} max={maxfrac*100:.2f}% mean={(meanfrac/max(n,1))*100:.2f}% bad={bad[:12]}")
