# -*- coding: utf-8 -*-
"""_xgt_tokens.py — 专业效果图线上实践 12 卡 token 汇总（按阶段，供线上实践_token台账.md）。
口径同 LS：设计任务书＝design spec；代码生成＝codegen gen；重试＝codegen regen*/repair*；
门禁与三场景为本地 Chrome，0 token。用法：python -X utf8 _labs/_xgt_tokens.py
"""
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
QUEUE = json.loads((ROOT / "_labs" / "queue.json").read_text(encoding="utf-8-sig"))
SPECS = [s for s in QUEUE if s.get("course") == "专业效果图"]

tot = {"design": 0, "gen": 0, "retry": 0}
print("| 卡 | 实验 | 设计任务书 | 代码生成 | 重试 | 门禁(QA) | 三场景 | 总计 |")
print("|---|---|---:|---:|---:|---:|---:|---:|")
n_llm = 0
n_reg = 0
for s in SPECS:
    u = ROOT / s["dir"] / "usage.json"
    d = g = r = 0
    if u.exists():
        calls = json.loads(u.read_text(encoding="utf-8")).get("calls", [])
        n_llm += len(calls)
        for c in calls:
            p = c.get("purpose", "")
            t = (c.get("usage") or {}).get("total_tokens", 0)
            if p == "design spec":
                d += t
            elif p == "codegen gen":
                g += t
            else:
                r += t
                n_reg += 1
    tot["design"] += d
    tot["gen"] += g
    tot["retry"] += r
    print(f"| {s['id']} | {s['plan_row']} | {d:,} | {g:,} | {r:,} | 0 | 0 | **{d+g+r:,}** |")
T = sum(tot.values())
print(f"| **合计（{len(SPECS)} 卡）** | | **{tot['design']:,}** | **{tot['gen']:,}** | **{tot['retry']:,}** | **0** | **0** | **{T:,}** |")
print(f"\nLLM 调用 {n_llm} 次（含重试 {n_reg} 次）；合计 {T:,} tok")
