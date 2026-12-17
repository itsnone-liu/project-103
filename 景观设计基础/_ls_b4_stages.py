# -*- coding: utf-8 -*-
"""_ls_b4_stages.py — 汇总 B4 十六段 usage_ledger.jsonl 的分阶段 token/调用次数（给台账与返工记录用）。"""
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
LS = ROOT / "景观设计基础"
SPEC = json.loads((LS / "_ls_b4_spec.json").read_text(encoding="utf-8"))
SIDS = [s["seg"] for s in SPEC["segments"]]

per_stage = defaultdict(lambda: [0, 0])   # stage -> [tokens, calls]
per_seg = {}
for sid in SIDS:
    ul = ROOT / "runs" / sid / "usage_ledger.jsonl"
    seg_tot = 0
    seg_stage = defaultdict(int)
    if ul.exists():
        for ln in ul.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            rec = json.loads(ln)
            st = rec.get("stage", "?")
            tok = int((rec.get("usage") or {}).get("total_tokens", 0) or 0)
            per_stage[st][0] += tok
            per_stage[st][1] += 1
            seg_tot += tok
            seg_stage[st] += tok
    per_seg[sid] = (seg_tot, dict(seg_stage))

print("== 分阶段 ==")
for st, (tok, n) in sorted(per_stage.items(), key=lambda x: -x[1][0]):
    print(f"{st:<34} {tok:>10,} tok  calls={n}")
print("TOTAL", f"{sum(v[0] for v in per_stage.values()):,}")
print("\n== 逐段 ==")
for sid in SIDS:
    tok, st = per_seg[sid]
    extra = ",".join(k for k in st if k not in ("storyboard", "tts", "decide", "codegen"))
    print(f"{sid:<10} {tok:>9,}  {('| ' + extra) if extra else ''}")
