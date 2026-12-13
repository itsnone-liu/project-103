# -*- coding: utf-8 -*-
"""_quiz_review.py — 人工抽查：抽 N 段打印 原句/题干/选项/答案，并给统计"""
import random
import sys

from _quiz_lib import COURSE, seg_list, validate

course = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
items, probs = validate(course)
print(f"== {COURSE[course]} 共 {len(items)} 题；单选 {sum(1 for x in items if x['qtype']=='单选')}；问题 {len(probs)}")
ratio_bad = [x for x in items if x["qtype"] == "单选" and any(o[:6] in x["stem"] for o in x["options"])]
print("疑似送分（选项片段出现在题干）:", [x["seg"] for x in ratio_bad])
dup = {}
for x in items:
    dup.setdefault(x["stem"], []).append(x["seg"])
print("重复题干:", [v for v in dup.values() if len(v) > 1])
print("题干字数 均值 %.1f 最大 %d" % (sum(len(x["stem"]) for x in items) / len(items), max(len(x["stem"]) for x in items)))
for x in random.Random(7).sample(items, n):
    print(f"\n--- {x['seg']}｜{x['title']} [{x['qtype']}] {x['t0']}–{x['t1']}")
    print("  题:", x["stem"])
    if x["qtype"] == "单选":
        print("  选项:", " / ".join(f"{'ABCD'[i]}.{o}" for i, o in enumerate(x["options"])), "→", "ABCD"[x["answer_index"]])
    else:
        print("  要点:", " / ".join(x["answer_points"]))
    print("  析:", x["analysis"])
