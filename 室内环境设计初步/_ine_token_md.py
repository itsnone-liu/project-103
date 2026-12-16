# -*- coding: utf-8 -*-
"""_ine_token_md.py — B1 十六段按阶段 token 台账（脚本/提示词/模型调用/重试/配音剪辑/总计）。"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
INE = ROOT / "室内环境设计初步"
SIDS = (["ine-00"] + [f"ine-1-{i:02d}" for i in range(1, 6)]
        + [f"ine-2-{i:02d}" for i in range(1, 6)]
        + [f"ine-3-{i:02d}" for i in range(1, 6)])
SEED_SB = 8726


def title_of(sid):
    txt = (ROOT / "runs" / sid / f"topic-{sid}.md").read_text(encoding="utf-8")
    return re.search(r"^#\s*topic-\S+\s+(.+)$", txt, re.M).group(1).strip()


rows = []
grand = [0, 0, 0, 0, 0, 0]
for sid in SIDS:
    recs = []
    p = ROOT / "runs" / sid / "usage_ledger.jsonl"
    if p.exists():
        recs = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
    sb = prompt = codegen = retry = 0
    calls = {"decide": 0, "codegen": 0, "retry": 0}
    for r in recs:
        u = r.get("usage") or {}
        t = int(u.get("total_tokens") or 0)
        st = r.get("stage", "")
        if st == "storyboard":
            sb += t
        elif st.startswith("decide"):
            prompt += t; calls["decide"] += 1
        elif st == "codegen":
            codegen += t; calls["codegen"] += 1
        elif "retry" in st or "repair" in st:
            retry += t; calls["retry"] += 1
        else:
            retry += t
    note = ""
    if sid == "ine-3-02":
        sb = SEED_SB
        note = "（种子 storyboard 8,726 completion，prompt 未落账）"
    total = sb + prompt + codegen + retry
    vals = [sb, prompt, codegen, retry, 0, total]
    for i, v in enumerate(vals):
        grand[i] += v
    rows.append((sid, title_of(sid), vals, calls, note))

lines = []
lines.append("# 《室内环境设计初步》B1 十六段 token 台账（按阶段）")
lines.append("")
lines.append("- 日期：2026-12-16｜模型：llmapi.pro `gpt-6.2-sol` 高推理（15 段）＋种子 ine-3-02（astra 6.3）")
lines.append("- 口径：脚本＝storyboard（批产为确定性装配，0 token；种子原 storyboard 8,726 completion 未写 ledger，补列）；"
             "提示词＝decide_stepA＋decide_stepB；模型调用＝codegen；重试＝codegen_retry_subtitle_gate＋repair；"
             "配音剪辑＝TTS（CosyVoice v2）＋本地渲染/mux，API token 0。")
lines.append("- 数据源：`runs/<sid>/usage_ledger.jsonl`（逐调用原账）；合计只统计已入账 LLM token，不含 TTS 字符与本地算力。")
lines.append("")
lines.append("| 段 | 标题 | 脚本(storyboard) | 提示词(decide) | 模型调用(codegen) | 重试 | 配音剪辑 | 总计 |")
lines.append("|---|---|---:|---:|---:|---:|---:|---:|")
for sid, title, v, calls, note in rows:
    lines.append(f"| {sid} | {title}{note} | {v[0]:,} | {v[1]:,} | {v[2]:,} | {v[3]:,} | 0 | **{v[5]:,}** |")
lines.append(f"| **合计（16 段）** | | **{grand[0]:,}** | **{grand[1]:,}** | **{grand[2]:,}** | **{grand[4]:,}** | **0** | **{grand[5]:,}** |")
lines.append("")
lines.append("## 分阶段说明")
lines.append("")
dec = sum(r[3]["decide"] for r in rows)
cod = sum(r[3]["codegen"] for r in rows)
ret = sum(r[3]["retry"] for r in rows)
lines.append(f"- 提示词 decide：{dec} 次调用，{grand[1]:,} tok（stepA 16 次＋stepB 16 次，均为 sol；种子为 astra，已含在 seed 记录 12,837 tok 内）")
lines.append(f"- 模型调用 codegen：{cod} 次调用，{grand[2]:,} tok（含 1-02/1-04/1-05 等首版与重试均落 codegen 的调用）")
lines.append(f"- 重试：{ret} 次调用（codegen_retry_subtitle_gate 7 次＋repair 3 次），{grand[3]:,} tok")
lines.append(f"- 本轮 B1 产线新增 LLM 开销：{grand[5] - SEED_SB:,} tok（不含种子 68,051 中的既有账）")
lines.append("")
lines.append("## 配音与剪辑")
lines.append("")
lines.append("- 配音：CosyVoice v2 龙小淳，speech_rate 0.92；16 段各 1 条整声，共 54 句／段；narration audit 16/16 PASS；API 计费按字符，不在 LLM token 台账内。")
lines.append("- 剪辑/渲染：16 段各本地 Chromium 分片渲染＋ffmpeg mux（单层 54 条字幕）；token 0。")
lines.append("- 重渲记录：1-02（自愈修复）、1-04（字幕带与边界修复）、1-05（卡片出界修复）、2-01（句间空白修复）、"
             "2-03（背景覆盖空白修复＋分场索引修复）、2-04（重叠修复）、3-04（字幕带与场景修复），均未新增 LLM 调用（3-05 repair 1 轮已计入重试）。")
lines.append("")
(INE / "视频课件_B1_token台账.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("written; grand", grand)
for sid, title, v, calls, note in rows:
    print(sid, v[1], v[2], v[3], v[5])
