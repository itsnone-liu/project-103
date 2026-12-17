# -*- coding: utf-8 -*-
"""_quiz_ls_check.py — 校验景观设计基础随堂题（可指定段）。

用法：
  python _quiz_ls_check.py            # 全量 62 段
  python _quiz_ls_check.py ls-10-01 ls-10-02
"""
import sys

sys.path.insert(0, r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
from _quiz_lib import seg_list, validate  # noqa: E402

only = [a for a in sys.argv[1:] if not a.startswith("-")]
items, probs = validate("ls", only or None)
print(f"已交 {len(items)} 题 / 待校验 {len(only) or len(seg_list('ls'))} 段；问题 {len(probs)} 条")
for seg, msg in probs:
    print("  -", seg, msg)
sys.exit(1 if probs else 0)
