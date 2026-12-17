# -*- coding: utf-8 -*-
"""_ls_b3_topic_audit.py — 15 段 topic 的结构性复核（图/角标/时间轴/字数预算 vs 实际）。"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LS = ROOT / "景观设计基础"
spec = {s["seg"]: s for s in json.loads((LS / "_ls_b3_spec.json").read_text(encoding="utf-8"))["segments"]}

CLS = {  # fig -> 类别（读本配图位规划口径）
    "fig-07-01": "B", "fig-07-02": "A", "fig-07-03": "A", "fig-07-04": "A", "fig-07-05": "B",
    "fig-07-06": "F", "fig-07-07": "B", "fig-07-08": "C",
    "fig-08-01": "B", "fig-08-02": "C", "fig-08-03": "A", "fig-08-04": "A", "fig-08-05": "A",
    "fig-08-06": "F", "fig-08-07": "B", "fig-08-08": "C",
    "fig-09-01": "B", "fig-09-02": "A", "fig-09-03": "A", "fig-09-04": "C", "fig-09-05": "A",
    "fig-09-06": "B", "fig-09-07": "A", "fig-09-08": "C",
}
bad = 0
for seg, sp in spec.items():
    t = (ROOT / "runs" / seg / f"topic-{seg}.md").read_text(encoding="utf-8")
    figs = sorted(set(re.findall(r"fig-\d\d-\d\d", t)))
    want = sorted(sp["figures"])
    marks = re.findall(r"图 (\d+)-(\d+) · ([ABCF])类", t)
    cls_ok = all(CLS.get(f"fig-{a.zfill(2)}-{b.zfill(2)}") == c for a, b, c in marks)
    secs = t.split("## 口播稿")[1]
    sents = [re.sub(r"^\s*\d+\.\s*", "", l.strip()) for l in secs.splitlines()
             if re.match(r"^\s*\d+\.\s", l.strip())]
    # 六节表
    rows = []
    for l in t.splitlines():
        m = re.match(r"^\|\s*[一二三四五六]\s.*\|\s*(\d+)\s*[—\-]\s*(\d+)\s*\|?\s*\|?\s*(\d+)\s*[—\-]\s*(\d+)\s*s?\s*\|\s*(\d+)\s*\|", l)
        if m:
            rows.append(tuple(int(x) for x in m.groups()))
    cont = rows and rows[0][0] == 1 and rows[-1][1] == 54 and all(rows[i][1] + 1 == rows[i + 1][0] for i in range(len(rows) - 1))
    tcont = rows and rows[0][2] == 0 and rows[-1][3] == 300 and all(abs(rows[i][3] - rows[i + 1][2]) <= 1 for i in range(len(rows) - 1))
    sum_decl = sum(r[4] for r in rows)
    real = sum(len(s) for s in sents)
    ok = (figs == want and cls_ok and cont and tcont and abs(sum_decl - real) <= 12)
    if not ok:
        bad += 1
    print(f"{'OK ' if ok else 'BAD'} {seg} figs={figs} want={want} cls={cls_ok} "
          f"sent_cont={bool(cont)} time_cont={bool(tcont)} chars={real} budget={sum_decl} "
          f"marks={['图%s-%s·%s' % m for m in marks]}")
print("BAD:", bad)
