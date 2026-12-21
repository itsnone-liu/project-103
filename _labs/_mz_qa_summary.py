# -*- coding: utf-8 -*-
"""_mz_qa_summary.py — MZ-L01—L06 门禁/selftest/体积/token 汇总（供实验方案与台账）。"""
import json, hashlib
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
Q = json.loads((ROOT / "_labs" / "queue.json").read_text(encoding="utf-8-sig"))
SPECS = [s for s in Q if s.get("course") == "模型制作"]

tot = {"design": 0, "gen": 0, "retry": 0}
rows = []
for s in SPECS:
    d = ROOT / s["dir"]
    qa = json.loads((d / "qa_result.json").read_text(encoding="utf-8"))
    lg = json.loads((d / "labgen_result.json").read_text(encoding="utf-8"))
    page = d / s["page"]
    sha = hashlib.sha256(page.read_bytes()).hexdigest()
    st = (qa.get("diag") or {}).get("selftest") or {}
    ex = (qa.get("diag") or {}).get("extra") or {}
    sm = (qa.get("diag") or {}).get("smoke") or {}
    ck = qa["checks"]
    tg = td = tr = 0
    u = d / "usage.json"
    if u.exists():
        for c in json.loads(u.read_text(encoding="utf-8")).get("calls", []):
            p = c.get("purpose", "")
            t = (c.get("usage") or {}).get("total_tokens", 0)
            if p == "design spec":
                td += t
            elif p == "codegen gen":
                tg += t
            else:
                tr += t
    tot["design"] += td; tot["gen"] += tg; tot["retry"] += tr
    rows.append((s["id"], s["page"], page.stat().st_size, sha[:12], qa["pass"],
                 f"{sum(1 for v in ck.values() if v)}/{len(ck)}", f"{st.get('passed')}/{st.get('total')}",
                 ex.get("n"), sm.get("steps"), td, tg, tr, td + tg + tr))
    print(f"{s['id']} {s['page']:18s} {page.stat().st_size:7d}B sha={sha[:12]} pass={qa['pass']} "
          f"gates={sum(1 for v in ck.values() if v)}/{len(ck)} selftest={st.get('passed')}/{st.get('total')} "
          f"extra={ex.get('n')} smoke={sm.get('steps')} tok={td+tg+tr:,}")

print(f"\n合计：{len(rows)} 卡；正文 {sum(r[2] for r in rows):,} B；"
      f"token 设计 {tot['design']:,}＋生成 {tot['gen']:,}＋重试 {tot['retry']:,}＝{sum(tot.values()):,}")
