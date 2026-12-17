# -*- coding: utf-8 -*-
"""_quiz_ls_qa.py — 景观设计基础随堂题质量复核（禁语/英文/重复/答案分布/长度）。"""
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
from _quiz_lib import seg_list, validate  # noqa: E402

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
items, probs = validate("ls")
BAN = ("综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围", "视觉冲击力",
       "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手")
SOFT = ("AutoCAD", "SketchUp", "Revit", "Photoshop", "3ds Max", "V-Ray", "Lumion", "Enscape",
        "Illustrator", "InDesign", "CAD", "PS", "SU", "AI", "Revit")
hits = []
eng = []
stems = collections.Counter()
ans = collections.Counter()
lens = []
for x in items:
    blob = " ".join([x["stem"], x["analysis"], " ".join(x["options"]),
                     " ".join(x["answer_points"])])
    for w in BAN:
        if w in blob:
            hits.append((x["seg"], w))
    for w in SOFT:
        if w in blob:
            eng.append((x["seg"], w))
    for m in re.findall(r"[A-Za-z]{2,}", blob):
        eng.append((x["seg"], m))
    stems[x["stem"]] += 1
    if x["qtype"] == "单选":
        ans["ABCD"[x["answer_index"]]] += 1
    lens.append((len(x["stem"]), x["seg"]))
dup = [s for s, c in stems.items() if c > 1]
print("items", len(items), "probs", len(probs))
print("dan", sum(1 for x in items if x["qtype"] == "单选"), "jian", sum(1 for x in items if x["qtype"] == "简答"))
print("banned hits", hits[:10], len(hits))
print("english/software hits", eng[:10], len(eng))
print("dup stems", dup)
print("answer dist", dict(ans))
print("stem len min/max", min(lens)[0], max(lens)[0], "avg", round(sum(l[0] for l in lens) / len(lens), 1))
print("ratio", round(min(__import__("_quiz_lib").timing(x["seg"])["starts"][x["sent_no"] - 1] /
                          __import__("_quiz_lib").timing(x["seg"])["total"] for x in items) * 100, 1),
      round(max(__import__("_quiz_lib").timing(x["seg"])["starts"][x["sent_no"] - 1] /
                __import__("_quiz_lib").timing(x["seg"])["total"] for x in items) * 100, 1))
print("sent_no min/max", min(x["sent_no"] for x in items), max(x["sent_no"] for x in items))
# 随机抽样 10 题完整打印
import random
random.seed(20261218)
for x in random.sample(items, 8):
    print(f"--- {x['seg']}｜{x['qtype']}｜句 {x['sent_no']}｜{x['t0']}–{x['t1']}")
    print("  Q:", x["stem"])
    if x["qtype"] == "单选":
        for k, o in enumerate(x["options"]):
            print(f"   {'ABCD'[k]}. {o}" + ("   ←答案" if k == x["answer_index"] else ""))
    else:
        for k, p in enumerate(x["answer_points"], 1):
            print(f"   {k}. {p}")
    print("  析:", x["analysis"][:150])
