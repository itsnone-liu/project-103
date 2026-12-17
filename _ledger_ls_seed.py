# -*- coding: utf-8 -*-
"""_ledger_ls_seed.py — 台账 MD＋CSV 回填：景观设计基础 视频种子 1 ls-7-03"""
import csv
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
MD = ROOT / "课程课件完成情况台账_v1.md"
CSV = ROOT / "课程课件完成情况台账_v1.csv"

t = MD.read_text(encoding="utf-8")

# 1) §1 另有单段/种子成片
old = "室内环境设计初步 B1 16 段＋B2 15 段含种子 ine-3-02（2026-12-16，已计入 31/62 在产） |"
new = ("室内环境设计初步 B1 16 段＋B2 15 段含种子 ine-3-02（2026-12-16，已计入 31/62 在产）；"
       "**景观设计基础种子 1 段 ls-7-03（2026-12-17，290.50 s／astra 6.3 高推理／GPU h264_nvenc，"
       "已归档 `103/景观设计基础/视频课件/种子/`，未计入 62 段批产）** |")
assert t.count(old) == 1
t = t.replace(old, new)

# 2) §3 视频课件专项：在 室内环境设计初步 行后插 景观设计基础 行
anchor = "| 室内环境设计初步 | **31** | **B1+B2 31/62 段（分段方案 v1，2026-12-16 立项）** |"
i = t.index(anchor)
j = t.index("\n", i)
row = (
    "| 景观设计基础 | **1** | **62 段（分段方案 v1，2026-12-17 立项：绪论 1＋ch1—11 各 5＋ch12 6）** | "
    "**2%（种子 1/62）** | **种子 1 ls-7-03《80 平方米接 1200 平方米：雨水花园的三笔账》2026-12-17 出片并送审**："
    "290.50 s／54 句／1,464 字／25,413,757 B（SHA256 `2d5cb7fd…`），astra 6.3 高推理，TTS 龙小淳 −8%，web_2d；"
    "**渲染改 GPU 硬编码 h264_nvenc**（GTX 1660 SUPER；render 与 mux 两处均 NVENC、无回退；60 s 基准 nvenc p4 cq20 5.6 s vs libx264 medium crf17 33.6 s，SSIM 0.99910 vs 0.99973，体积 +20%）；"
    "QA PASS（时长 290.5 vs 290.501／空白帧 0／16 格联系表）；对证位 图 7-4（27—28 句）＋图 7-5（45 句后半—46 句）单张完整＋角标；"
    "返工：storyboard 扩写 1,513 字→回剪 1,464 字、codegen 首轮 78,312 字符截断→就地重生成 26,107 字符、资产别名致对证图被压 358×269 且重复→删别名＋放大面板重渲；"
    "token 记账 56,315（prompt 30,894／completion 25,421，首轮 codegen API 返回 0 未计）；"
    "网盘 `/apps/ss2archive/103/景观设计基础/视频课件/种子/` 6 件（mp4＋qa_sheet＋ass＋topic＋种子记录＋manifest）；"
    "B1—B4 62 段待用户审过种子后排产 |"
)
t = t[:j + 1] + row + "\n" + t[j + 1:]

# 3) §6 变更记录：在表尾分隔线前插入
sep = "\n> 后续每次更新必须在此表追加一行，并填写对应 commit hash 或“已 push / 阻塞原因”。"
k = t.index(sep)
log_row = (
    "| 2026-12-17 | 景观设计基础 | 视频种子 1 ls-7-03 出片＋渲染改 GPU 硬编码 | "
    "分段方案 v1（62 段）＋参考库 v1＋`profiles/ls.profile.yaml`＋种子 1 `ls-7-03`《80 平方米接 1200 平方米：雨水花园的三笔账》出片："
    "290.50 s／54 句／1,464 字／25,413,757 B；astra 6.3 高推理；**render 与 mux 改 GPU h264_nvenc**（GTX 1660 SUPER，无回退）；"
    "QA PASS、空白帧 0、对证图 7-4／7-5 单张＋角标；token 56,315；网盘 `103/景观设计基础/视频课件/种子/` 6 件；"
    "种子记录 `景观设计基础/视频课件_种子v1记录-ls-7-03.md`；待用户审片后再排 B1—B4 62 段 | 本次 commit，已 push `origin/main` |"
)
t = t[:k] + log_row + t[k:]

# 4) 最近更新日期保持 2026-12-17（已在）
MD.write_text(t, encoding="utf-8")
print("MD updated")

# CSV
rows = list(csv.DictReader(CSV.open(encoding="utf-8-sig", newline="")))
fields = rows[0].keys()
for r in rows:
    if r["课程"] == "景观设计基础":
        r["视频已出片"] = (
            "视频 1（种子 1 ls-7-03：290.50 s／54 句／1,464 字／25,413,757 B，2026-12-17；astra 6.3 高推理＋龙小淳 −8%；"
            "渲染 GPU h264_nvenc 无回退；QA PASS／空白帧 0；对证图 7-4、7-5；token 56,315）"
        )
        r["视频目标"] = (
            "62 段（分段方案 v1·2026-12-17 立项：绪论 1＋ch1—11 各 5＋ch12 6；种子 ls-7-03 已出，B1—B4 待审片后排产）"
        )
        r["网盘归档"] = (
            "已归档 21 件（2026-12-17：教材 5＋考务 10＋视频种子 6＝mp4 25,413,757 B＋qa_sheet＋ass＋topic＋种子记录＋manifest_种子_ls-7-03.json）"
        )
        r["网盘路径"] = (
            "/apps/ss2archive/103/景观设计基础/（装配/＋配图96幅/＋读本源文/＋manifest.json；考务件/＋manifest_考务件.json；视频课件/种子/＋manifest_种子_ls-7-03.json）"
        )
        r["综合状态"] = r["综合状态"] + "；**视频课件：分段方案 v1（62 段）＋参考库 v1＋种子 1 ls-7-03 出片送审（2026-12-17）**"
        r["最近更新"] = "2026-12-17（视频种子 ls-7-03 出片归档）"

with CSV.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(fields))
    w.writeheader()
    w.writerows(rows)
print("CSV updated")
