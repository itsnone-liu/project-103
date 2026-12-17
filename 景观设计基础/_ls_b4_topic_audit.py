# -*- coding: utf-8 -*-
"""_ls_b4_topic_audit.py — B4 16 段 topic 的结构性复核（图/角标/时间轴/字数预算 vs 实际）。

图类从 `_figures/_manifest_figs_v1.0.json` 读（不手抄）。
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LS = ROOT / "景观设计基础"
spec = {s["seg"]: s for s in json.loads((LS / "_ls_b4_spec.json").read_text(encoding="utf-8"))["segments"]}
CLS = {it["fig"]: it["cls"] for it in json.loads((LS / "_figures" / "_manifest_figs_v1.0.json").read_text(encoding="utf-8"))["files"]}

bad = 0
for seg, sp in spec.items():
    p = ROOT / "runs" / seg / f"topic-{seg}.md"
    if not p.exists():
        print(f"BAD {seg} topic 不存在")
        bad += 1
        continue
    t = p.read_text(encoding="utf-8")
    figs = sorted(set(re.findall(r"fig-\d\d-\d\d", t)))
    want = sorted(sp["figures"])
    marks = re.findall(r"图 (\d+)-(\d+) · ([ABCF])类", t)
    cls_ok = all(CLS.get(f"fig-{a.zfill(2)}-{b.zfill(2)}") == c for a, b, c in marks)
    # 每张对证图都要在标记里出现过
    marked = {f"fig-{a.zfill(2)}-{b.zfill(2)}" for a, b, c in marks}
    all_marked = set(want) <= marked
    secs = t.split("## 口播稿")[1]
    sents = [re.sub(r"^\s*\d+\.\s*", "", l.strip()) for l in secs.splitlines()
             if re.match(r"^\s*\d+\.\s", l.strip())]
    rows = []
    for l in t.splitlines():
        m = re.match(r"^\|\s*[一二三四五六]\s.*\|\s*(\d+)\s*[—\-]\s*(\d+)\s*\|?\s*\|?\s*(\d+)\s*[—\-]\s*(\d+)\s*s?\s*\|\s*(\d+)\s*\|", l)
        if m:
            rows.append(tuple(int(x) for x in m.groups()))
    cont = bool(rows) and rows[0][0] == 1 and rows[-1][1] == 54 and all(rows[i][1] + 1 == rows[i + 1][0] for i in range(len(rows) - 1))
    tcont = bool(rows) and rows[0][2] == 0 and rows[-1][3] == 300 and all(abs(rows[i][3] - rows[i + 1][2]) <= 1 for i in range(len(rows) - 1))
    sum_decl = sum(r[4] for r in rows)
    real = sum(len(s) for s in sents)
    # 片尾路标
    tail_ok = True
    if sp.get("next"):
        tail_ok = (f"下一段 {sp['next']}" in t) or (sp["next"] in sents[-1])
    else:
        tail_ok = "下一段" in t
    ok = (figs == want and cls_ok and all_marked and cont and tcont and abs(sum_decl - real) <= 12 and tail_ok)
    if not ok:
        bad += 1
    print(f"{'OK ' if ok else 'BAD'} {seg} figs_ok={figs == want} cls={cls_ok} marked={all_marked} "
          f"sent={cont} time={tcont} chars={real} budget={sum_decl} tail={tail_ok} "
          f"marks={['图%s-%s·%s' % m for m in marks]}")
print("BAD:", bad)
