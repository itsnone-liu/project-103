# -*- coding: utf-8 -*-
"""_ine_summary_b3.py — 生成 B3 十五段交付摘要。"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
INE = ROOT / "室内环境设计初步"
cards = json.loads((INE / "_ine_b3_cards.json").read_text(encoding="utf-8"))
ver = json.loads((ROOT / "_ine_b3_archive_verify.json").read_text(encoding="utf-8"))
stage = ROOT / "_archive_ine_b3_20261217"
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
lines.append("# 《室内环境设计初步》视频课件 B3 十五段交付摘要")
lines.append("")
lines.append("- 日期：2026-12-17｜批产模型：llmapi.pro `gpt-6.2-sol` 高推理（15 段）")
lines.append("- 范围：第 7—9 章（色彩：先排主次／家具与设备：先坐再摆／材料与构造：先分族再问基层），共 15 段（B1+B2+B3 46/62；B4 ch10—12 16 段另批，全课 62/62 收官）")
lines.append(f"- 规格：每段 54 句／单层 54 条字幕／成片 {min_dur:.2f}—{max_dur:.2f} s（合计 {tot_dur:.2f} s）／成片 {tot_bytes/1e6:.1f} MB（{tot_bytes:,} B）")
lines.append("- 门禁：QA 15/15 PASS、0 空白帧；正文墨迹 empty=0；y≥930 字幕带 0 墨迹；VLM 审片 30/30 PASS")
lines.append(f"- Token：{tot_tok:,}（storyboard 0＋decide {dec:,}＋codegen {cod:,}＋重试/修复 {ret:,}；B1+B2+B3 合计 {2124608+tot_tok:,}）")
lines.append("- 审片页：http://199.68.217.229:8861/inev3.html （15 播放器＋每段 4 帧＋token 台账）")
lines.append(f"- 网盘：`/apps/ss2archive/103/室内环境设计初步/视频课件/B3/` {nfiles} 件／{nbytes:,} B；远端逐件字节核对 {ver['verified']}/{ver['count']} 一致（另根 manifest.json）")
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
lines.append("- ine-7-01：首屏转场遮罩误盖全画面致 QA 空帧 10 个，改为无遮罩后过检；“三把尺子”图示原仅 12 s，补延至 22.9 s，消除第 23—24 句正文空帧。")
lines.append("- ine-7-05：`equal is not defined`（渲染帧 4933 起 97 个错误），本机 repair 修正后重渲。")
lines.append("- ine-8-01：首次 render 的 `renderFrame/init` 契约未就绪，repair 后成功；底部 y=1015 的装饰色带与左侧竖条退出字幕带。")
lines.append("- ine-8-02：`arcTo` 半径 -7.35 负值致 131 帧报错，repair 后成功。")
lines.append("- ine-9-01：第 10 句五族行出现偏晚（正文墨迹 1.09%），改为自第 10 句起显示后重渲。")
lines.append("- ine-9-03：底部装饰线（y=1035—1070）与左下圆退出字幕带，重渲后 bottom-ink max=0.00%。")
lines.append("- ine-9-04：`EMBEDDED_ASSETS` 未定义致 1270 帧报错，repair 后成功。")
lines.append("- token 已含 7 次重试/修复调用；上述重渲均未新增 LLM 调用。")
lines.append("")
lines.append("## 归档与留档")
lines.append("")
lines.append("- 本地 `runs/<sid>/` 保留成片、ass、storyboard、topic、usage ledger，供审片页与复现；`_archive_ine_b3_20261217/` 为归档暂存（152 件＋根 manifest）。")
lines.append("- 网盘 B3 目下每段 10 件（mp4／ass／poster／qa_sheet／4 帧／meta／manifest），根目录 `batch_meta.json`、`manifest_B3_十五段.json`、`manifest.json`。")
lines.append("- 台账已更新：`课程课件完成情况台账_v1.md/.csv`、`文件存储与网盘归档台账_v1.md`、`_labs/status_events.json`、`视频课件_B3_token台账.md`。")
lines.append("")
(INE / "视频课件_B3_交付摘要.md").write_text("\n".join(lines), encoding="utf-8")
print("summary written", nfiles, nbytes, tot_dur, tot_bytes, tot_tok, dec, cod, ret)
