# -*- coding: utf-8 -*-
"""_ls_b3_vlm.py — 用 qwen3-vl-plus 逐段复核 out/review/sheet_1,2.jpg（明确缺陷清单）。"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from _vlm_review import review  # noqa: E402

Q = ("这是教学视频的 2×4 抽帧拼图（每格一帧 1080p 缩略）。只报告明确缺陷，不要给风格建议："
     "1) 文字或卡片是否越出画面/被裁切；2) 是否有文字互相重叠遮挡；3) 是否出现空白页或只有页眉几乎无内容；"
     "4) 是否有明显转场叠影（两层画面同时可见）；5) 底部字幕带（画面最下方约 1/7）内是否有画布上的装饰线或文字；"
     "6) 教材图是否变形或带正文残边。没有明确缺陷就只回答 PASS，有则逐条列出所在格号（1-8）。")

sids = sys.argv[1:]
for sid in sids:
    for k in (1, 2):
        p = ROOT / "runs" / sid / "out" / "review" / f"sheet_{k}.jpg"
        if not p.exists():
            print(sid, k, "MISSING", flush=True)
            continue
        try:
            v = review(str(p), Q)
        except Exception as e:
            v = f"ERROR {type(e).__name__}: {e}"
        print(sid, k, "=>", " ".join(v.split())[:600], flush=True)
