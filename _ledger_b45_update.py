# -*- coding: utf-8 -*-
"""_ledger_b45_update.py — B4/B5 收官入账：完成台账 CSV + 归档台账 md + status_events"""
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

csv = ROOT / "课程课件完成情况台账_v1.csv"
t = csv.read_text(encoding="utf-8-sig")

old4 = ("42 段（种子1 cad-3-02 过审＋B1 10 段＋B2 16 段＋B3 15 段 2026-12-12 批产收官：cad-6-01—05/7-01—05/8-01—05；"
        "sol 高推理＋龙小淳 −8%＋浅青灰纸底；单段 QA（时长/帧方差/联络表）全绿；VLM 三红线 42/42（零软件界面/浅底贯穿/对证位教材图角标）；"
        "B1 300.25—319.56s、B2 307.93—320.74s、B3 308.26—325.36s（9 段 320—325.4s 超原 290—320 带 ≤5.4s，登记为语速漂移待修）；"
        "B1 16 件＋B2 17 件＋B3 16 件网盘归档字节核对全对）")
new4 = ("62 段全齐（2026-12-12 收官：种子1 cad-3-02 过审＋B1 10＋B2 16＋B3 15＋B4 14＋B5 7；"
        "cad-00/1-01—04/2-01—05/3-01—06/4-01—05/5-01—05/6-01—05/7-01—05/8-01—05/9-01—05/10-01—04/11-01—05/12-01—05/ca1/ca2）；"
        "sol 高推理＋龙小淳 −8%＋浅青灰纸底；单段 QA（时长/帧方差/联络表）全绿；"
        "VLM 三红线 62/62（零软件界面／浅底贯穿／对证位教材图角标，逐段对证位实帧复核）；"
        "时长 B1 300.25—319.56s、B2 307.93—320.74s、B3 308.26—325.36s、B4 313.23—329.43s、B5 315.14—331.22s；"
        "五批网盘归档 73 件（57 mp4＋5 manifest＋种子/其他）远端逐件字节核对全对）")
assert old4 in t, "csv[4]"
t = t.replace(old4, new4)

old5 = "62 段（分段方案 v1：绪论 1＋ch1 5＋ch2 5＋ch3—12 各 4＋收官 1；B1 审过后 B2—B5 52 段批产：B2 16/B3 15/B4 14/B5 7）"
new5 = ("62 段（分段方案 v1：绪论 1＋ch1 5＋ch2 5＋ch3—12 各 4＋收官 1；B1 审过后 B2—B5 52 段批产："
        "B2 16/B3 15/B4 14/B5 7 —— 62/62 全部成片并归档）")
assert old5 in t, "csv[5]"
t = t.replace(old5, new5)

old8 = "视频线 2026-12-11 立项·种子过审→2026-12-12 B1 10 段＋B2 16 段＋B3 15 段批产收官待审"
new8 = "视频线 2026-12-11 立项·种子过审→2026-12-12 62 段全量批产收官待审"
assert old8 in t, "csv[8]"
t = t.replace(old8, new8)

old9 = ("B2 17 件（16 mp4＋manifest，合计 277,365,808 B）＋B3 16 件（15 mp4＋manifest，合计 264,923,531 B），"
        "远端逐件字节核对全对")
new9 = ("B2 17 件（16 mp4＋manifest，277,365,808 B）＋B3 16 件（15＋manifest，264,923,531 B）"
        "＋B4 15 件（14＋manifest，253,583,927 B）＋B5 8 件（7＋manifest，131,156,065 B），远端逐件字节核对全对")
assert old9 in t, "csv[9]"
t = t.replace(old9, new9)

old14 = "/apps/ss2archive/103/计算机辅助设计/（线上实践/＋视频课件/种子1/＋视频课件/B1/＋视频课件/B2/＋视频课件/B3/）"
new14 = ("/apps/ss2archive/103/计算机辅助设计/（线上实践/＋视频课件/种子1/＋视频课件/B1/＋视频课件/B2/"
         "＋视频课件/B3/＋视频课件/B4/＋视频课件/B5/）")
assert old14 in t, "csv[14]"
t = t.replace(old14, new14)

old15 = "2026-12-12（B3 批产 15 段收官＋网盘归档；B1/B2/B3 均待用户审）"
new15 = "2026-12-12（B4/B5 批产收官——62/62 全齐并网盘归档；全部待用户审）"
assert old15 in t, "csv[15]"
t = t.replace(old15, new15)
csv.write_text(t, encoding="utf-8")
print("CSV 更新 OK")

md = ROOT / "文件存储与网盘归档台账_v1.md"
m = md.read_text(encoding="utf-8-sig")
old = "| 计算机辅助设计 | `103/计算机辅助设计/` | 49 | 717.2 MB |"
assert old in m, "md row"
m = m.replace(old, "| 计算机辅助设计 | `103/计算机辅助设计/` | 73 | 1,102.2 MB |")

anchor = "VLM 三红线 15 帧抽查 14 通过＋cad-6-01 经二次复核判为纸面信息图非软件界面），远端逐件字节核对全对**"
assert anchor in m, "md anchor"
add = ("；**`视频课件/B4/` 15 件：14 mp4＋`manifest.json`（253,583,927 B，时长 313.23—329.43s）"
       "＋**`视频课件/B5/` 8 件：7 mp4＋`manifest.json`（131,156,065 B，时长 315.14—331.22s）**"
       "——B4/B5 共 21 段同参数；对证位逐段实帧复核（按 code 实测 evidence 窗抽帧）21/21 读到「教材图 X-Y」角标＋异质图版；"
       "VLM 三红线 21/21；远端逐件字节核对全对")
m = m.replace(anchor, anchor[:-2] + add)
md.write_text(m, encoding="utf-8")
print("归档台账 更新 OK")

se = ROOT / "_labs" / "status_events.json"
events = json.loads(se.read_text(encoding="utf-8-sig"))
events.append({
    "time": "2026-12-12",
    "event": "CAD 视频线全量收官：62/62 段成片（B4 14 段 313.23—329.43s＋B5 7 段 315.14—331.22s），"
             "五批网盘归档 B1—B5 共 73 件、远端逐件字节核对全对；"
             "本阶段两处质量修正：①cad-12-01「同一个包」原画成带标题条＋三圆点的窗口形态（触零软件界面红线）→ 改纸箱提手＋封条重渲（17,692,540B/319.27s）并单件重传；"
             "②对证位核验口径纠偏——按 topic「第 N 句」抽帧会漏（图仅在该句内 20%—86% 出现），改为从 code 的 evidence 窗（start/end、FIG.from/until、imageWindow、physicalCue）抽帧，"
             "6 段「未捕到角标」经窗重抽后 6/6 成立；③VLM 读角标偶有 9-5/9-3 误读，重抽窗帧后逐字确认 9-5。",
    "scope": "103/计算机辅助设计/视频课件/B4+B5",
})
se.write_text(json.dumps(events, ensure_ascii=False, indent=2), encoding="utf-8")
print("status_events 更新 OK", len(events))
