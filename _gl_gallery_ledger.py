# -*- coding: utf-8 -*-
"""_gl_gallery_ledger.py — 种子挂画廊后的记录更新（种子记录＋CSV＋md 台账＋status_events）"""
import csv
import json
import pathlib

BASE = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

# ---------- 1) 种子记录追加审片意见 ----------
p = BASE / "设计概论/视频课件_种子v1记录-gl-1-01.md"
t = p.read_text(encoding="utf-8")
add = """
## 六、用户审片意见（2026-12-13）

- 结论：**质量确有提升，种子通过**。
- 处置：种子已挂画廊审片页 `http://100.84.28.40:8861/glv.html`（页面文件 `设计概论/_gallery_gl.html`；视频/海报/6 帧/文档路由 `/glv/…`，服务 `_serve_t1.py` 8861）。
- 模型口径：**暂时只让 astra 做种子**，批产是否用 astra、还是只给史论/美学/门类难段，待用户想清楚再定；B1—B5 暂不开工。
"""
if "## 六、用户审片意见" not in t:
    t = t.rstrip() + "\n" + add
p.write_text(t, encoding="utf-8")

# ---------- 2) CSV ----------
csv_path = BASE / "课程课件完成情况台账_v1.csv"
rows = list(csv.reader(csv_path.open(encoding="utf-8-sig")))
hdr, body = rows[0], rows[1:]
for r in body:
    if r and r[0] == "设计概论":
        r[5] = ("视频线 v1 立项：62 段（绪论 1＋21 章 59＋案例 2；ch10/ch11 各 5 段）"
                "；种子 1＝gl-1-01 已出片 308.62 s（2026-12-13 用户审片通过并挂画廊 /glv.html）；"
                "astra 6.3 暂只用于种子，批产模型与 B1—B5 开工待用户裁定")
        r[11] = "2026-12-13（种子 1 审片通过、挂画廊；批产待定）"
with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(hdr)
    w.writerows(body)

# ---------- 3) md 归档台账：在 12-13 增量段后补一句 ----------
md = BASE / "文件存储与网盘归档台账_v1.md"
t = md.read_text(encoding="utf-8")
anchor = "本地 `runs/gl-1-01/out/final_gl-1-01.mp4` 保留待用户审片；审过后按 B1—B5 批产。"
if anchor in t and "已挂画廊" not in t:
    t = t.replace(anchor,
                  "本地 `runs/gl-1-01/out/final_gl-1-01.mp4` 保留；"
                  "**2026-12-13 用户审片通过（质量提升）并挂画廊审片页 `http://100.84.28.40:8861/glv.html`**；"
                  "裁定 **astra 暂只做种子**，批产模型与 B1—B5 开工待定。")
md.write_text(t, encoding="utf-8")

# ---------- 4) status_events（保持 2 空格缩进） ----------
se = BASE / "_labs/status_events.json"
raw = se.read_text(encoding="utf-8").rstrip()
assert raw.endswith("]")
ev = {
    "time": "2026-12-13",
    "event": ("设计概论种子 1 审片通过（用户：质量有提升）并挂画廊：新增 "
              "`设计概论/_gallery_gl.html` 与 `_serve_t1.py` 路由 `/glv.html`＋`/glv/…`"
              "（mp4 53,997,538 B、poster、6 帧、分段方案/参考库/种子记录/storyboard/topic/QA 联系表），"
              "8861 服务已重启并本地/尾网 100.84.28.40 验证 200；用户裁定 astra 6.3 暂只用于种子，"
              "批产模型与 B1—B5 开工待定。"),
    "scope": "103/设计概论/视频线",
}
block = ",\n" + json.dumps(ev, ensure_ascii=False, indent=2).replace("\n", "\n  ")
new = raw[:-1].rstrip() + block + "\n]\n"
json.loads(new)
se.write_text(new, encoding="utf-8")
print("updated; events=", len(json.loads(new)))
