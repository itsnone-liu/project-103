# -*- coding: utf-8 -*-
"""_cadev_one.py — 单段对证位抽帧：python _cadev_one.py <seg> <a> <b>"""
import sys
from pathlib import Path

import cv2

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
seg, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
final = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
cap = cv2.VideoCapture(str(final))
fps = cap.get(cv2.CAP_PROP_FPS)
for k, frac in enumerate((0.45, 0.7), start=1):
    t = a + (b - a) * frac
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps))
    ok, fr = cap.read()
    if ok:
        cv2.imwrite(str(ROOT / "_labs" / f"_cadev4_{seg}_{k}.jpg"), fr, [cv2.IMWRITE_JPEG_QUALITY, 93])
cap.release()
print(f"{seg}: {a:.0f}—{b:.0f}s → _cadev4_{seg}_1|2.jpg")
