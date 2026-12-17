# -*- coding: utf-8 -*-
"""_ls_b1_csvpatch.py — 把 B1 十六段结果写进 课程课件完成情况台账_v1.csv 的「景观设计基础」行。

只重写那一行（其余行字节不动）：字段用 csv 语义解析，写回时按需加引号（千分位逗号会触发加引号）。
网盘件数与字节由 _lsb1_upload_stats.json 提供（缺省 162 件 / 331,029,168 B）。
"""
import csv
import io
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
CSV_P = ROOT / "课程课件完成情况台账_v1.csv"
STATS = ROOT / "景观设计基础" / "_lsb1_upload_stats.json"
st = json.loads(STATS.read_text(encoding="utf-8")) if STATS.exists() else {}
n_files = st.get("files", 162)
n_bytes = st.get("bytes", 331029168)
mb = n_bytes / 1e6  # 与全库口径一致：MB 用十进制（成片 316.8 MB ＝ 316,814,782 B）

VIDEO_DONE = (
    "视频 17（种子 1 ls-7-03：290.50 s／25,413,757 B，2026-12-17；"
    "＋B1 十六段 2026-12-18：ls-00＋ls-1-01—1-05＋ls-2-01—2-05＋ls-3-01—3-05，"
    "llmapi.pro gpt-6.2-sol 高推理＋GPU h264_nvenc 无回退，成片 293.96—309.21 s／合计 4,803.00 s／316.8 MB，"
    "每段 54 句＋单层字幕，QA 16/16 PASS／空白帧 0／y≥930 字幕带 0 墨迹／正文墨迹 empty=0／VLM 32/32 PASS，"
    "token 1,004,335（脚本 0／decide 174,351／codegen 488,078／重试修复 341,906／配音剪辑 0））"
)
TARGET = "62 段（分段方案 v1·2026-12-17 立项：绪论 1＋ch1—11 各 5＋ch12 6；种子 ls-7-03＋B1 十六段已出＝17/62，剩 B2—B4 46 段待排产）"
STATUS_ADD = "；视频线：种子 1＋B1 十六段已出并归档（2026-12-18，GPU NVENC 硬编码，token 1,004,335），剩 46 段"
ARCHIVE = f"已归档 {22 + n_files} 件（2026-12-18：教材 5＋考务 10＋视频种子 6＋交接记录 1＋B1 十六段 {n_files} 件 {mb:.1f} MB）"
PATH_ADD = "；视频课件/B1/（16 段目录×10 件＋batch_meta.json＋manifest_B1_十六段.json）"
UPDATED = "2026-12-18（B1 十六段批产出片＋归档＋审片页 /lsv.html）"

raw = CSV_P.read_text(encoding="utf-8-sig")
lines = raw.split("\n")
hdr = next(csv.reader([lines[0]]))
idx = {h: i for i, h in enumerate(hdr)}
hit = 0
for li, ln in enumerate(lines):
    if not ln.startswith("景观设计基础,"):
        continue
    r = next(csv.reader([ln]))
    r[idx["视频已出片"]] = VIDEO_DONE
    r[idx["视频目标"]] = TARGET
    if "视频线：" not in r[idx["综合状态"]]:
        r[idx["综合状态"]] = r[idx["综合状态"]].rstrip("；。 ") + STATUS_ADD
    r[idx["网盘归档"]] = ARCHIVE
    if "视频课件/B1/" not in r[idx["网盘路径"]]:
        r[idx["网盘路径"]] = r[idx["网盘路径"]].rstrip("；。 ") + PATH_ADD
    r[idx["最近更新"]] = UPDATED
    buf = io.StringIO()
    csv.writer(buf, quoting=csv.QUOTE_MINIMAL, lineterminator="").writerow(r)
    lines[li] = buf.getvalue()
    hit += 1
CSV_P.write_text("\n".join(lines), encoding="utf-8")   # 原文件无 BOM，保持一致
print("csv patched rows:", hit, "files:", n_files, f"mb: {mb:.1f}")
