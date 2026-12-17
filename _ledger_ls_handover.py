# -*- coding: utf-8 -*-
"""_ledger_ls_handover.py — 台账回填：景观设计基础 交接记录 v1"""
import csv
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
MD = ROOT / "课程课件完成情况台账_v1.md"
CSV = ROOT / "课程课件完成情况台账_v1.csv"

t = MD.read_text(encoding="utf-8")

sep = "\n> 后续每次更新必须在此表追加一行，并填写对应 commit hash 或“已 push / 阻塞原因”。"
k = t.index(sep)
row = (
    "| 2026-12-17 | 景观设计基础（13898） | 交接记录 v1（教材线＋考务件＋视频种子一页交接） | "
    "`交接记录_景观设计基础_v1.md`（18,192 B，7 节）：工程身份与冻结包／三线交付物清单（含 166,780 字读本、96 图、2 份 DOCX、考务件 360 题、视频种子 ls-7-03）／"
    "产线可复跑命令（produce.py ＋ GPU nvenc ＋ 门禁口径）／视频课件专章（62 段结构、种子数字真源、token 56,315、GPU 基准）／"
    "坑与纪律 14 条（NVENC 禁 `-tune hq`、mux 绝对路径、读法字数校准、codegen 截断、资产别名、`--stage` 语义、音画错位、inspect_image、禁语、字幕带、落盘脚本、台账两连提交、memory_search 不可用、读本校订）／"
    "遗留 6 项（批产 62 段待审片、教师手册未立项、线上实验未立项（笔试课）、须核验项、读本校订 v1.1、种子残余 4 小问题）；"
    "网盘 `/apps/ss2archive/103/景观设计基础/交接记录/` 1 件（本课网盘 21→22 件） | 见本次 commit（已 push `origin/main`） |"
)
t = t[:k] + row + t[k:]
MD.write_text(t, encoding="utf-8")
print("MD updated")

rows = list(csv.DictReader(CSV.open(encoding="utf-8-sig", newline="")))
fields = list(rows[0].keys())
for r in rows:
    if r["课程"] == "景观设计基础":
        r["网盘归档"] = r["网盘归档"].replace(
            "已归档 21 件（2026-12-17：教材 5＋考务 10＋视频种子 6＝mp4 25,413,757 B＋qa_sheet＋ass＋topic＋种子记录＋manifest_种子_ls-7-03.json）",
            "已归档 22 件（2026-12-17：教材 5＋考务 10＋视频种子 6＋交接记录 1）",
        )
        r["网盘路径"] = r["网盘路径"].replace(
            "视频课件/种子/＋manifest_种子_ls-7-03.json）",
            "视频课件/种子/＋manifest_种子_ls-7-03.json；交接记录/＋交接记录_景观设计基础_v1.md）",
        )
        r["最近更新"] = "2026-12-17（视频种子 ls-7-03 出片归档＋交接记录 v1）"
with CSV.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print("CSV updated")
