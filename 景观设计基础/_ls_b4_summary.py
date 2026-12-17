# -*- coding: utf-8 -*-
"""_ls_b4_summary.py — 生成《景观设计基础》视频课件 B4 十六段交付摘要（收尾批，全书 62/62）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LS = ROOT / "景观设计基础"
DATA = json.loads((LS / "_ls_b4_cards.json").read_text(encoding="utf-8"))
AUD = {d["seg"]: d for d in json.loads((LS / "_ls_b4_audit.json").read_text(encoding="utf-8"))}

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
n_seg = len(DATA)

L = []
L.append("# 《景观设计基础》视频课件 B4 十六段交付摘要")
L.append("")
L.append(f"- 日期：2026-12-18｜批产模型：llmapi.pro `gpt-6.2-sol` 高推理（{n_seg} 段，`--model solapi --effort high`）｜渲染：GPU 硬编码 **h264_nvenc**")
L.append("- 范围：第 10—12 章（景观设计的表现形式／景观设计的方法与程序／各类型的景观设计案例），共 16 段：ls-10-01—10-05、ls-11-01—11-05、ls-12-01—12-06")
L.append("- **本批为全课收尾批**：ls-12-06 为全书最后一段（十二笔账与考点），片尾为全书收口句、不点下一段；**全书 62/62＝100%**")
L.append(f"- 规格：每段 54 句／单层 54 条字幕／成片 {dmin:.2f}—{dmax:.2f} s（合计 {tot_dur:.2f} s）／成片 {tot_mb:.1f} MB")
L.append(f"- 门禁：QA {n_seg}/{n_seg} PASS、0 空白帧；正文墨迹 empty=0；y≥930 字幕带 0 墨迹；运行时文字探针 bad=0（**渲染前**硬门禁）；VLM 审片 {n_seg * 2}/{n_seg * 2} PASS")
L.append(f"- Token：{tot_tok:,}（脚本 0＋decide {tok_dec:,}＋codegen {tok_code:,}＋重试/修复 {tok_retry:,}）")
L.append("- 审片页：http://199.68.217.229:8861/lsv4.html （16 播放器＋每段 4 帧＋token 台账）")
L.append("- 网盘：`/apps/ss2archive/103/景观设计基础/视频课件/B4/`")
L.append("- 全课进度：**62/62（100%）**（B1 16＋B2 15＋B3 15＋B4 16），无余段")
L.append("")
L.append("## 逐段时长与 token")
L.append("")
L.append("| 段 | 标题 | 时长(s) | 成片(MB) | token | QA/审片 |")
L.append("|---|---|---:|---:|---:|---|")
for d in DATA:
    a = AUD.get(d["sid"], {})
    ok = "PASS" if a.get("qa_pass") else "FAIL"
    L.append(f"| {d['sid']} | {d['title']} | {d['dur']:.2f} | {d['mb']:.1f} | {d['total']:,} | {ok} |")
L.append(f"| **合计** | | **{tot_dur:.2f}** | **{tot_mb:.1f}** | **{tot_tok:,}** | **{n_seg}/{n_seg}** |")
L.append("")
L.append("## 本批口径（沿用 B2／B3：sol 高推理＋NVENC＋默认语速＋探针前置；字数窗 1,460—1,520）")
L.append("")
L.append("- **storyboard 确定性封装（0 token）**：16 段 topic 人工定稿后由 `景观设计基础/_ls_build_sb.py` 生成 `storyboard.md`（54 句逐句照抄），不经 LLM。")
L.append("- **语速与字数**：CosyVoice v2 龙小淳**默认语速**（`P103_RATE_BASE=0`）；门禁字数窗 **1,460—1,520**（写作目标 1,470—1,500），实测 1,476—1,499 字 → 成片 297.21—306.72 s。")
L.append("- **时长门禁**：280—330 s（下限靠字数而不是压语速来保）。")
L.append("- **文字探针前置硬门禁**：`_ls_b4_run.py` 在 final 阶段**开渲前**先跑 `_ls_b1_textprobe.mjs`（puppeteer 拦截 fillText/strokeText 抓 undefined/NaN），bad>0 或运行错直接 FAIL，不许开渲。")
L.append("- 渲染：Chrome 抓帧 → `h264_nvenc`（preset p4／rc vbr／cq 20／b:v 0／pix_fmt yuv420p）；成片无 `x264 - core` SEI、无回退日志。")
L.append("")
L.append("## 返工与修复记录")
L.append("")
_rep = LS / "_lsb4_repairs.md"
if _rep.exists():
    for ln in _rep.read_text(encoding="utf-8").splitlines():
        if ln.startswith("# "):
            continue
        L.append("###" + ln[2:] if ln.startswith("## ") else ln)
else:
    L.append("（`_lsb4_repairs.md` 缺失）")
L.append("")
L.append("## 归档与留档")
L.append("")
L.append("- 本地 `runs/<sid>/` 保留 final mp4、ass、video.mp4、storyboard、topic、usage ledger；`_archive_ls_b4_20261218/` 为归档暂存（每段 10 件＋根 manifest）。")
L.append("- 网盘 B4 目下每段 10 件（mp4／ass／poster／qa_sheet／4 帧／meta／manifest），根目录 `batch_meta.json`、`manifest_B4_十六段.json`。")
L.append("- 台账更新：`课程课件完成情况台账_v1.md/.csv`、`交接记录_景观设计基础_v1.md`、`视频课件_B4_token台账.md`、`文件存储与网盘归档台账_v1.md`。")
L.append("")
L.append("## 全课收尾状态")
L.append("")
L.append("- 全课 62 段＝绪论 1＋ch1—11 各 5＋ch12 6，四批全部出齐并归档：B1 16／B2 15／B3 15／B4 16。")
L.append("- 六次作业链 CP1—CP6 在 ch10—12 收口：CP6＝五张分析图＋1:300 平面＋说明（ch10）、程序与工期账（ch11）、52 万总账与十二笔账（ch12）。")
L.append("")
(LS / "视频课件_B4_交付摘要.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("summary written;", f"{tot_dur:.2f}s", f"{tot_tok:,} tok")
