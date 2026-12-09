# -*- coding: utf-8 -*-
"""检查底部字幕带：白字所在行区间、是否有第二层文字、卡片是否越界。"""
import json
import subprocess
import sys

from PIL import Image

WD = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
FF = WD + r"\tools\ffmpeg\bin\ffmpeg.exe"
seg = sys.argv[1]
times = [float(x) for x in sys.argv[2].split(",")]
mp4 = WD + r"\runs\%s\out\final_%s.mp4" % (seg, seg)
for t in times:
    png = WD + r"\runs\%s\out\_chk_%d.png" % (seg, int(t))
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-ss", str(t), "-i", mp4,
                    "-frames:v", "1", "-y", png], check=True)
    im = Image.open(png).convert("RGB")
    w, h = im.size
    px = im.load()
    rows = []
    dark_rows = 0
    for y in range(940, h):
        dark = 0
        light = 0
        for x in range(0, w, 4):
            r, g, b = px[x, y]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum < 150:
                dark += 1
            elif lum > 205:
                light += 1
        rows.append((y, dark, light))
        if dark > 300:
            dark_rows += 1
    text_rows = [r for r in rows if r[2] > 12]
    ys = [r[0] for r in text_rows]
    print("%s t=%.0f size=%dx%d darkrows=%d textrows=%d span=%s" % (
        seg, t, w, h, dark_rows, len(ys), (min(ys), max(ys)) if ys else None))
    # 逐 10 行汇总，便于看层次
    print("   " + " ".join("%d:%d/%d" % (y, d, l) for y, d, l in rows[::10]))