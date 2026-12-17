# -*- coding: utf-8 -*-
"""_ls_b4_scenemap2.py — 把 drawSceneN 的文本与 topic 54 句做 best-match，查场景错位（哪一句起偏）。"""
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
seg = sys.argv[1]
t = (ROOT / "runs" / seg / "code" / "index.html").read_text(encoding="utf-8")
lines = t.splitlines()
starts = [(i, m.group(1)) for i, l in enumerate(lines) if (m := re.search(r"function drawScene(\d+)", l))]
topic = (ROOT / "runs" / seg / f"topic-{seg}.md").read_text(encoding="utf-8")
S = {}
for m in re.finditer(r"^(\d{1,2})\.\s+(.+)$", topic, re.M):
    S[int(m.group(1))] = m.group(2).strip()
CJK = re.compile(r"[\u4e00-\u9fff]")


def bigr(s):
    c = "".join(CJK.findall(s))
    return {c[i:i + 2] for i in range(len(c) - 1)}


sb = {k: bigr(v) for k, v in S.items()}
for k, (i, num) in enumerate(starts):
    end = starts[k + 1][0] if k + 1 < len(starts) else len(lines)
    body = "\n".join(lines[i:end])
    txts = re.findall(r"['\"]([^'\"]*[\u4e00-\u9fff][^'\"]*)['\"]", body)
    bb = bigr("".join(txts))
    best, score = None, 0
    for n, b in sb.items():
        if not b:
            continue
        sc = len(bb & b) / max(1, len(b))
        if sc > score:
            best, score = n, sc
    exp = int(num) + 1
    delta = "" if best == exp else f"  <<< 期望句 {exp}"
    print(f"scene{num:>2} → best 句 {best:>2} ({score:.2f}){delta}")
