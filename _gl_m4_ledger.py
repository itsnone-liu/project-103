# -*- coding: utf-8 -*-
"""_gl_m4_ledger.py — M4 两段试样后的台账与事件更新"""
import csv
import json
import pathlib

BASE = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

# CSV
csv_path = BASE / "课程课件完成情况台账_v1.csv"
rows = list(csv.reader(csv_path.open(encoding="utf-8-sig")))
hdr, body = rows[0], rows[1:]
for r in body:
    if r and r[0] == "设计概论":
        r[5] = ("视频线 v1 立项：62 段；种子 1＝gl-1-01 308.62 s（astra，已过审挂 /glv.html）；"
                "M4 批产试样 2 段＝gl-1-02 292.33 s＋gl-2-01 293.83 s（2026-12-13 已出片，"
                "QA 双 PASS，审片页 /glm4.html，待用户裁定是否 M4 批产）；astra 仍只做种子")
        r[11] = "2026-12-13（M4 两段试样出片，待审）"
with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(hdr)
    w.writerows(body)

# 归档台账 md
md = BASE / "文件存储与网盘归档台账_v1.md"
t = md.read_text(encoding="utf-8")
anchor = "裁定 **astra 暂只做种子**，批产模型与 B1—B5 开工待定。"
if anchor in t and "M4 批产试样两段" not in t:
    t = t.replace(anchor, anchor + " 2026-12-13 下午按此口径用 **MiniMax M4 high** 试跑两段："
                  "`runs/gl-1-02/out/final_gl-1-02.mp4`（292.33 s，36,140,682 B）与 "
                  "`runs/gl-2-01/out/final_gl-2-01.mp4`（293.83 s，39,688,329 B），"
                  "QA 双 PASS；已挂 `http://199.68.217.229:8861/glm4.html` 审片页，未归档网盘，待用户看片后再定。")
md.write_text(t, encoding="utf-8")

# status_events
se = BASE / "_labs/status_events.json"
raw = se.read_text(encoding="utf-8").rstrip()
assert raw.endswith("]")
ev = {
    "time": "2026-12-13",
    "event": ("设计概论 M4 批产试样两段出片：gl-1-02 需求是原动力，科技是条件（292.33 s／54 句／"
              "36,140,682 B／codegen 63,698 字符 94,137 tok／含 1 次 504 重试）与 gl-2-01 中国设计概念的演变"
              "（293.83 s／54 句／39,688,329 B／codegen 52,031 字符 70,578 tok），均 MiniMax M4 high、"
              "一次过 QA（0 空白帧、0 字幕重叠）；按用户口径 astra 6.3 仍只做种子。新增审片页 "
              "/glm4.html（双播放器＋各 4 帧＋与 astra 种子对照表）与《视频课件_M4试样记录-v1.md》，"
              "批产是否用 M4 待用户裁定。"),
    "scope": "103/设计概论/视频线",
}
block = ",\n" + json.dumps(ev, ensure_ascii=False, indent=2).replace("\n", "\n  ")
new = raw[:-1].rstrip() + block + "\n]\n"
json.loads(new)
se.write_text(new, encoding="utf-8")
print("ok events=", len(json.loads(new)))
