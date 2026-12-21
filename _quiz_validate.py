# -*- coding: utf-8 -*-
"""_quiz_validate.py — 用法：
  python _quiz_validate.py <cad|gc|dex|gl> [seg1 seg2 ...]     # 校验（无 seg 则全量）
  python _quiz_validate.py <course> --plan                   # 只打印题型配额分配
"""
import sys

sys.path.insert(0, r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

from _quiz_lib import qtype_plan, seg_list, validate

if __name__ == "__main__":
    course = sys.argv[1]
    if "--plan" in sys.argv:
        for seg, qt in qtype_plan(course).items():
            print(seg, qt)
        raise SystemExit(0)
    only = [a for a in sys.argv[2:] if not a.startswith("--")]
    items, probs = validate(course, only or None)
    print(f"{course}: 已交 {len(items)} 题 / 待校验 {len(only) or len(seg_list(course))} 段；问题 {len(probs)} 条")
    for seg, msg in probs:
        print("  -", seg, msg)
    raise SystemExit(1 if probs else 0)
