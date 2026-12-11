# _ledger_b1_update.py — B1 收官入账：完成台账 CSV CAD 行 + 归档台账 md CAD 行
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

# ---- 1. 完成情况台账 CSV ----
csv = ROOT / "课程课件完成情况台账_v1.csv"
rows = csv.read_text(encoding="utf-8-sig").split("\n")
for i, r in enumerate(rows):
    if r.startswith("计算机辅助设计,"):
        f = r.split(",")
        assert len(f) == 12, f"字段数 {len(f)}"
        # f4 视频已出片 / f5 视频目标 / f8 综合状态 / f9 网盘归档 / f11 最近更新
        f[4] = ("11 段（种子1 cad-3-02 过审＋B1 10 段 2026-12-12 批产收官：cad-00/1-01—04/2-01—05；"
                "sol 高推理＋龙小淳 −8%＋浅青灰纸底；双门禁 10/10；VLM 三红线 10/10（零软件界面/浅底贯穿/对证位教材图角标）；"
                "时长 300.25—319.56s 全落 290—320 带；B1 网盘归档 16 件字节核对全对）")
        f[5] = ("62 段（分段方案 v1：绪论 1＋ch1 5＋ch2 5＋ch3—12 各 4＋收官 1；B1 审过后 B2—B5 52 段批产："
                "B2 16/B3 15/B4 14/B5 7）")
        f[8] = ("教材工程v0.1.1收官（12章正文+96/96配图+DOCX图随文走）；线上实践 12/12；"
                "视频线 2026-12-11 立项·种子过审→2026-12-12 B1 10 段批产收官待审；"
                "04856·专升本·5学分·学位课★·自编")
        f[9] = ("已归档线上实践 63 件（2026-12-11）＋种子1 2 件（2026-12-11）＋B1 16 件（2026-12-12：10 mp4＋manifest，"
                "合计 152,378,413 B，远端逐件字节核对全对）")
        f[10] = "/apps/ss2archive/103/计算机辅助设计/（线上实践/＋视频课件/种子1/＋视频课件/B1/）"
        f[11] = "2026-12-12（B1 批产 10 段收官＋网盘归档，待用户审 B1）"
        rows[i] = ",".join(f)
        break
csv.write_text("\n".join(rows), encoding="utf-8")
print("CSV 更新 OK")

# ---- 2. 归档台账 md：CAD 行 5→16 件 / 42.57→187.8 MB ----
md = ROOT / "文件存储与网盘归档台账_v1.md"
t = md.read_text(encoding="utf-8-sig")
old = "| 计算机辅助设计 | `103/计算机辅助设计/` | 5 | 42.57 MB |"
assert old in t
new = "| 计算机辅助设计 | `103/计算机辅助设计/` | 16 | 187.8 MB |"
t = t.replace(old, new)
# 段落增补（种子1 描述后追加 B1）
anchor = "远端 ls 字节核对一致** | 根级目录 2026-12-06 整目录移入；视频线 2026-12-11 立项当日种子归档 |"
assert anchor in t
repl = ("远端 ls 字节核对一致**；**`视频课件/B1/` 11 件（2026-12-12）：10 mp4＋`manifest.json`（2,532 B，SHA256×10）"
        "——B1 批产 10 段（cad-00/1-01—04/2-01—05，时长 300.25—319.56s，合计 152,375,881 B，"
        "sol 高推理＋龙小淳 −8%；时长门禁/audit 双绿；VLM 三红线 10/10），远端逐件字节核对全对** | "
        "根级目录 2026-12-06 整目录移入；视频线 2026-12-11 立项当日种子归档；B1 2026-12-12 批产收官归档 |")
t = t.replace(anchor, repl)
md.write_text(t, encoding="utf-8")
print("归档台账 更新 OK")

# ---- 3. status_events 追加 ----
se = ROOT / "_labs" / "status_events.json"
import json
events = json.loads(se.read_text(encoding="utf-8-sig"))
events.append({
    "time": "2026-12-12",
    "event": "CAD 视频线 B1 批产收官：10/10 段成片（cad-00/1-01—04/2-01—05，300.25—319.56s 全落带），"
             "双门禁全绿＋VLM 三红线 10/10；网盘 B1/ 归档 16 件字节核对全对；"
             "批产期两坑修复入契约：codegen duration 锁 TTS 实测总长（cad-1-04/2-01 实案）＋"
             "ch2 五段分镜偏重修剪 4 段重产；待用户审 B1，审过启 B2—B5（52 段）",
    "scope": "103/计算机辅助设计/视频课件/B1",
})
se.write_text(json.dumps(events, ensure_ascii=False, indent=1), encoding="utf-8")
print("status_events 追加 OK（共 %d 条）" % len(events))
