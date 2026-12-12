# -*- coding: utf-8 -*-
"""_cadev_shot2.py — 对证位窗抽帧 v2：按 topic「≈A—Bs」窗内 25%/50%/75% 抽帧
用法：python -X utf8 _cadev_shot2.py <seg> [seg...]
"""
import re
import sys
from pathlib import Path

import cv2

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FIX = {"cad-12-04"}


def window(topic_text: str):
    m = re.search(r"≈\s*(\d+(?:\.\d+)?)\s*[—\-–]\s*(\d+(?:\.\d+)?)\s*s", topic_text)
    return (float(m.group(1)), float(m.group(2))) if m else None


for seg in (sys.argv[1:] or sorted(FIX)):
    topic = ROOT / "runs" / seg / f"topic-{seg}.md"
    final = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
    w = window(topic.read_text(encoding="utf-8-sig"))
    if not w:
        print(seg, "无窗")
        continue
    a, b = w
    cap = cv2.VideoCapture(str(final))
    fps = cap.get(cv2.CAP_PROP_FPS)
    for k, frac in enumerate((0.25, 0.5, 0.75), start=1):
        t = a + (b - a) * frac
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps))
        ok, fr = cap.read()
        if ok:
            cv2.imwrite(str(ROOT / "_labs" / f"_cadev2_{seg}_{k}.jpg"), fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
    cap.release()
    print(f"{seg}: 窗 {a:.0f}—{b:.0f}s → _cadev2_{seg}_1|2|3.jpg")
