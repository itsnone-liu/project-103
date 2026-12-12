# -*- coding: utf-8 -*-
"""_cadev_shot.py — 对证位物理窗抽帧（B3/B4/B5 全部段）

定位方式：topic 里「教材图 X-Y … 第 N 句」→ timing starts[N-1] 为该句起点，
在句内 +1.0/+2.5/+4.0s 各抽一帧（教材图只在对证句内出现），存 _labs/_cadev_<seg>_1|2|3.jpg
"""
import json
import re
import sys
from pathlib import Path

import cv2

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
segs = (sys.argv[1:] or
        [f"cad-{c}-0{i}" for c in range(6, 13) for i in range(1, 6)] + ["cad-ca1", "cad-ca2"])


def ev_sentence(topic_text: str):
    """返回 (句号, 教材图标签) —— 优先 对证位 段落里的『第 N 句』"""
    label = None
    m = re.search(r"教材图\s*(\d+-\d+)", topic_text)
    if m:
        label = m.group(1)
    for line in topic_text.splitlines():
        if "教材图" in line and re.search(r"第\s*(\d+)\s*句", line):
            return int(re.search(r"第\s*(\d+)\s*句", line).group(1)), label
    m = re.search(r"第\s*(\d+)\s*句", topic_text)
    return (int(m.group(1)) if m else None), label


for seg in segs:
    topic = ROOT / "runs" / seg / f"topic-{seg}.md"
    final = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
    tj = ROOT / "audio" / f"timing_{seg}.json"
    if not (topic.exists() and final.exists() and tj.exists()):
        print(f"{seg}: 缺件")
        continue
    n, label = ev_sentence(topic.read_text(encoding="utf-8-sig"))
    if not n:
        print(f"{seg}: 未定位对证句（可能按设计无教材图）")
        continue
    starts = json.loads(tj.read_text(encoding="utf-8-sig"))["starts"]
    a = starts[n - 1]
    cap = cv2.VideoCapture(str(final))
    fps = cap.get(cv2.CAP_PROP_FPS)
    outs = []
    for k, off in enumerate((1.0, 2.5, 4.0), start=1):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int((a + off) * fps))
        ok, fr = cap.read()
        if ok:
            cv2.imwrite(str(ROOT / "_labs" / f"_cadev_{seg}_{k}.jpg"), fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
            outs.append(f"{a + off:.1f}s")
    cap.release()
    print(f"{seg}: 第{n}句@{a:.1f}s 教材图{label or '?'} 抽帧 {','.join(outs) if outs else '失败'}")
