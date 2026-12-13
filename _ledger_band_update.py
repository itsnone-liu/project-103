# -*- coding: utf-8 -*-
"""_ledger_band_update.py — 把台账里的时长口径统一为「290—330 s 验收带（用户 2026-12-12 裁定接受）」
并记录 cad-12-04 331.22 s 为经裁定接受的唯一超带段（不再改长度）。"""
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

csv = ROOT / "课程课件完成情况台账_v1.csv"
t = csv.read_text(encoding="utf-8-sig")
old = ("时长 B1 300.25—319.56s、B2 307.93—320.74s、B3 308.26—325.36s、B4 313.23—329.43s、B5 315.14—331.22s；")
new = ("时长统一按 290—330s 验收带（300s±10%，2026-12-12 用户裁定）：实测 B1 300.25—319.56s、B2 307.93—320.74s、"
       "B3 308.26—325.36s、B4 313.23—329.43s、B5 315.14—331.22s，61 段落带＋cad-12-04 331.22s 超 1.2s 经裁定接受；")
assert old in t, "csv[4] 未命中"
csv.write_text(t.replace(old, new), encoding="utf-8")
print("CSV 时长口径已更新")

md = ROOT / "文件存储与网盘归档台账_v1.md"
m = md.read_text(encoding="utf-8-sig")
old2 = "（9 段 320—325.4s 超原 290—320 带 ≤5.4s，登记为语速漂移待修）"
new2 = "（320—330s 段按 290—330s 验收带通过）"
assert old2 in m, "md 旧口径未命中"
m = m.replace(old2, new2)
old3 = "——B4/B5 共 21 段同参数；"
new3 = ("——B4/B5 共 21 段同参数（时长口径同为 290—330s 验收带；cad-12-04 331.22s 超带 1.2s，"
        "2026-12-12 用户裁定接受、不再改长度）；")
assert old3 in m, "md B4/B5 未命中"
m = m.replace(old3, new3)
md.write_text(m, encoding="utf-8")
print("归档台账 时长口径已更新")
