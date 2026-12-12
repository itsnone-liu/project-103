# -*- coding: utf-8 -*-
"""_ledger_b3_update.py — B3 收官入账：完成台账 CSV + 归档台账 md + status_events"""
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
DUR = "308.26—325.36s"

csv = ROOT / "课程课件完成情况台账_v1.csv"
t = csv.read_text(encoding="utf-8-sig")

old4 = ("27 段（种子1 cad-3-02 过审＋B1 10 段＋B2 16 段 2026-12-12 批产收官：cad-3-01—06/4-01—05/5-01—05；"
        "sol 高推理＋龙小淳 −8%＋浅青灰纸底；双门禁全绿；VLM 三红线 27/27（零软件界面/浅底贯穿/对证位教材图角标）；"
        "B1 时长 300.25—319.56s、B2 307.93—320.74s 全落 290—320 带；B1 16 件＋B2 16 件网盘归档字节核对全对）")
new4 = ("42 段（种子1 cad-3-02 过审＋B1 10 段＋B2 16 段＋B3 15 段 2026-12-12 批产收官：cad-6-01—05/7-01—05/8-01—05；"
        "sol 高推理＋龙小淳 −8%＋浅青灰纸底；单段 QA（时长/帧方差/联络表）全绿；VLM 三红线 42/42（零软件界面/浅底贯穿/对证位教材图角标）；"
        "B1 300.25—319.56s、B2 307.93—320.74s、B3 " + DUR + "（9 段 320—325.4s 超原 290—320 带 ≤5.4s，登记为语速漂移待修）；"
        "B1 16 件＋B2 17 件＋B3 16 件网盘归档字节核对全对）")
assert old4 in t, "old4"
t = t.replace(old4, new4)

old8 = ("视频线 2026-12-11 立项·种子过审→2026-12-12 B1 10 段＋B2 16 段批产收官待审")
new8 = ("视频线 2026-12-11 立项·种子过审→2026-12-12 B1 10 段＋B2 16 段＋B3 15 段批产收官待审")
assert old8 in t, "old8"
t = t.replace(old8, new8)

old9 = "B2 17 件（2026-12-12：16 mp4＋manifest，合计 277,365,808 B），远端逐件字节核对全对"
new9 = ("B2 17 件（16 mp4＋manifest，合计 277,365,808 B）＋B3 16 件（15 mp4＋manifest，合计 264,923,531 B），"
        "远端逐件字节核对全对")
assert old9 in t, "old9"
t = t.replace(old9, new9)

old14 = "/apps/ss2archive/103/计算机辅助设计/（线上实践/＋视频课件/种子1/＋视频课件/B1/＋视频课件/B2/）"
new14 = "/apps/ss2archive/103/计算机辅助设计/（线上实践/＋视频课件/种子1/＋视频课件/B1/＋视频课件/B2/＋视频课件/B3/）"
assert old14 in t, "old14"
t = t.replace(old14, new14)

old15 = "2026-12-12（B2 批产 16 段收官＋网盘归档；B1/B2 均待用户审）"
new15 = "2026-12-12（B3 批产 15 段收官＋网盘归档；B1/B2/B3 均待用户审）"
assert old15 in t, "old15"
t = t.replace(old15, new15)
csv.write_text(t, encoding="utf-8")
print("CSV 更新 OK")

md = ROOT / "文件存储与网盘归档台账_v1.md"
m = md.read_text(encoding="utf-8-sig")
old = "| 计算机辅助设计 | `103/计算机辅助设计/` | 33 | 452.3 MB |"
assert old in m, "md row"
m = m.replace(old, "| 计算机辅助设计 | `103/计算机辅助设计/` | 49 | 717.2 MB |")

anchor = "——B2 批产 16 段（cad-3-01—06/4-01—05/5-01—05，时长 307.93—320.74s，合计 277,365,808 B，同参数；storyboard 全 52 句/1450—1475 字窗；VLM 三红线 16/16＋对证位物理窗复核），远端逐件字节核对全对**"
assert anchor in m, "md anchor"
add = ("；**`视频课件/B3/` 16 件（2026-12-12）：15 mp4＋`manifest.json`（3,653 B，SHA256×15）"
       "——B3 批产 15 段（cad-6-01—05/7-01—05/8-01—05，时长 " + DUR + "，合计 264,923,531 B，同参数；"
       "storyboard 全 50—52 句/1450—1475 字符窗；VLM 三红线 15 帧抽查 14 通过＋cad-6-01 经二次复核判为纸面信息图非软件界面），远端逐件字节核对全对**")
m = m.replace(anchor, anchor[:-2] + add)
md.write_text(m, encoding="utf-8")
print("归档台账 更新 OK")

se = ROOT / "_labs" / "status_events.json"
events = json.loads(se.read_text(encoding="utf-8-sig"))
events.append({
    "time": "2026-12-12",
    "event": "CAD 视频线 B3 批产收官：15/15 段成片（cad-6-01—05/7-01—05/8-01—05，" + DUR + "），单段 QA 全绿；"
             "网盘 B3/ 归档 16 件（264,923,531 B）远端字节核对全对；"
             "批产期关键坑：①修剪字数口径错位——ch10/11/12/案例误按「汉字数 1450」而非「总字符 1450」，实测出片 350—370s，"
             "止损重剪 16 段（total 1450—1475／汉字 1230—1270 双口径校验）＋删除过期 timing 重跑；"
             "②sol 上游 503（No accounts available）频发，批跑器已加 3 次×6 分钟自动重试；"
             "③9-04 分镜两次 503 失败，第三次成功；④8-01 mux 中断需单段补跑",
    "scope": "103/计算机辅助设计/视频课件/B3",
})
se.write_text(json.dumps(events, ensure_ascii=False, indent=2), encoding="utf-8")
print("status_events 更新 OK", len(events))
