# -*- coding: utf-8 -*-
"""_zt_seed_ledger_update.py — 种子 zt-7-04 出片后：台账 MD/CSV 更新（2026-12-20）。"""
import csv
import io
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
MD = ROOT / "课程课件完成情况台账_v1.md"
CSV = ROOT / "课程课件完成情况台账_v1.csv"

NEW_VIDEO_CELL = (
    "◐ **一期进行中（2026-12-20）**：分段方案 v1（61 段＝zt-00 绪论＋12 章×5，D 系八型，批产 B1—B4）"
    "＋参考库 v1（96 配图＋色板组件＋103 标杆＋A 卡借法）＋`profiles/zt.profile.yaml`（A''—L'' 视觉纪律＋说话风格 v2）；"
    "**种子成片 1/61＝zt-7-04 出片**（《断面图画法：只画切到的那一片——240 断面账》，7.4＋算例一，"
    "gpt 直连 astra6.3＋NVENC 硬编码）：54 句 1,447 字／**291.71 s**／1080p24／26.68 MB／字幕 54 句／"
    "QA 全绿（ffprobe `h264_nvenc`，seed_qa 5/5）；token 54,774；记录 `视频课件_种子v1记录-zt-7-04.md`；"
    "B 期批产（B1—B4）待开 |"
)

NEW_CHANGE_ROW = (
    "| 2026-12-20 | 专业制图（14733） | **视频线种子 zt-7-04 成片：gpt 直连 astra6.3＋NVENC 硬编码** | "
    "① 全链跑通：decide 两步（8,306＋2,721 tok）→ codegen 79,871 chars／32,695 tok（字幕带静态门禁 PASS）"
    "→ render 7,001 帧（NVENC，4 片并行）→ QA PASS → mux 烧字幕 54 句（NVENC）→ **成片 291.71 s／26,675,078 B**；"
    "② `_zt_seed_qa.py` 一键 QA 5/5 PASS：时长窗（291.71＝timing 291.70）／ffprobe `encoder: Lavc63.20.100 h264_nvenc`／"
    "`final_zt-7-04.ass` 54 句逐句一致（max_start_diff 0.005 s）／字幕带 46＋54≤150（y≥930 清场）／禁语 0；"
    "冻结读法 6/6；对证位 fig-07-05（79.96—89.96 s）＋fig-07-04（149.61—159.61 s）各抽 3 帧目检 PASS（完整原图＋×1.8 局部对证窗）；"
    "③ 语音 key 换新并实测 200（落 `DASHSCOPE_TTS_API_KEY`，语音统一用它）；视频口＝codex 代理 8080 gpt-6.3-astra（「gptw」系打错字，pro365 线作废）；"
    "④ token 台账 54,774（prompt 20,351／completion 34,423）；⑤ 记录 `视频课件_种子v1记录-zt-7-04.md` 终稿 | 待 push（hash 回填） |"
)


def main() -> None:
    # --- MD ---
    lines = io.open(MD, encoding="utf-8").read().splitlines()
    hit_cell = hit_row = -1
    for i, ln in enumerate(lines):
        if ln.startswith("| **专业制图**"):
            hit_row = i
            cells = ln.split("|")
            if len(cells) > 6:
                cells[5] = " " + NEW_VIDEO_CELL + " "
                lines[i] = "|".join(cells)
                hit_cell = i
        if ln.startswith("| 2026-12-20 | 专业制图（14733） | **视频课件线一期立项"):
            if hit_row >= 0 and "种子成片" not in ln:
                lines.insert(i, NEW_CHANGE_ROW)
                break
    io.open(MD, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(f"MD: 视频行 L{hit_row + 1} 已更新 {hit_cell == hit_row}；变更行已插入")

    # --- CSV ---
    rows = list(csv.reader(io.open(CSV, encoding="utf-8")))
    for r in rows:
        if r and r[0] == "专业制图":
            r[4] = ("1/61（2026-12-20 种子 zt-7-04 成片 291.71 s：gpt 直连 astra6.3＋NVENC 硬编码；"
                    "QA 5/5 全绿；token 54,774）")
            r[8] = ("教材工程修订完成（2026-12-19）＋视频线一期进行中（2026-12-20：分段方案 v1＋参考库 v1＋"
                    "zt.profile＋种子成片 zt-7-04 出片（291.71 s，gpt直连 astra6.3＋NVENC，QA 全绿））")
            r[11] = r[11] + "；2026-12-20 视频种子 zt-7-04 出片"
            print("CSV: 已更新 专业制图 行")
    with io.open(CSV, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(rows)


if __name__ == "__main__":
    main()
