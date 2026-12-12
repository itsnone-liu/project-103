# -*- coding: utf-8 -*-
"""_b2_evidence_scan2.py — 句号→timing 物理窗重扫（对证行抓「第 N 句」＋timing starts/ends）"""
import json
import re
from pathlib import Path

import cv2

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SEGS = ["cad-3-01", "cad-3-04", "cad-3-05", "cad-3-06", "cad-4-04", "cad-4-05", "cad-5-04"]


def evidence_sentence(topic_text: str):
    """找对证行：含「教材图」＋「第 N 句」/「第 N—M 句」。"""
    for ln in topic_text.split("\n"):
        if "教材图" in ln and ("第" in ln and "句" in ln) and "≈" in ln:
            m = re.search(r"第\s*(\d+)(?:\s*[—-]\s*(\d+))?\s*句", ln)
            if m:
                a = int(m.group(1))
                b = int(m.group(2)) if m.group(2) else a
                fig = re.search(r"教材图\s*([\d-]+[A-Za-z]?)", ln)
                return a, b, (fig.group(1) if fig else "?")
    return None


for seg in SEGS:
    topic = ROOT / "runs" / seg / f"topic-{seg}.md"
    r = evidence_sentence(topic.read_text(encoding="utf-8-sig"))
    if not r:
        print(seg, "对证句未匹配")
        continue
    a, b, fig = r
    tp = ROOT / "audio" / f"timing_{seg}.json"
    tj = json.loads(tp.read_text(encoding="utf-8-sig"))
    t0 = tj["starts"][a - 1]
    t1 = tj["ends"][b - 1] if b - 1 < len(tj["ends"]) else tj["total"]
    final = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
    cap = cv2.VideoCapture(str(final))
    fps = cap.get(cv2.CAP_PROP_FPS)
    ts = [t0 + (t1 - t0) * k / 4 for k in range(5)]
    tiles = []
    for t in ts:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps))
        ok, fr = cap.read()
        if ok:
            tiles.append(cv2.resize(fr, (640, 360)))
    cap.release()
    if len(tiles) == 5:
        out = ROOT / "_labs" / f"_cadv2_{seg}_strip2.jpg"
        cv2.imwrite(str(out), cv2.hconcat(tiles), [cv2.IMWRITE_JPEG_QUALITY, 88])
        print(seg, f"教材图{fig} 第{a}-{b}句 物理 {t0:.1f}—{t1:.1f}s → {out.name}")
    else:
        print(seg, "帧不足")
