# -*- coding: utf-8 -*-
"""_ls_b4_alignchk.py — 校验 sceneFns 数组顺序与 topic 54 句是否一一对齐（best-match 复核）。"""
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
CJK = re.compile(r"[\u4e00-\u9fff]")


def bigr(s):
    c = "".join(CJK.findall(s))
    return {c[i:i + 2] for i in range(len(c) - 1)}


for seg in sys.argv[1:]:
    t = (ROOT / "runs" / seg / "code" / "index.html").read_text(encoding="utf-8")
    m = re.search(r"const sceneFns\s*=\s*\[(.*?)\];", t, re.S)
    if not m:
        print(f"=== {seg}: 无 sceneFns 数组（不走数组分派），跳过")
        continue
    fns = re.findall(r"(\w+)\s*(?:,|\])", m.group(1))
    # 函数体
    bodies = {}
    for mm in re.finditer(r"function (\w+)\(", t):
        name = mm.group(1)
        i = t.find("{", mm.end())
        if i < 0:
            continue
        depth, j = 0, i
        while j < len(t):
            if t[j] == "{":
                depth += 1
            elif t[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        bodies[name] = t[i:j + 1]
    topic = (ROOT / "runs" / seg / f"topic-{seg}.md").read_text(encoding="utf-8")
    S = {int(mm.group(1)): mm.group(2).strip() for mm in re.finditer(r"^(\d{1,2})\.\s+(.+)$", topic, re.M)}
    sb = {k: bigr(v) for k, v in S.items()}
    print(f"=== {seg} sceneFns={len(fns)} sentences={len(S)}")
    bad = 0
    for i, fn in enumerate(fns):
        body = bodies.get(fn, "")
        txts = re.findall(r"['\"]([^'\"]*[\u4e00-\u9fff][^'\"]*)['\"]", body)
        bb = bigr("".join(txts))
        best, score = None, 0.0
        for n, b in sb.items():
            if not b:
                continue
            sc = len(bb & b) / max(1, len(b))
            if sc > score:
                best, score = n, sc
        exp = i + 1
        tag = "" if best == exp or abs((best or 0) - exp) <= 0 else f"  <<< 期望 {exp}"
        if tag and score > 0.12:
            bad += 1
        print(f"  idx{i:>2} {fn:<16} best句={best} ({score:.2f}){tag}")
    print(f"  mismatches(score>0.12): {bad}")
