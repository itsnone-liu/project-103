# -*- coding: utf-8 -*-
"""_ine_token_md_b3.py — B3 十五段按阶段 token 台账（脚本/提示词/模型调用/重试/配音剪辑/总计）。"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
INE = ROOT / "室内环境设计初步"
SIDS = [f"ine-{c}-{i:02d}" for c in (7, 8, 9) for i in range(1, 6)]


def title_of(sid):
    txt = (ROOT / "runs" / sid / f"topic-{sid}.md").read_text(encoding="utf-8-sig")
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
    total = sb + prompt + codegen + retry
    vals = [sb, prompt, codegen, retry, 0, total]
    for i, v in enumerate(vals):
        grand[i] += v
    rows.append((sid, title_of(sid), vals, calls))

lines = []
lines.append("# 《室内环境设计初步》B3 十五段 token 台账（按阶段）")
lines.append("")
lines.append("- 日期：2026-12-17｜模型：llmapi.pro `gpt-6.2-sol` 高推理（15 段）")
lines.append("- 口径：脚本＝storyboard（确定性装配，0 token）；提示词＝decide_stepA＋decide_stepB；"
             "模型调用＝codegen；重试＝codegen_retry_subtitle_gate＋repair；"
             "配音剪辑＝TTS（CosyVoice v2）＋本地渲染/mux，API token 0。")
lines.append("- 数据源：`runs/<sid>/usage_ledger.jsonl`（逐调用原账）；合计只统计已入账 LLM token，不含 TTS 字符与本地算力。")
lines.append("")
lines.append("| 段 | 标题 | 脚本(storyboard) | 提示词(decide) | 模型调用(codegen) | 重试 | 配音剪辑 | 总计 |")
lines.append("|---|---|---:|---:|---:|---:|---:|---:|")
for sid, title, v, calls in rows:
    lines.append(f"| {sid} | {title} | {v[0]:,} | {v[1]:,} | {v[2]:,} | {v[3]:,} | 0 | **{v[5]:,}** |")
lines.append(f"| **合计（15 段）** | | **{grand[0]:,}** | **{grand[1]:,}** | **{grand[2]:,}** | **{grand[3]:,}** | **0** | **{grand[5]:,}** |")
lines.append("")
lines.append("## 分阶段说明")
lines.append("")
dec = sum(r[3]["decide"] for r in rows)
cod = sum(r[3]["codegen"] for r in rows)
ret = sum(r[3]["retry"] for r in rows)
lines.append(f"- 提示词 decide：{dec} 次调用，{grand[1]:,} tok")
lines.append(f"- 模型调用 codegen：{cod} 次调用，{grand[2]:,} tok")
lines.append(f"- 重试：{ret} 次调用（含空帧修复与字幕门禁回修），{grand[3]:,} tok")
lines.append(f"- 本批合计新增 LLM token：{grand[5]:,} tok")
lines.append("")
lines.append("## 配音与剪辑")
lines.append("")
lines.append("- 配音：CosyVoice v2 龙小淳，speech_rate 0.92；15 段各 1 条整声，共 54 句／段；narration audit 15/15 PASS；API 计费按字符，不在 LLM token 台账内。")
lines.append("- 剪辑/渲染：15 段各本地 Chromium 分片渲染＋ffmpeg mux（单层 54 条字幕）；token 0。")
lines.append("- 重渲记录：7-01（首屏转场遮罩误盖全画面→改无遮罩；又补延“三把尺子”图示至 22.9 s，消除第 23—24 句空帧）、8-01（底部 y=1015 装饰带退出字幕带）、9-01（第 10 句提前显示五族行）、9-03（底部装饰线与左下圆退出字幕带），均未新增 LLM 调用；7-05/8-01/8-02/9-04 渲染期脚本报错由本机 repair 修正。")
lines.append("")
(INE / "视频课件_B3_token台账.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("written; grand", grand)
print("calls", sum(r[3]["decide"] for r in rows), sum(r[3]["codegen"] for r in rows), sum(r[3]["retry"] for r in rows))
