# -*- coding: utf-8 -*-
"""_ls_b4_budget_fix.py — 把 topic 六节表与逐节要点标题里的「字数」改成实测值，消除表实不符。"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for seg in sys.argv[1:]:
    p = ROOT / "runs" / seg / f"topic-{seg}.md"
    t = p.read_text(encoding="utf-8")
    head, body = t.split("## 口播稿")
    sents = [re.sub(r"^\s*\d+\.\s*", "", l.strip()) for l in body.splitlines()
             if re.match(r"^\s*\d+\.\s", l.strip())]
    assert len(sents) == 54, (seg, len(sents))
    rows = []
    for l in head.splitlines():
        m = re.match(r"^\|\s*([一二三四五六])\s.*\|\s*(\d+)\s*[—\-]\s*(\d+)\s*\|\s*(\d+)\s*[—\-]\s*(\d+)\s*s?\s*\|\s*(\d+)\s*\|", l)
        if m:
            rows.append((int(m.group(2)), int(m.group(3)), l))
    assert len(rows) == 6, (seg, len(rows))
    lines = head.splitlines()
    for i, (a, b, l) in enumerate(rows):
        n = sum(len(s) for s in sents[a - 1:b])
        old_tail = f"| {l.split('|')[-3].strip()} |"
        new = re.sub(r"(\|\s*)(\d+)(\s*\|\s*[^|]*\|\s*)$", lambda m: m.group(1) + str(n) + m.group(3), l)
        lines[lines.index(l)] = new
        # 逐节要点标题：### 一 …（第 a—b 句｜T—T s｜N 字）
        for j, hl in enumerate(lines):
            if hl.startswith("### ") and f"第 {a}—{b} 句" in hl:
                lines[j] = re.sub(r"｜\d+ 字）", f"｜{n} 字）", hl)
    head = "\n".join(lines)
    p.write_text(head + "## 口播稿" + body, encoding="utf-8")
    print(seg, "chars", sum(len(s) for s in sents), "-> budget aligned")
