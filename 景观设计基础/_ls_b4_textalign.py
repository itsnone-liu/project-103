# -*- coding: utf-8 -*-
"""_ls_b4_textalign.py — 运行时文案对齐体检：逐句中点抓画布文案，与 topic 54 句做 bigram 匹配，查错位/空句。

用法: python 景观设计基础/_ls_b4_textalign.py [seg …]
输出: 每段一行汇总 ＋ 明细（--verbose 时逐句打印）
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
DUMP = ROOT / "景观设计基础" / "_ls_b4_textdump.mjs"
SPEC = json.loads((ROOT / "景观设计基础" / "_ls_b4_spec.json").read_text(encoding="utf-8"))
ALL = [s["seg"] for s in SPEC["segments"]]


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


verbose = "--verbose" in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith("--")]
segs = args or ALL

for seg in segs:
    sents = sentences(seg)
    tj = json.loads((ROOT / "audio" / f"timing_{seg}.json").read_text(encoding="utf-8"))
    times = [round((s + e) / 2, 2) for s, e in zip(tj["starts"], tj["ends"])]
    r = subprocess.run(["node", str(DUMP), f"--html=runs/{seg}/code/index.html",
                        "--times=" + ",".join(f"{t:.2f}" for t in times)],
                       cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        data = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        print(f"{seg}: DUMP-FAIL {(r.stdout or '')[-200:]} {(r.stderr or '')[-200:]}")
        continue
    out = data["out"]
    bad, empty, rows, errs = [], [], [], []
    for i, rec in enumerate(out):
        vis = " ".join(rec["texts"])[:1200]
        if rec.get("err"):
            errs.append((i + 1, rec["err"]))
            rows.append((i + 1, -2, 0.0, 0, "ERR " + rec["err"]))
            continue
        if rec["n"] == 0:
            empty.append(i + 1)
            rows.append((i + 1, -1, 0.0, 0, vis))
            continue
        bi, bs = -1, 0.0
        for j, s in enumerate(sents):
            sc = score(vis, s)
            if sc > bs:
                bi, bs = j, sc
        rows.append((i + 1, bi + 1, round(bs, 2), rec["n"], vis))
        if bi + 1 != i + 1:
            bad.append((i + 1, bi + 1, round(bs, 2)))
    # 位移剖面：delta=+1 明显高于 0 → 整段晚一句（1-based 错位）
    prof = {}
    for d in (-2, -1, 0, 1, 2):
        vals = []
        for i, rec in enumerate(out):
            j = i + d
            if 0 <= j < len(sents) and rec["texts"]:
                vals.append(score(" ".join(rec["texts"]), sents[j]))
        prof[d] = round(sum(vals) / len(vals), 3) if vals else 0.0
    print(f"{seg}: 句数={len(out)} empty={empty} off={len(bad)} errs={errs[:4]} "
          f"delta={prof} {bad[:14]}")
    if verbose:
        for n, b, s, cnt, vis in rows:
            print(f"   #{n:<3} best={b:<3} s={s:<5} n={cnt:<3} {vis[:110]}")
