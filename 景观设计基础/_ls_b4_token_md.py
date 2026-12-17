# -*- coding: utf-8 -*-
"""_ls_b4_token_md.py — B4 十六段按阶段 token 台账（脚本/提示词/模型调用/重试/配音剪辑/总计）。"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LS = ROOT / "景观设计基础"
SPEC = json.loads((LS / "_ls_b4_spec.json").read_text(encoding="utf-8"))
SIDS = [s["seg"] for s in SPEC["segments"]]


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
    stages = {}
    for r in recs:
        u = r.get("usage") or {}
        t = int(u.get("total_tokens") or 0)
        st = r.get("stage", "")
        stages[st] = stages.get(st, 0) + t
        if st == "storyboard":
            sb += t
        elif st.startswith("decide"):
            prompt += t
            calls["decide"] += 1
        elif st == "codegen":
            codegen += t
            calls["codegen"] += 1
        elif "retry" in st or "repair" in st:
            retry += t
            calls["retry"] += 1
        else:
            retry += t
    total = sb + prompt + codegen + retry
    vals = [sb, prompt, codegen, retry, 0, total]
    for i, v in enumerate(vals):
        grand[i] += v
    rows.append((sid, title_of(sid), vals, calls, stages))

lines = []
lines.append("# 《景观设计基础》B4 十六段 token 台账（按阶段）")
lines.append("")
lines.append("- 日期：2026-12-18｜模型：llmapi.pro `gpt-6.2-sol` 高推理（16 段，`--model solapi --effort high`；第 10—12 章，全书 62/62 收官）")
lines.append("- 口径：**脚本**＝topic 人工定稿＋storyboard 确定性机读封装（0 token）；**提示词**＝decide_stepA＋decide_stepB；"
             "**模型调用**＝codegen；**重试**＝codegen_retry_subtitle_gate（字幕带静态门禁就地重生成）＋probe_repair_N（渲染前文字探针报运行错后的定点修复）；"
             "**配音剪辑**＝CosyVoice v2 TTS＋本地渲染／NVENC 编码／mux，API token 0。")
lines.append("- 数据源：`runs/<sid>/usage_ledger.jsonl`（`pipeline.produce` 逐调用原账，含 cache／reasoning 明细字段）。")
lines.append("- 另计说明：B4 的 16 段 topic 草稿在制作用会话里由 subagent 起草＋人工校验，平台未回传 subagent token 用量，**不并入本表**；管道内 LLM 调用 100% 入账。")
lines.append("")
lines.append("| 段 | 标题 | 脚本(storyboard) | 提示词(decide) | 模型调用(codegen) | 重试 | 配音剪辑 | 总计 |")
lines.append("|---|---|---:|---:|---:|---:|---:|---:|")
for sid, title, v, calls, stages in rows:
    lines.append(f"| {sid} | {title} | {v[0]:,} | {v[1]:,} | {v[2]:,} | {v[3]:,} | 0 | **{v[5]:,}** |")
lines.append(f"| **合计（16 段）** | | **{grand[0]:,}** | **{grand[1]:,}** | **{grand[2]:,}** | **{grand[3]:,}** | **0** | **{grand[5]:,}** |")
lines.append("")
lines.append("## 分阶段说明")
lines.append("")
dec = sum(r[3]["decide"] for r in rows)
cod = sum(r[3]["codegen"] for r in rows)
ret = sum(r[3]["retry"] for r in rows)
lines.append(f"- 脚本（storyboard）：0 tok —— 16 段 storyboard 全部由 `_ls_build_sb.py` 由定稿 topic 确定性生成（54 句逐句照抄，无 LLM 调用）")
lines.append(f"- 提示词 decide（stepA＋stepB）：{dec} 次调用，{grand[1]:,} tok")
lines.append(f"- 模型调用 codegen：{cod} 次调用，{grand[2]:,} tok")
lines.append(f"- 重试（字幕带门禁就地重生成／repair）：{ret} 次调用，{grand[3]:,} tok")
lines.append(f"- 配音剪辑：CosyVoice v2（`cosy:cosyvoice-v2/longxiaochun_v2`）＋Chrome 抓帧＋`h264_nvenc`＋mux 烧字幕，API token 0")
lines.append(f"- **本批合计 LLM token：{grand[5]:,} tok**（均摊 {grand[5] // max(1, len(rows)):,} tok/段）")
lines.append("")
lines.append("## 逐段分阶段明细（原账）")
lines.append("")
for sid, title, v, calls, stages in rows:
    st = "，".join(f"{k} {n:,}" for k, n in sorted(stages.items()))
    lines.append(f"- `{sid}` {title}：{st or '（无 LLM 调用记录）'}")
lines.append("")
(LS / "视频课件_B4_token台账.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("wrote token md, total", grand[5])
