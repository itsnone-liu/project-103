# -*- coding: utf-8 -*-
"""_ls_ask.py — 用 qwen3-vl-plus 问一张图（替代 inspect_image）。用法: python 景观设计基础/_ls_ask.py <img> "<question>" """
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from _vlm_review import review  # noqa: E402

img = sys.argv[1]
q = sys.argv[2] if len(sys.argv) > 2 else "详细描述这张图片的内容，指出任何明显缺陷。"
print(review(img, q))
