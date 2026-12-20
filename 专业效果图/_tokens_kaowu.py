# -*- coding: utf-8 -*-
"""考务+配图 token 台账汇总：从各 _gen_log 聚合 usage → 考务配图_token台账.md"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / '考务配图_token台账.md'

SOURCES = [
    ('配图精修（astra_llmapi 高推理）', BASE / '_figures' / '_gen_log.jsonl', lambda r: r.get('batch') == 'fix'),
    ('练习题库生成（astra_llmapi 高推理）', BASE / '_qbank' / '_gen_log.jsonl', lambda r: True),
    ('课程教学纲要（astra_llmapi 高推理）', BASE / '_outline_parts' / '_log.jsonl', lambda r: True),
    ('阶段练习卷与参考答案（astra_llmapi 高推理）', BASE / '_papers_log.jsonl', lambda r: True),
]

rows = []
for name, p, flt in SOURCES:
    if not p.exists():
        rows.append((name, 0, 0, 0, 0, 0))
        continue
    n = pt = ct = 0
    for line in p.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if not flt(r):
            continue
        u = r.get('usage') or {}
        n += 1
        pt += u.get('prompt_tokens', 0) or 0
        ct += u.get('completion_tokens', 0) or 0
    rows.append((name, n, pt, ct, pt + ct, round(ct / max(pt, 1), 2)))

# 探活调用（不入 jsonl）：2,062 total（1965 prompt + 97 completion）
probe = (1, 1965, 97)
tot_n = sum(r[1] for r in rows) + probe[0]
tot_pt = sum(r[2] for r in rows) + probe[1]
tot_ct = sum(r[3] for r in rows) + probe[2]

lines = ['# 《专业效果图》（14731）考务与配图精修 token 台账 v1.0\n',
         '> **产线**：llmapi.pro 直连 astra 6.3（effort=high）单通道；记录窗口＝2026-12-20 「完成除了视频线的其他部分」一轮。',
         '> **口径**：与线上实践 token 台账同口径——按调用计 prompt/completion；探活调用单列；无重试损耗（24 批题库零重试）。\n',
         '| 阶段 | 调用数 | prompt | completion | 合计 | 出入比 |',
         '|---|---:|---:|---:|---:|---:|']
for name, n, pt, ct, tt, ratio in rows:
    lines.append(f'| {name} | {n} | {pt:,} | {ct:,} | {tt:,} | {ratio} |')
lines.append(f'| 通道探活 | {probe[0]} | {probe[1]:,} | {probe[2]:,} | {probe[1]+probe[2]:,} | — |')
lines.append(f'| **合计** | **{tot_n}** | **{tot_pt:,}** | **{tot_ct:,}** | **{tot_pt+tot_ct:,}** | {round(tot_ct/max(tot_pt,1),2)} |')
lines += ['',
          '> 说明：① 配图精修 2 幅（fig-01-01 南窗比例、fig-02-01 洇边画法）走单幅重生成脚本 `_figs_fix.py`；',
          '> ② 题库 24 批（12 章×2）`_qbank_run_all.py` 串行批跑，24/24 一次通过零重试；',
          '> ③ 教学纲要 3 段×2 轮（首轮 25,754 B 偏薄→加深规格重生成 40,822 B，6 次调用全计）；',
          '> ④ 阶段练习卷 A＋参考答案各 1 次调用；⑤ 依据指针补精/规整为本地脚本，不耗 token。']
OUT.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('写', OUT.name, OUT.stat().st_size, 'B')
print(f'合计 {tot_n} 次调用 {tot_pt+tot_ct:,} tokens（prompt {tot_pt:,} / completion {tot_ct:,}）')
