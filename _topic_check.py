# -*- coding: utf-8 -*-
"""校验 topic 口播稿：句数、字数、最长句、教材图出现次数。

用法: python _topic_check.py runs/gc-9-01/topic-gc-9-01.md [...]
"""
import io
import re
import sys

for p in sys.argv[1:]:
    s = io.open(p, encoding="utf-8").read()
    m = re.search(r"##\s*口播稿.*?\n(.*)$", s, re.S)
    if not m:
        print("%s: NO 口播稿" % p)
        continue
    lines = [ln.strip() for ln in m.group(1).split("\n") if re.match(r"^\d+\.\s*\S", ln.strip())]
    texts = [re.sub(r"^\d+\.\s*", "", ln) for ln in lines]
    texts = [re.sub(r"[（(].*?[）)]$", "", t).strip() for t in texts]
    lens = [len(t) for t in texts]
    total = sum(lens)
    flags = []
    if not 50 <= len(texts) <= 54:
        flags.append("句数")
    if not 1450 <= total <= 1600:
        flags.append("字数")
    if lens and max(lens) > 34:
        flags.append("最长句%d" % max(lens))
    figs = len(re.findall(r"教材图\s*\d+-\d+", s))
    print("%-34s 句=%d 字=%d 最长=%d 图提及=%d %s" % (
        p.split("\\")[-1], len(texts), total, max(lens) if lens else 0, figs,
        "OK" if not flags else "FLAG:" + ",".join(flags)))