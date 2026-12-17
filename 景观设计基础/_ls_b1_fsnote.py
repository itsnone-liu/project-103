# -*- coding: utf-8 -*-
"""_ls_b1_fsnote.py — 给 文件存储与网盘归档台账_v1.md 追加 B1 十六段归档增量（幂等）。"""
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
P = ROOT / "文件存储与网盘归档台账_v1.md"
MARK = "2026-12-18 增量（景观设计基础视频 B1 十六段出片归档）"
STATS = ROOT / "景观设计基础" / "_lsb1_upload_stats.json"
st = json.loads(STATS.read_text(encoding="utf-8")) if STATS.exists() else {}
files = st.get("files", 162)
nbytes = st.get("bytes", 331102956)
mb = nbytes / 1024 / 1024

note = (
    f"> **{MARK}**：用户指令「B1 批量，用 llmapi 的 sol 高推理，gpu 硬编码渲染」→ 景观设计基础 B1 十六段"
    "（`ls-00` 绪论＋`ls-1-01`—`ls-1-05`＋`ls-2-01`—`ls-2-05`＋`ls-3-01`—`ls-3-05`）全部出片并归档到 "
    "`/apps/ss2archive/103/景观设计基础/视频课件/B1/`。\n"
    f"> - 归档件数：**{files} 件／{nbytes:,} B（{mb:.1f} MB）** —— 16 段目录各 10 件"
    "（`final_<seg>.mp4`／`final_<seg>.ass`／`poster.jpg`／`qa_sheet.jpg`／4 帧 `frame-01..04`／`meta.json`／`manifest.json`）"
    "＋根 `batch_meta.json`、`manifest_B1_十六段.json`。mp4 计 16 件 316,814,782 B（316.8 MB）。\n"
    "> - 规格与门禁：每段 54 句／单层 54 条字幕；成片 293.96—309.21 s（合计 4,803.00 s）；QA 16/16 PASS；空白帧 0；"
    "y≥930 字幕带墨迹 0.00%；正文墨迹 empty=0；VLM 审片 32/32 PASS；编码 `h264_nvenc` 无回退（成片内嵌编码器标识，无 `x264 - core` SEI）。\n"
    "> - token：**1,004,335**（脚本 0／decide 174,351／codegen 488,078／重试修复 341,906／配音剪辑 0），"
    "逐段台账 `景观设计基础/视频课件_B1_token台账.md`。\n"
    "> - 返工：6 段 render 期 JS 运行错各走 repair round 1；4 段字幕带静态门禁就地重生成 codegen；"
    "3 段人工定点改码重渲（ls-00 两处 `undefined` 占位字／ls-2-03 左脊＋页脚落进字幕带／ls-1-05 第 24 句画面过空）。"
    "新增运行时文字探针 `_ls_b1_textprobe.mjs`＋单帧预览 `_ls_shot.mjs`。\n"
    "> - 审片页：`http://199.68.217.229:8861/lsv.html`（16 播放器＋每段 4 帧＋台账入口）；"
    "交付摘要 `景观设计基础/视频课件_B1_交付摘要.md`、返工记录 `_lsb1_repairs.md`、交接记录 §8。\n"
    "> - 本地留档：`runs/<seg>/`（final mp4／ass／video.mp4／storyboard／topic／usage_ledger）＋ `_archive_ls_b1_20261218/`（归档暂存，不入 Git）。\n"
)

t = P.read_text(encoding="utf-8")
if MARK in t:
    print("already present")
else:
    P.write_text(t.rstrip("\n") + "\n\n" + note, encoding="utf-8")
    print("appended", len(note), "chars")
