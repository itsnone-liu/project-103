# -*- coding: utf-8 -*-
"""_quiz_ls_brief.py — 生成 runs/_quiz_ls/_BRIEF.md 的逐段任务表（真实标题＋允许句号区间）。"""
import sys
from pathlib import Path

sys.path.insert(0, r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
from _quiz_lib import seg_list, qtype_plan, title, timing  # noqa: E402

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
P = ROOT / "runs" / "_quiz_ls" / "_BRIEF.md"

t = P.read_text(encoding="utf-8")
marker = "| # | 段 | 题型 | 允许句号 | 段标题（以 topic 文件为准） |"
if marker not in t:
    marker = "| # | 段 | 题型 | 允许句号 | 段标题 |"
head = t.split(marker)[0]
lines = [marker, "|---|---|---|---|---|"]
plan = qtype_plan("ls")
for i, seg in enumerate(seg_list("ls"), 1):
    tj = timing(seg)
    tot, st = tj["total"], tj["starts"]
    ok = [k + 1 for k in range(len(st)) if 0.20 <= st[k] / tot <= 0.85]
    lines.append(f"| {i} | {seg} | {plan[seg]} | {min(ok)}—{max(ok)} | {title(seg)} |")
tail = "\n> 说明：**段标题只是索引**，一切以 `runs/<seg>/topic-<seg>.md` 的实际内容为准。\n"
P.write_text(head + "\n".join(lines) + "\n" + tail, encoding="utf-8")
print("brief ok", P.stat().st_size, "B;", len(lines) - 2, "rows")
print("\n".join(lines[:8]))
print("\n".join(lines[-3:]))
