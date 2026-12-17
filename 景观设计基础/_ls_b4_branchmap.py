# -*- coding: utf-8 -*-
"""_ls_b4_branchmap.py — 把代码里每个 `i===N` 分支的可见文案与 topic 54 句做 bigram 匹配，检查句号错位。

用法: python 景观设计基础/_ls_b4_branchmap.py ls-12-03 [seg2 …]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")


def sentences(seg):
    txt = (ROOT / "runs" / seg / f"topic-{seg}.md").read_text(encoding="utf-8")
    body = txt.split("## 口播稿")[1]
    return [re.sub(r"^\s*\d+\.\s*", "", l.strip()) for l in body.splitlines()
            if re.match(r"^\s*\d+\.\s", l.strip())]


def bigrams(s):
    s = re.sub(r"[^\u4e00-\u9fff]", "", s)
    return {s[i:i + 2] for i in range(len(s) - 1)}


def score(a, b):
    A, B = bigrams(a), bigrams(b)
    if not A or not B:
        return 0.0
    return len(A & B) / min(len(A), len(B))


for seg in sys.argv[1:]:
    sents = sentences(seg)
    code = (ROOT / "runs" / seg / "code" / "index.html").read_text(encoding="utf-8")
    print(f"=== {seg}  sentences={len(sents)}")
    rows = []
    for m in re.finditer(r"\bi===(\d+)", code):
        n = int(m.group(1))
        # 找该条件后第一个 '{'，并配对花括号取分支体
        j = code.find("{", m.end())
        if j < 0 or j - m.end() > 40:
            continue
        depth, k = 0, j
        while k < len(code):
            if code[k] == "{":
                depth += 1
            elif code[k] == "}":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        body = code[j:k]
        strs = re.findall(r'"([^"]{2,40})"|\'([^\']{2,40})\'', body)
        vis = " ".join(a or b for a, b in strs)
        if not re.search(r"[\u4e00-\u9fff]", vis):
            continue
        best_i, best_s = -1, 0.0
        for idx, s in enumerate(sents):
            sc = score(vis, s)
            if sc > best_s:
                best_i, best_s = idx, sc
        rows.append((n, best_i + 1, round(best_s, 2), vis[:90]))
    for n, b, s, vis in rows:
        flag = "" if n == b else f"  <-- 差 {b - n:+d}"
        print(f"  i=={n:<3} best句={b:<3} s={s:<4} | {vis}{flag}")
