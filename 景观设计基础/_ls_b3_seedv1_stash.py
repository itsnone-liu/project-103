# -*- coding: utf-8 -*-
"""_ls_b3_seedv1_stash.py — 把种子 ls-7-03 v1（astra 版）产物移进 runs/ls-7-03/seedv1/，
为新一版（B3 统一口径）腾出标准路径。同时建好 B3 其余 14 段 runs 目录。"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
wd = ROOT / "runs" / "ls-7-03"
dst = wd / "seedv1"
dst.mkdir(parents=True, exist_ok=True)

moves = ["topic-ls-7-03.md", "storyboard.md", "decision.json", "decision_stepA.md"]
for name in moves:
    src = wd / name
    if src.exists():
        shutil.move(str(src), str(dst / name))
        print("moved", name)

for d in ("code",):
    src = wd / d
    if src.exists():
        if (dst / d).exists():
            shutil.rmtree(dst / d)
        shutil.move(str(src), str(dst / d))
        print("moved dir", d)

for name in ("out/final_ls-7-03.mp4", "out/final_ls-7-03.ass", "out/qa_report.json",
             "out/qa_sheet.jpg", "out/video.mp4"):
    src = wd / name
    if src.exists():
        (dst / "out").mkdir(exist_ok=True)
        shutil.move(str(src), str(dst / name))
        print("moved", name)

for name in ("timing_ls-7-03.json", "scene_ls-7-03.json", "narration_ls-7-03.wav"):
    src = ROOT / "audio" / name
    if src.exists():
        (dst / "audio").mkdir(exist_ok=True)
        shutil.move(str(src), str(dst / "audio" / name))
        print("moved audio", name)

# 新建 14 段 runs 目录
edir = ROOT / "景观设计基础" / "_ls_b3_spec.json"
import json
segs = [s["seg"] for s in json.loads(edir.read_text(encoding="utf-8"))["segments"]]
for s in segs:
    (ROOT / "runs" / s).mkdir(parents=True, exist_ok=True)
print("runs dirs ready:", len(segs))
