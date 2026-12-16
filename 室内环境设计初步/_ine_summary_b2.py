# -*- coding: utf-8 -*-
"""_ine_summary_b2.py — 生成 B2 十五段交付摘要。"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
INE = ROOT / "室内环境设计初步"
cards = json.loads((INE / "_ine_b2_cards.json").read_text(encoding="utf-8"))
ver = json.loads((ROOT / "_ine_b2_archive_verify.json").read_text(encoding="utf-8"))
stage = ROOT / "_archive_ine_b2_20261216"
nfiles = ver["count"] + 1
nbytes = sum(p.stat().st_size for p in stage.rglob("*") if p.is_file())
tot_dur = sum(c["dur"] for c in cards)
tot_bytes = sum(c["bytes"] for c in cards)
tot_tok = sum(c["total"] for c in cards)

lines = []
lines.append("# 《室内环境设计初步》视频课件 B2 十五段交付摘要")
lines.append("")
lines.append("- 日期：2026-12-16｜批产模型：llmapi.pro `gpt-6.2-sol` 高推理（15 段）")
lines.append("- 范围：第 4—6 章（尺度：人体与家具／界面：地面、墙面与顶棚／光环境设计初步），共 15 段（B1+B2 31/62；B3 ch7—9 15／B4 ch10—12 16 待批产）")
lines.append("- 规格：每段 54 句／单层 54 条字幕／成片 303.71—327.17 s（合计 4,691.41 s）／成片 242.9 MB（242,914,888 B）")
lines.append("- 门禁：QA 15/15 PASS、0 空白帧；正文墨迹 empty=0；y≥930 字幕带 0 墨迹；VLM 审片 30/30 PASS")
lines.append("- Token：979,965（storyboard 0＋decide 186,159＋codegen 483,876＋重试/修复 309,930；B1+B2 合计 2,124,608）")
lines.append("- 审片页：http://199.68.217.229:8861/inev2.html （15 播放器＋每段 4 帧＋token 台账）")
lines.append(f"- 网盘：`/apps/ss2archive/103/室内环境设计初步/视频课件/B2/` {nfiles} 件／{nbytes:,} B；远端逐件字节核对 {ver['verified']}/{ver['count']} 一致（另根 manifest.json）")
lines.append("- 提交：见本批提交")
lines.append("")
lines.append("## 逐段时长与 token")
lines.append("")
lines.append("| 段 | 标题 | 时长(s) | 成片(MB) | token | QA/审片 |")
lines.append("|---|---|---:|---:|---:|---|")
for c in cards:
    lines.append(f"| {c['sid']} | {c['title']} | {c['dur']:.2f} | {c['mb']:.1f} | {c['total']:,} | PASS |")
lines.append(f"| **合计** | | **{tot_dur:.2f}** | **{tot_bytes/1e6:.1f}** | **{tot_tok:,}** | **15/15** |")
lines.append("")
lines.append("## 返工与修复记录")
lines.append("")
lines.append("- ine-4-02：codegen 传输读超时后自动重试成功（41,576 字／40,141 completion；总耗时约 53 分钟），成片 20.0 MB。")
lines.append("- ine-4-03：左侧 15px 青色色带与底部装饰波线退出 y≥930 字幕带，重渲后 bottom-ink max=0.00%，body-ink empty=0。")
lines.append("- ine-4-04：`drawWrongPlan` 卡片堆叠下缘压入字幕带（句 34 t=187.4 底带 5.32%），重排后重渲，bottom-ink max=0.00%。")
lines.append("- ine-5-03：底部页脚条（y=976—1080）退出画面，重渲后 bottom-ink max=0.00%。")
lines.append("- token 已含 3 次 `codegen_retry_subtitle_gate` 重试＋6 次 `repair`（共 9 次、309,930 tok）；上述四次重渲均未新增 LLM 调用。")
lines.append("")
lines.append("## 归档与留档")
lines.append("")
lines.append("- 本地 `runs/<sid>/` 保留成片、ass、storyboard、topic、usage ledger，供审片页与复现；`_archive_ine_b2_20261216/` 为归档暂存（152 件＋根 manifest）。")
lines.append("- 网盘 B2 目下每段 10 件（mp4／ass／poster／qa_sheet／4 帧／meta／manifest），根目录 `batch_meta.json`、`manifest_B2_十五段.json`、`manifest.json`。")
lines.append("- 台账已更新：`课程课件完成情况台账_v1.md/.csv`、`文件存储与网盘归档台账_v1.md`、`_labs/status_events.json`、`视频课件_B2_token台账.md`。")
lines.append("")
(INE / "视频课件_B2_交付摘要.md").write_text("\n".join(lines), encoding="utf-8")
print("summary written", nfiles, nbytes, tot_dur, tot_bytes, tot_tok)
