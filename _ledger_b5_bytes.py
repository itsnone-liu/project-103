# -*- coding: utf-8 -*-
"""_ledger_b5_bytes.py — B5 重传后字节刷新入账（12-04 复原重渲 19,672,564B，B5 合计 133,026,252B）"""
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

# CSV
csv = ROOT / "课程课件完成情况台账_v1.csv"
t = csv.read_text(encoding="utf-8-sig")
pairs = [
    ("＋B5 8 件（7＋manifest，131,156,065 B），远端逐件字节核对全对",
     "＋B5 8 件（7＋manifest，133,026,252 B），远端逐件字节核对全对"),
    ("61 段落带＋cad-12-04 331.22s 超 1.2s 经裁定接受；",
     "61 段落带＋cad-12-04 331.22s 超 1.2s 经裁定接受、不改长度（该段曾误启短剪，已回滚原稿重渲复原）；"),
]
for a, b in pairs:
    assert a in t, a[:24]
    t = t.replace(a, b)
csv.write_text(t, encoding="utf-8")
print("CSV OK")

# 归档台账 md
md = ROOT / "文件存储与网盘归档台账_v1.md"
m = md.read_text(encoding="utf-8-sig")
pairs = [
    ("7 mp4＋`manifest.json`（131,156,065 B，时长 315.14—331.22s）",
     "7 mp4＋`manifest.json`（133,026,252 B，时长 315.14—331.22s；12-04 复原重渲 19,672,564 B/331.22 s）"),
    ("| 计算机辅助设计 | `103/计算机辅助设计/` | 73 | 1,102.2 MB |",
     "| 计算机辅助设计 | `103/计算机辅助设计/` | 73 | 1,104.1 MB |"),
]
for a, b in pairs:
    assert a in m, a[:24]
    m = m.replace(a, b)
md.write_text(m, encoding="utf-8")
print("归档台账 OK")

# status_events
se = ROOT / "_labs" / "status_events.json"
ev = json.loads(se.read_text(encoding="utf-8-sig"))
ev.append({
    "time": "2026-12-12",
    "event": "CAD 视频线时长口径定案：用户裁定接受 290—330 s 验收带，62 段不再改长度。"
             "期间 cad-12-04 曾按旧口径短剪并重渲（TTS 328.03s），经用户指示立即停机、回滚旁白原稿（1474 字符）重渲复原为 331.22 s / 19,672,564 B，"
             "单件重传＋manifest 刷新，B5 合计 133,026,252 B，远端逐件字节核对全对；对证位复核（78—88s 窗）仍读到「教材图 12-4」角标＋计分卡图版。"
             "统计表落地 CAD视频课件统计表_v1.md：62/62、1,081,275,399 B、300.25—331.22 s、均值 317.50 s。",
    "scope": "103/计算机辅助设计/视频课件",
})
se.write_text(json.dumps(ev, ensure_ascii=False, indent=2), encoding="utf-8")
print("status_events OK", len(ev))
