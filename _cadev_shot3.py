# -*- coding: utf-8 -*-
"""_cadev_shot3.py — 按代码实测窗抽帧（用于 6 段复核）
窗来源（人工从 code 读出）：seg -> (a, b) 或 'at29' 特例
"""
import json
import re
from pathlib import Path

import cv2

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
W = {"cad-6-01": (122, 128), "cad-8-01": (70, 78), "cad-8-03": (136, 144),
     "cad-10-03": (192, 200), "cad-11-05": (141, 144)}

# 11-04：imageWindow:[at(29,.20), at(29,.86)]
html = (ROOT / "runs" / "cad-11-04" / "code" / "index.html").read_text(encoding="utf-8", errors="replace")
m = re.search(r"const narr_starts = Object\.freeze\(\[([^\]]+)\]", html)
starts = [float(x) for x in m.group(1).split(",") if x.strip()]
a29, b29 = starts[28], starts[29]
W["cad-11-04"] = (a29 + 0.20 * (b29 - a29), a29 + 0.86 * (b29 - a29))

for seg, (a, b) in W.items():
    final = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
    cap = cv2.VideoCapture(str(final))
    fps = cap.get(cv2.CAP_PROP_FPS)
    for k, frac in enumerate((0.35, 0.6), start=1):
        t = a + (b - a) * frac
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps))
        ok, fr = cap.read()
        if ok:
            cv2.imwrite(str(ROOT / "_labs" / f"_cadev3_{seg}_{k}.jpg"), fr, [cv2.IMWRITE_JPEG_QUALITY, 93])
    cap.release()
    print(f"{seg}: 窗 {a:.1f}—{b:.1f}s → _cadev3_{seg}_1|2.jpg")
