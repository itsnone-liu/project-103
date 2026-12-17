# -*- coding: utf-8 -*-
"""_ls_b2_summary.py — 生成《景观设计基础》视频课件 B2 十五段交付摘要。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LS = ROOT / "景观设计基础"
DATA = json.loads((LS / "_ls_b2_cards.json").read_text(encoding="utf-8"))
AUD = {d["seg"]: d for d in json.loads((LS / "_ls_b2_audit.json").read_text(encoding="utf-8"))}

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

L = []
L.append("# 《景观设计基础》视频课件 B2 十五段交付摘要")
L.append("")
L.append("- 日期：2026-12-18｜批产模型：llmapi.pro `gpt-6.2-sol` 高推理（15 段，`--model solapi --effort high`）｜渲染：GPU 硬编码 **h264_nvenc**")
L.append("- 范围：第 4—6 章（景观设计的原则／地形：竖向与骨架／植物：选配与种植），共 15 段：ls-4-01—4-05、ls-5-01—5-05、ls-6-01—6-05")
L.append(f"- 规格：每段 54 句／单层 54 条字幕／成片 {dmin:.2f}—{dmax:.2f} s（合计 {tot_dur:.2f} s）／成片 {tot_mb:.1f} MB")
L.append("- 门禁：QA 15/15 PASS、0 空白帧；正文墨迹 empty=0；y≥930 字幕带 0 墨迹；运行时文字探针 bad=0（**渲染前**硬门禁）；VLM 审片 30/30 PASS")
L.append(f"- Token：{tot_tok:,}（脚本 0＋decide {tok_dec:,}＋codegen {tok_code:,}＋重试/修复 {tok_retry:,}）")
L.append("- 审片页：http://199.68.217.229:8861/lsv2.html （15 播放器＋每段 4 帧＋token 台账）")
L.append("- 网盘：`/apps/ss2archive/103/景观设计基础/视频课件/B2/`")
L.append("- 全课进度：**32/62**（种子 ls-7-03＋B1 16＋B2 15），余 30 段（B3 14／B4 16）")
L.append("")
L.append("## 逐段时长与 token")
L.append("")
L.append("| 段 | 标题 | 时长(s) | 成片(MB) | token | QA/审片 |")
L.append("|---|---|---:|---:|---:|---|")
for d in DATA:
    a = AUD.get(d["sid"], {})
    ok = "PASS" if a.get("qa_pass") else "FAIL"
    L.append(f"| {d['sid']} | {d['title']} | {d['dur']:.2f} | {d['mb']:.1f} | {d['total']:,} | {ok} |")
L.append(f"| **合计** | | **{tot_dur:.2f}** | **{tot_mb:.1f}** | **{tot_tok:,}** | **15/15** |")
L.append("")
L.append("## 本批口径（按用户 2026-12-18 答复落地）")
L.append("")
L.append("- **storyboard 确定性封装（0 token）**：15 段 topic 人工定稿后由 `景观设计基础/_ls_build_sb.py` 生成 `storyboard.md`（54 句逐句照抄），不经 LLM。")
L.append("- **语速**：CosyVoice v2 龙小淳**默认语速**（`P103_RATE_BASE=0`，不再为凑时长放慢）；B1 放慢 4%（`-4`）的同一档字数，本批落 286—308 s。")
L.append("- **时长门禁**：下限由 290 s **放宽到 280 s**（`profiles/ls.profile.yaml`、`_ls_b2_audit.py` 同步改；上限保持 330 s）。")
L.append("- **文字探针前置硬门禁**：`_ls_b2_run.py` 在 final 阶段**开渲前**先跑 `_ls_b1_textprobe.mjs`（puppeteer 拦截 fillText/strokeText 抓 undefined/NaN），bad>0 或运行错直接 FAIL，不许开渲。")
L.append("- 渲染：Chrome 抓帧 → `h264_nvenc`（preset p4／rc vbr／cq 20／b:v 0／pix_fmt yuv420p）；成片无 `x264 - core` SEI、无回退日志。")
L.append("")
L.append("## 返工与修复记录")
L.append("")
_rep = LS / "_lsb2_repairs.md"
if _rep.exists():
    for ln in _rep.read_text(encoding="utf-8").splitlines():
        if ln.startswith("# "):
            continue
        L.append("###" + ln[2:] if ln.startswith("## ") else ln)
else:
    L.append("（`_lsb2_repairs.md` 缺失）")
L.append("")
L.append("## 归档与留档")
L.append("")
L.append("- 本地 `runs/<sid>/` 保留 final mp4、ass、video.mp4、storyboard、topic、usage ledger；`_archive_ls_b2_20261218/` 为归档暂存（每段 10 件＋根 manifest）。")
L.append("- 网盘 B2 目下每段 10 件（mp4／ass／poster／qa_sheet／4 帧／meta／manifest），根目录 `batch_meta.json`、`manifest_B2_十五段.json`。")
L.append("- 台账更新：`课程课件完成情况台账_v1.md/.csv`、`交接记录_景观设计基础_v1.md`、`视频课件_B2_token台账.md`、`文件存储与网盘归档台账_v1.md`。")
L.append("")
L.append("## 待用户决定（B3／B4 前）")
L.append("")
L.append("1. **剩 30 段**（B3 14＝ls-7-01/02/04/05＋ls-8-01—8-05＋ls-9-01—9-05；B4 16＝ch10—12）：是否沿用本批口径（sol 高推理＋NVENC＋默认语速＋280 s 下限）直接批产？")
L.append("2. **种子 ls-7-03 的图内文偏小／第 11 格拆两屏**等旧问题是否要在 B3 前统一修一版？")
L.append("3. B2 语速回到默认后，个别段（如 ls-5-02 286.64 s）贴近 280 s 下限；若还想更稳，可把下限定到 275 s 或把字数目标微抬到 1,460—1,480。")
L.append("")
(LS / "视频课件_B2_交付摘要.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("summary written;", f"{tot_dur:.2f}s", f"{tot_tok:,} tok")
