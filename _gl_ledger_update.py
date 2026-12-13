# -*- coding: utf-8 -*-
"""_gl_ledger_update.py — 设计概论视频线种子归档后的台账更新（CSV＋md 台账＋status_events）"""
import csv
import json
import pathlib

BASE = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

# ---------- 1) CSV ----------
csv_path = BASE / "课程课件完成情况台账_v1.csv"
rows = list(csv.reader(csv_path.open(encoding="utf-8-sig")))
hdr, body = rows[0], rows[1:]
for r in body:
    if r and r[0] == "设计概论":
        r[4] = "1（种子 gl-1-01，2026-12-13；全课 62 段待批产）"
        r[5] = ("视频线 v1 立项：62 段（绪论 1＋21 章 59＋案例 2；ch10/ch11 各 5 段）"
                "；种子 1＝gl-1-01《设计是人类特有的创造性活动》308.62 s/54 句/53,997,538 B"
                "（astra 6.3 高推理）；批产 B1—B5 待用户审片")
        r[8] = ("教材解析形态收官；视频线 v1 立项并出种子 1（2026-12-13）："
                "分段方案＋参考库＋gl profile＋astra 接入；批产待审片；00688·专科环艺·自考")
        r[9] = "视频课件 7 件已归档（2026-12-13；远端 ls 字节核对一致，附 SHA256 manifest）"
        r[10] = r[10].rstrip("（") + "；/视频课件/（种子 1＋分段方案＋参考库＋manifest）"
        r[11] = "2026-12-13（视频线种子 1 出片并归档）"
with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(hdr)
    w.writerows(body)

# ---------- 2) md 台账增量 ----------
md = BASE / "文件存储与网盘归档台账_v1.md"
t = md.read_text(encoding="utf-8")
add = (
    "\n> **2026-12-13 增量（设计概论视频线立项＋种子 1 归档）**：设计概论视频线当日立项"
    "（分段方案 v1 62 段：绪论 1＋21 章 59＋案例 2；参考库 v1；`profiles/gl.profile.yaml`；"
    "`pipeline/llm.py` 接入 astra 6.3）；种子 1＝**gl-1-01《设计是人类特有的创造性活动》** 出片："
    "`103/设计概论/视频课件/` 7 件——mp4（53,997,538 B，308.62 s/54 句/1,463 字稿，"
    "astra 6.3 高推理＋龙小淳 −8%，1920×1080·24 fps，字幕 54 条）＋分段方案（23,688 B）"
    "＋参考库（7,858 B）＋种子记录（5,648 B）＋topic/storyboard＋manifest（1,022 B，SHA256）；"
    "远端 ls 字节逐件核对一致。制作中修掉 5 个问题（资产别名缺失两度 render 失败、storyboard "
    "禁语「所谓」重跑 TTS、次要文字过浅对比度修复、重 TTS 后时间轴补丁 55 项、TIMELINE_INVALID 自检）。"
    "本地 `runs/gl-1-01/out/final_gl-1-01.mp4` 保留待用户审片；审过后按 B1—B5 批产。\n"
)
if "设计概论视频线立项＋种子 1 归档" not in t:
    t = t.rstrip() + "\n" + add

# 待办第 2 条更新
t = t.replace("设计概论无视频线。", "设计概论已于 2026-12-13 立项并出种子 1（gl-1-01），批产待审片。")
md.write_text(t, encoding="utf-8")

# ---------- 3) status_events ----------
se = BASE / "_labs/status_events.json"
events = json.loads(se.read_text(encoding="utf-8"))
events.append({
    "time": "2026-12-13",
    "event": ("设计概论视频线立项＋种子 1：分段方案 v1（62 段＝绪论 1＋21 章 59＋案例 2，"
              "按教材 275,349 字权重分配，ch10/ch11 各 5 段）＋参考库 v1（282 条图注分章盘点）＋"
              "profiles/gl.profile.yaml＋pipeline 接入 astra 6.3；种子 gl-1-01 出片 308.62 s/"
              "53,997,538 B/54 句，QA PASS、0 空白帧，教材图 1-1 对证在位；7 件归档 "
              "/apps/ss2archive/103/设计概论/视频课件/，远端字节核对一致。"),
    "scope": "103 视频线/设计概论",
})
se.write_text(json.dumps(events, ensure_ascii=False, indent=1), encoding="utf-8")
print("CSV/md/status_events 更新完成；events=", len(events))
