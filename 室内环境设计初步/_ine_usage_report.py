# -*- coding: utf-8 -*-
"""_ine_usage_report.py — 汇总 runs/ine-* 的 model usage 账（按段/按阶段）。"""
import json
import pathlib
import sys

ROOT = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
B1 = ["ine-00", "ine-1-01", "ine-1-02", "ine-1-03", "ine-1-04", "ine-1-05",
      "ine-2-01", "ine-2-02", "ine-2-03", "ine-2-04", "ine-2-05",
      "ine-3-01", "ine-3-02", "ine-3-03", "ine-3-04", "ine-3-05"]


def load(sid):
    p = ROOT / "runs" / sid / "usage_ledger.jsonl"
    recs = []
    if p.exists():
        for ln in p.read_text(encoding="utf-8").splitlines():
            ln = ln.strip()
            if ln:
                recs.append(json.loads(ln))
    return recs


def main():
    order = sys.argv[1:] or B1
    grand = {"prompt": 0, "completion": 0, "total": 0}
    by_stage = {}
    total_rows = 0
    for sid in order:
        recs = load(sid)
        if not recs:
            print(f"{sid}: NO-USAGE")
            continue
        s = {"prompt": 0, "completion": 0, "total": 0}
        st = {}
        for r in recs:
            u = r.get("usage") or {}
            pr = int(u.get("prompt_tokens") or 0)
            co = int(u.get("completion_tokens") or 0)
            tt = int(u.get("total_tokens") or (pr + co))
            s["prompt"] += pr; s["completion"] += co; s["total"] += tt
            a = st.setdefault(r.get("stage", "?"), [0, 0, 0, 0])
            a[0] += 1; a[1] += pr; a[2] += co; a[3] += tt
        for k in grand:
            grand[k] += s[k]
        total_rows += len(recs)
        print(f"{sid}: calls={len(recs)} prompt={s['prompt']} completion={s['completion']} total={s['total']} :: " +
              "; ".join(f"{k}×{v[0]}({v[1]}/{v[2]})" for k, v in st.items()))
        for k, v in st.items():
            g = by_stage.setdefault(k, [0, 0, 0, 0])
            for i in range(4):
                g[i] += v[i]
    print("STAGES: " + "; ".join(f"{k} calls={v[0]} prompt={v[1]} completion={v[2]} total={v[3]}"
                                 for k, v in by_stage.items()))
    print(f"GRAND calls={total_rows} prompt={grand['prompt']} completion={grand['completion']} total={grand['total']}")


if __name__ == "__main__":
    main()
