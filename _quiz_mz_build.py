# -*- coding: utf-8 -*-
"""_quiz_mz_build.py — 装配《模型制作》随堂测验题_v1.md。"""
import sys

sys.path.insert(0, r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
from _quiz_lib import build  # noqa: E402

out, n, n_dan, probs = build("mz")
print(f"built {out} ({out.stat().st_size:,} B)；题数 {n}，单选 {n_dan}／简答 {n - n_dan}；问题 {len(probs)} 条")
for p in probs[:10]:
    print("  -", p)
sys.exit(1 if probs else 0)
