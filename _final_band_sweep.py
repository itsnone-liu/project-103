# -*- coding: utf-8 -*-
"""终检：22 段成片抽 3 帧，确认字幕带（950—1080）除 985—1030 的白字外全为墨色铺底，
且带内没有第二层页内文字（判断标准：950—985 与 1032—1080 每行暗像素≥95%）。"""
import subprocess
import sys

from PIL import Image

WD = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
FF = WD + r"\tools\ffmpeg\bin\ffmpeg.exe"
SEGS = sys.argv[1:]

for seg in SEGS:
    mp4 = WD + r"\runs\%s\out\final_%s.mp4" % (seg, seg)
    bad = 0
    stats = []
    for frac in (0.1, 0.5, 0.8):
        png = WD + r"\runs\%s\out\_sweep.png" % seg
        dur = 300.0
        subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-ss", str(dur * frac),
                        "-i", mp4, "-frames:v", "1", "-y", png], check=True)
        im = Image.open(png).convert("RGB")
        px = im.load()
        rows = {}
        for y in range(950, 1080):
            dark = sum(1 for x in range(0, 1920, 4) if sum(px[x, y]) / 3 < 150)
            rows[y] = dark / 480.0
        guard = [rows[y] for y in list(range(950, 985)) + list(range(1032, 1080))]
        ok = min(guard) >= 0.95
        bad += 0 if ok else 1
        stats.append("%.2f" % min(guard))
    print("%-9s %s guard=%s" % (seg, "PASS" if bad == 0 else "FAIL", ",".join(stats)))