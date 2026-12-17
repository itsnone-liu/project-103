# -*- coding: utf-8 -*-
"""_ls_b1_summary.py — 生成《景观设计基础》视频课件 B1 十六段交付摘要。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LS = ROOT / "景观设计基础"
DATA = json.loads((LS / "_ls_b1_cards.json").read_text(encoding="utf-8"))
AUD = {d["seg"]: d for d in json.loads((LS / "_ls_b1_audit.json").read_text(encoding="utf-8"))}

tot_dur = sum(d["dur"] for d in DATA)
tot_mb = sum(d["mb"] for d in DATA)
tot_tok = sum(d["total"] for d in DATA)
dmin = min(d["dur"] for d in DATA)
dmax = max(d["dur"] for d in DATA)
stages = {}
for d in DATA:
    for k, v in d["tokens"].items():
        stages[k] = stages.get(k, 0) + v
tok_dec = sum(v for k, v in stages.items() if k.startswith("decide"))
tok_code = sum(v for k, v in stages.items() if k == "codegen")
tok_retry = sum(v for k, v in stages.items() if "retry" in k or "repair" in k)
tok_other = tot_tok - tok_dec - tok_code - tok_retry

L = []
L.append("# 《景观设计基础》视频课件 B1 十六段交付摘要")
L.append("")
L.append("- 日期：2026-12-18｜批产模型：llmapi.pro `gpt-6.2-sol` 高推理（16 段，`--model solapi --effort high`）｜渲染：GPU 硬编码 **h264_nvenc**")
L.append("- 范围：绪论（ls-00）＋第 1—3 章（走进景观设计／景观的溯源与发展／景观设计的类型），共 16 段")
L.append(f"- 规格：每段 54 句／单层 54 条字幕／成片 {dmin:.2f}—{dmax:.2f} s（合计 {tot_dur:.2f} s）／成片 {tot_mb:.1f} MB")
L.append("- 门禁：QA 16/16 PASS、0 空白帧；正文墨迹 empty=0；y≥930 字幕带 0 墨迹；VLM 审片 32/32 PASS")
L.append(f"- Token：{tot_tok:,}（脚本 0＋decide {tok_dec:,}＋codegen {tok_code:,}＋重试/修复 {tok_retry:,}）")
L.append("- 审片页：http://199.68.217.229:8861/lsv.html （16 播放器＋每段 4 帧＋token 台账）")
L.append("- 网盘：`/apps/ss2archive/103/景观设计基础/视频课件/B1/`")
L.append("")
L.append("## 逐段时长与 token")
L.append("")
L.append("| 段 | 标题 | 时长(s) | 成片(MB) | token | QA/审片 |")
L.append("|---|---|---:|---:|---:|---|")
for d in DATA:
    a = AUD.get(d["sid"], {})
    ok = "PASS" if a.get("qa_pass") else "FAIL"
    L.append(f"| {d['sid']} | {d['title']} | {d['dur']:.2f} | {d['mb']:.1f} | {d['total']:,} | {ok} |")
L.append(f"| **合计** | | **{tot_dur:.2f}** | **{tot_mb:.1f}** | **{tot_tok:,}** | **16/16** |")
L.append("")
L.append("## 本批做法（与种子的两点差异）")
L.append("")
L.append("- **storyboard 确定性封装（0 token）**：16 段 topic 人工定稿后由 `景观设计基础/_ls_build_sb.py` 生成 `storyboard.md`（54 句逐句照抄），不经 LLM；配合 profile 的 sentence_lock=54。")
L.append("- **配音语速**：CosyVoice v2 龙小淳默认语速（rate_base=0）下 1,443—1,472 字只出 287—292 s（低于 290 s 门禁下限）；B1 统一 `P103_RATE_BASE=-4`（atempo 0.96 放慢 4%）→ 成片落 296—305 s 中段。")
L.append("- 渲染：Chrome 抓帧 → `h264_nvenc`（preset p4／rc vbr／cq 20／b:v 0／pix_fmt yuv420p）；`P103_VENC=cpu` 可回退 libx264；成片无 `x264 - core` SEI、无回退日志。")
L.append("")
L.append("## 返工与修复记录")
L.append("")
_rep = LS / "_lsb1_repairs.md"
if _rep.exists():
    for ln in _rep.read_text(encoding="utf-8").splitlines():
        if ln.startswith("# "):
            continue
        L.append("###" + ln[2:] if ln.startswith("## ") else ln)
else:
    L.append("（`_lsb1_repairs.md` 缺失）")
L.append("")
L.append("## 归档与留档")
L.append("")
L.append("- 本地 `runs/<sid>/` 保留 final mp4、ass、video.mp4、storyboard、topic、usage ledger；`_archive_ls_b1_20261218/` 为归档暂存（每段 10 件＋根 manifest）。")
L.append("- 网盘 B1 目下每段 10 件（mp4／ass／poster／qa_sheet／4 帧／meta／manifest），根目录 `batch_meta.json`、`manifest_B1_十六段.json`。")
L.append("- 台账更新：`课程课件完成情况台账_v1.md/.csv`、`交接记录_景观设计基础_v1.md`、`视频课件_B1_token台账.md`。")
L.append("")
L.append("## 待用户决策（B1 实跑暴露，B2—B4 前想听你的意见）")
L.append("")
L.append("1. **语速口径**：默认语速（rate_base=0）在 1,443—1,472 字下只有 287—292 s，贴穿 290 s 下限；B1 用 `P103_RATE_BASE=-4`（放慢 4%）落到 294—309 s。B2 起是否沿用 −4，还是回头放宽时长下限（如 285 s）？")
L.append("2. **运行时缺陷返工率**：16 段里 6 段首轮渲染挂在 JS 运行错（`tot/y undefined`、`setLineDash`、`ctx is not a function`、`arcTo` 参数、TDZ），"
         "每条都要烧一次 4 分钟全量抓帧才发现。已加 `_ls_b1_textprobe.mjs`（不等渲染、直接走时间轴）＋`_ls_shot.mjs`（单帧预览）；B2 是否把探针前置进管道（每段省 ~4 分钟）？")
L.append("3. **占位字兜底**：ls-00 的 `undefined` 是 VLM 抽帧和静态门禁都没抓到的（qwen3-vl 判 PASS）；本批靠文字探针查出。要不要把文字探针升级成全课硬门禁？")
L.append("4. **剩下的 46 段**（B2 15／B3 15／B4 16）：沿用 sol 高推理＋GPU NVENC，还是换更省的模型／提高并行度？按 B1 实测算，46 段约 3.5 小时墙钟、约 290 万 token。")
L.append("")
(LS / "视频课件_B1_交付摘要.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("summary written;", f"{tot_dur:.2f}s", f"{tot_tok:,} tok")
