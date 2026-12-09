# -*- coding: utf-8 -*-
"""看字幕带对比度：strapped 段应是墨底亮字，unstrapped 段是纸底深字。"""
import subprocess

from PIL import Image

WD = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
FF = WD + r"\tools\ffmpeg\bin\ffmpeg.exe"

for seg, t in [("gc-6-02", 140), ("gc-2-02", 140), ("gc-3-03", 140)]:
    png = WD + r"\runs\%s\out\_probe.png" % seg
    mp4 = WD + r"\runs\%s\out\final_%s.mp4" % (seg, seg)
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-ss", str(t),
                    "-i", mp4, "-frames:v", "1", "-y", png], check=True)
    im = Image.open(png).convert("RGB")
    px = im.load()
    vals = []
    for y in range(990, 1025):
        for x in range(0, 1920, 3):
            vals.append(sum(px[x, y]) // 3)
    bg = sum(px[600, 970]) // 3
    print(seg, "band_bg", bg, "text_min", min(vals), "text_max", max(vals))