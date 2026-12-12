# -*- coding: utf-8 -*-
"""_ledger_b2_update.py — B2 收官入账：完成台账 CSV + 归档台账 md + status_events"""
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

# ---- 1. 完成情况台账 CSV（整串定点替换，避开字段内 ASCII 逗号切分） ----
csv = ROOT / "课程课件完成情况台账_v1.csv"
t = csv.read_text(encoding="utf-8-sig")

old4 = ("11 段（种子1 cad-3-02 过审＋B1 10 段 2026-12-12 批产收官：cad-00/1-01—04/2-01—05；"
        "sol 高推理＋龙小淳 −8%＋浅青灰纸底；双门禁 10/10；VLM 三红线 10/10（零软件界面/浅底贯穿/对证位教材图角标）；"
        "时长 300.25—319.56s 全落 290—320 带；B1 网盘归档 16 件字节核对全对）")
new4 = ("27 段（种子1 cad-3-02 过审＋B1 10 段＋B2 16 段 2026-12-12 批产收官：cad-3-01—06/4-01—05/5-01—05；"
        "sol 高推理＋龙小淳 −8%＋浅青灰纸底；双门禁全绿；VLM 三红线 27/27（零软件界面/浅底贯穿/对证位教材图角标）；"
        "B1 时长 300.25—319.56s、B2 307.93—320.74s 全落 290—320 带；B1 16 件＋B2 16 件网盘归档字节核对全对）")
assert old4 in t
t = t.replace(old4, new4)

old8 = ("教材工程v0.1.1收官（12章正文+96/96配图+DOCX图随文走）；线上实践 12/12；"
        "视频线 2026-12-11 立项·种子过审→2026-12-12 B1 10 段批产收官待审；04856·专升本·5学分·学位课★·自编")
new8 = ("教材工程v0.1.1收官（12章正文+96/96配图+DOCX图随文走）；线上实践 12/12；"
        "视频线 2026-12-11 立项·种子过审→2026-12-12 B1 10 段＋B2 16 段批产收官待审；04856·专升本·5学分·学位课★·自编")
assert old8 in t
t = t.replace(old8, new8)

old9 = ("已归档线上实践 63 件（2026-12-11）＋种子1 2 件（2026-12-11）＋B1 16 件（2026-12-12：10 mp4＋manifest，"
        "合计 152,378,413 B，远端逐件字节核对全对）")
new9 = ("已归档线上实践 63 件（2026-12-11）＋种子1 2 件（2026-12-11）＋B1 16 件（2026-12-12：10 mp4＋manifest，"
        "合计 152,378,413 B）＋B2 17 件（2026-12-12：16 mp4＋manifest，合计 277,365,808 B），远端逐件字节核对全对")
assert old9 in t
t = t.replace(old9, new9)

old10 = "/apps/ss2archive/103/计算机辅助设计/（线上实践/＋视频课件/种子1/＋视频课件/B1/）"
new10 = "/apps/ss2archive/103/计算机辅助设计/（线上实践/＋视频课件/种子1/＋视频课件/B1/＋视频课件/B2/）"
assert old10 in t
t = t.replace(old10, new10)

old11 = "2026-12-12（B1 批产 10 段收官＋网盘归档，待用户审 B1）"
new11 = "2026-12-12（B2 批产 16 段收官＋网盘归档；B1/B2 均待用户审）"
assert old11 in t
t = t.replace(old11, new11)
csv.write_text(t, encoding="utf-8")
print("CSV 更新 OK")

# ---- 2. 归档台账 md ----
md = ROOT / "文件存储与网盘归档台账_v1.md"
m = md.read_text(encoding="utf-8-sig")
old = "| 计算机辅助设计 | `103/计算机辅助设计/` | 16 | 187.8 MB |"
assert old in m
new = "| 计算机辅助设计 | `103/计算机辅助设计/` | 33 | 452.3 MB |"
m = m.replace(old, new)

anchor = ("远端 ls 字节核对一致**；**`视频课件/B1/` 11 件（2026-12-12）：10 mp4＋`manifest.json`（2,532 B，SHA256×10）"
          "——B1 批产 10 段（cad-00/1-01—04/2-01—05，时长 300.25—319.56s，合计 152,375,881 B，"
          "sol 高推理＋龙小淳 −8%；时长门禁/audit 双绿；VLM 三红线 10/10），远端逐件字节核对全对**")
repl = (anchor[:-2] + "；**`视频课件/B2/` 17 件（2026-12-12）：16 mp4＋`manifest.json`（3,902 B，SHA256×16）"
        "——B2 批产 16 段（cad-3-01—06/4-01—05/5-01—05，时长 307.93—320.74s，合计 277,365,808 B，"
        "同参数；storyboard 全 52 句/1450—1475 字窗；VLM 三红线 16/16＋对证位物理窗复核），远端逐件字节核对全对**")
assert anchor in m
m = m.replace(anchor, repl)
md.write_text(m, encoding="utf-8")
print("归档台账 更新 OK")

# ---- 3. status_events ----
se = ROOT / "_labs" / "status_events.json"
events = json.loads(se.read_text(encoding="utf-8-sig"))
events.append({
    "time": "2026-12-12",
    "event": "CAD 视频线 B2 批产收官：16/16 段成片（cad-3-01—06/4-01—05/5-01—05，307.93—320.74s 全落 290—320 带），"
             "双门禁全绿＋VLM 三红线 16/16＋对证位逐段物理窗复核；网盘 B2/ 归档 17 件（277,365,808 B）字节核对全对；"
             "批产期四类新坑入契约：ch3—5 storyboard 字数系统性偏重（52 句/1650±40 字→修剪至 1450—1475）＋"
             "3-03 教材图多栏需左栏裁切资产＋5-02 分节预算假算术（280≠300）致 AUDIT_CONTRACT＋百炼 TTS 偶发 400 需手动补 timing；"
             "待用户审 B1/B2，审过启 B3—B5（46 段）",
    "scope": "103/计算机辅助设计/视频课件/B2",
})

se.write_text(json.dumps(events, ensure_ascii=False, indent=2), encoding="utf-8")
print("status_events 更新 OK", len(events))
