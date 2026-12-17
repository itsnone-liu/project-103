# -*- coding: utf-8 -*-
"""_ls_b3_seed_ledger_split.py — 把 runs/ls-7-03/usage_ledger.jsonl 里种子 v1 的 5 行移到 seedv1/ 留档，主档只留 B3 重做版 3 行。"""
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
wd = ROOT / "runs" / "ls-7-03"
p = wd / "usage_ledger.jsonl"
rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
old, new = rows[:5], rows[5:]
assert [r["stage"] for r in old] == ["storyboard", "decide_stepA", "decide_stepB", "codegen", "codegen_retry_subtitle_gate"], [r["stage"] for r in old]
assert [r["stage"] for r in new] == ["decide_stepA", "decide_stepB", "codegen"], [r["stage"] for r in new]
t_old = sum(int((r.get("usage") or {}).get("total_tokens", 0) or 0) for r in old)
t_new = sum(int((r.get("usage") or {}).get("total_tokens", 0) or 0) for r in new)
sp = wd / "seedv1" / "usage_ledger_seedv1.jsonl"
sp.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in old) + "\n", encoding="utf-8")
p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in new) + "\n", encoding="utf-8")
print(f"seedv1 rows={len(old)} tok={t_old}; b3 rows={len(new)} tok={t_new}")
