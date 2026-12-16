# -*- coding: utf-8 -*-
"""_ine_summary_b4.py — 生成 B4 十六段交付摘要。"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
INE = ROOT / "室内环境设计初步"
cards = json.loads((INE / "_ine_b4_cards.json").read_text(encoding="utf-8"))
ver = json.loads((ROOT / "_ine_b4_archive_verify.json").read_text(encoding="utf-8"))
stage = ROOT / "_archive_ine_b4_20261217"
nfiles = ver["count"] + 1
nbytes = sum(p.stat().st_size for p in stage.rglob("*") if p.is_file())
tot_dur = sum(c["dur"] for c in cards)
tot_bytes = sum(c["bytes"] for c in cards)
tot_tok = sum(c["total"] for c in cards)
min_dur = min(c["dur"] for c in cards)
max_dur = max(c["dur"] for c in cards)
dec = cod = ret = 0
for c in cards:
    p = ROOT / "runs" / c["sid"] / "usage_ledger.jsonl"
    if not p.exists():
        continue
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        t = int((r.get("usage") or {}).get("total_tokens") or 0)
        st = r.get("stage", "")
        if st == "storyboard":
            continue
        if st.startswith("decide"):
            dec += t
        elif st == "codegen":
            cod += t
        else:
            ret += t

lines = []
lines.append("# 《室内环境设计初步》视频课件 B4 十六段交付摘要")
lines.append("")
lines.append("- 日期：2026-12-17｜批产模型：llmapi.pro `gpt-6.2-sol` 高推理（16 段）")
lines.append("- 范围：第 10—12 章（陈设、绿化与软装／图纸与表达／综合实践：青禾巷方案册），共 16 段（全课 62/62 收官）")
lines.append(f"- 规格：每段 54 句／单层 54 条字幕／成片 {min_dur:.2f}—{max_dur:.2f} s（合计 {tot_dur:.2f} s）／成片 {tot_bytes/1e6:.1f} MB（{tot_bytes:,} B）")
lines.append("- 门禁：QA 16/16 PASS、0 空白帧；正文墨迹 empty=0；y≥930 字幕带 0 墨迹；VLM 审片 32/32 PASS")
lines.append(f"- Token：{tot_tok:,}（storyboard 0＋decide {dec:,}＋codegen {cod:,}＋重试/修复 {ret:,}；全课四批合计 {2124608+883928+tot_tok:,}）")
lines.append("- 审片页：http://199.68.217.229:8861/inev4.html （16 播放器＋每段 4 帧＋token 台账）")
lines.append(f"- 网盘：`/apps/ss2archive/103/室内环境设计初步/视频课件/B4/` {nfiles} 件／{nbytes:,} B；远端逐件字节核对 {ver['verified']}/{ver['count']} 一致（另根 manifest.json）")
lines.append("- 提交：见本批提交")
lines.append("")
lines.append("## 逐段时长与 token")
lines.append("")
lines.append("| 段 | 标题 | 时长(s) | 成片(MB) | token | QA/审片 |")
lines.append("|---|---|---:|---:|---:|---|")
for c in cards:
    lines.append(f"| {c['sid']} | {c['title']} | {c['dur']:.2f} | {c['mb']:.1f} | {c['total']:,} | PASS |")
lines.append(f"| **合计** | | **{tot_dur:.2f}** | **{tot_bytes/1e6:.1f}** | **{tot_tok:,}** | **16/16** |")
lines.append("")
lines.append("## 返工与修复记录")
lines.append("")
lines.append("- ine-12-03：`y1 is not defined`（帧 1165 起 243 个错误），repair round 1 后重渲；底部装饰波浪线、左侧竖条与右侧斜线退出字幕带。")
lines.append("- ine-12-05：`t is not defined`（帧 2442 起 1151 个错误），repair round 1 后重渲。")
lines.append("- ine-10-03：样布面板原在 y=635—995，侵入字幕带（第 10 句 bottom-ink 2.97%），上移到 y=560 后重渲。")
lines.append("- ine-11-01：图板旋转位移误用 `translate(-sw/2,-sy)`，整张图板下移 310 px，底边落在 y≈990（bottom-ink max 4.50%）；改为 `-sh/2` 后仍见图 11-1 区底边 y=982 压字幕带，再把图区从 y154—982 收到 y124—916，两次重渲。")
lines.append("- ine-12-04：第 28 句（首句）正文墨迹 1.17%，补“初估不是承诺，合同为准”；第 37 句原完全空白（0.00%），补“只会说‘很重要’／评图的人追问一句，就没了”卡片后重渲。")
lines.append("- token 已含 6 次重试/修复调用（含 12-03、12-05 两次 render repair）；上述重渲均未新增 LLM 调用。")
lines.append("")
lines.append("## 归档与留档")
lines.append("")
lines.append("- 本地 `runs/<sid>/` 保留成片、ass、storyboard、topic、usage ledger，供审片页与复现；`_archive_ine_b4_20261217/` 为归档暂存（162 件＋根 manifest）。")
lines.append("- 网盘 B4 目下每段 10 件（mp4／ass／poster／qa_sheet／4 帧／meta／manifest），根目录 `batch_meta.json`、`manifest_B4_十六段.json`、`manifest.json`。")
lines.append("- 台账已更新：`课程课件完成情况台账_v1.md/.csv`、`文件存储与网盘归档台账_v1.md`、`_labs/status_events.json`、`视频课件_B4_token台账.md`。")
lines.append("")
(INE / "视频课件_B4_交付摘要.md").write_text("\n".join(lines), encoding="utf-8")
print("summary written", nfiles, nbytes, tot_dur, tot_bytes, tot_tok, dec, cod, ret)
