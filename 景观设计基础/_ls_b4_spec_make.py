# -*- coding: utf-8 -*-
"""_ls_b4_spec_make.py — 生成 景观设计基础/_ls_b4_spec.json（16 段：ch10—ch12 收尾批）。

B4 段表（照《视频课件_分段方案-v1.md》L237—262）：
  ls-10-01—10-05（第 10 章 景观设计的表现形式）
  ls-11-01—11-05（第 11 章 景观设计的方法与程序）
  ls-12-01—12-06（第 12 章 各类型的景观设计案例，含全书收口）
anchors 全部取自 `_chapters/ch1x_*.md` 原文逐字串（脚本末尾自检）。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CH10 = "ch10_景观设计的表现形式.md"
CH11 = "ch11_景观设计的方法与程序.md"
CH12 = "ch12_各类型的景观设计案例.md"

SEGS = [
    # ---------------- 第 10 章 ----------------
    dict(seg="ls-10-01", row_title="四类图，四个读者", type="S1/S5", chapter=CH10,
         figures=["fig-10-02", "fig-10-01"],
         anchors=["示意图", "分析图", "方案图", "施工图", "25 字", "图层", "地形层", "能拆开讲"],
         next="ls-10-02"),
    dict(seg="ls-10-02", row_title="制图规范：图纸的语法", type="S1/S8", chapter=CH10,
         figures=["fig-10-03", "fig-10-06"],
         anchors=["1:200—1:500", "1:20—1:50", "1:100—1:200", "0.5 mm", "0.25 mm", "0.15 mm",
                  "1:300", "133.3×80.0 mm", "2.5 mm", "1 cm²＝9 ㎡"],
         next="ls-10-03"),
    dict(seg="ls-10-03", row_title="草图与图解：想清楚再画漂亮", type="S4/S5", chapter=CH10,
         figures=["fig-10-04"],
         anchors=["猜想草图", "推敲草图", "成果草图", "气泡图", "矩阵表", "剖面图解", "叠图", "10 分钟"],
         next="ls-10-04"),
    dict(seg="ls-10-04", row_title="五张分析图：让判断看得见", type="S4/S3", chapter=CH10,
         figures=["fig-10-05"],
         anchors=["区位与周边", "现状条件", "交通与流线", "功能结构与分区", "竖向与排水",
                  "2—3 色", "10.5 小时", "23.5 小时"],
         next="ls-10-05"),
    dict(seg="ls-10-05", row_title="方案表达：从判断到成果", type="S4/S7", chapter=CH10,
         figures=["fig-10-07", "fig-10-08"],
         anchors=["总平面", "剖立面", "透视", "人形", "图签", "26.7 mm", "8.0 mm", "1:300"],
         next="ls-11-01"),
    # ---------------- 第 11 章 ----------------
    dict(seg="ls-11-01", row_title="两种做法：先查后画与先画后补", type="S5/S7", chapter=CH11,
         figures=["fig-11-01"],
         anchors=["理性分析", "直觉构想", "半天", "七天", "先查后画", "类比", "图解思考", "多方案比较"],
         next="ls-11-02"),
    dict(seg="ls-11-02", row_title="五阶段与检查点：一份方案的时间骨架", type="S7/S3", chapter=CH11,
         figures=["fig-11-02", "fig-11-03"],
         anchors=["任务书解读表", "五个数", "1.2 m", "960 ㎡", "80 ㎡", "80 人", "第 5 天", "不能跳过"],
         next="ls-11-03"),
    dict(seg="ls-11-03", row_title="调研：五件事、四种工具", type="S2/S4", chapter=CH11,
         figures=["fig-11-04"],
         anchors=["现场踏勘", "访谈", "行为观察", "资料与规范", "去三次", "104 人", "22 人", "18 分钟"],
         next="ls-11-04"),
    dict(seg="ls-11-04", row_title="立意与概念：从问题到一句话", type="S1/S5", chapter=CH11,
         figures=["fig-11-05"],
         anchors=["因为", "所以", "于是", "25 字", "一核一轴三片", "环线串珠", "一条轴线到底", "三片区分立"],
         next="ls-11-05"),
    dict(seg="ls-11-05", row_title="工期与分工：45 天怎么排", type="S3/S7", chapter=CH11,
         figures=["fig-11-06", "fig-11-07", "fig-11-08"],
         anchors=["5 天", "7 天", "10 天", "13 天", "55 人日", "33,000 元", "31,200 元", "9,000 元",
                  "第 12 天", "第 22 天", "第 35 天"],
         next="ls-12-01"),
    # ---------------- 第 12 章 ----------------
    dict(seg="ls-12-01", row_title="六类场地，三句共同的话", type="S1/S6", chapter=CH12,
         figures=["fig-12-01", "fig-12-02"],
         anchors=["给谁用", "他怎么走", "水和土怎么走", "游线与人流容量", "归属与日常",
                  "六问辨析", "22 步", "服务半径"],
         next="ls-12-02"),
    dict(seg="ls-12-02", row_title="公园与广场：两类「公共」", type="S5/S8", chapter=CH12,
         figures=["fig-12-03"],
         anchors=["环线", "2.4", "60%—70%", "25%—35%", "250—500 ㎡", "0.5—1 ㎡", "硬质", "养护"],
         next="ls-12-03"),
    dict(seg="ls-12-03", row_title="居住区与庭院：两类「身边」", type="S5/S8", chapter=CH12,
         figures=["fig-12-04"],
         anchors=["归属与日常", "单元门", "200—300 m", "十分钟", "3—8 m", "围合", "留白", "夏荫冬阳"],
         next="ls-12-04"),
    dict(seg="ls-12-04", row_title="道路与滨水：两类「线型」", type="S5/S8", chapter=CH12,
         figures=["fig-12-05"],
         anchors=["1.5 m", "1.2 m", "树池", "1.05—1.1 m", "110 mm", "0.3—0.5 浅水", "1:2—1:3", "防洪水位"],
         next="ls-12-05"),
    dict(seg="ls-12-05", row_title="三角地综合复盘：52 万怎么花", type="S3/S5", chapter=CH12,
         figures=["fig-12-06", "fig-12-08"],
         anchors=["406,300", "113,197", "519,497", "503", "541 元/㎡", "32.6%", "21.8%", "9.1%",
                  "12.5 万", "12,540 元"],
         next="ls-12-06"),
    dict(seg="ls-12-06", row_title="全书收口：十二笔账与考点", type="S3/S7", chapter=CH12,
         figures=["fig-12-07"],
         anchors=["十二笔账", "三张纸", "先查后画", "44 座", "24 m³", "52 万", "1:300", "换场地"],
         next=""),
]

spec = {"batch": "B4", "model": "solapi", "effort": "high", "segments": SEGS}
out = ROOT / "景观设计基础" / "_ls_b4_spec.json"
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")

# 自检：anchors 必须逐字出现在对应章正文（防止锚点是我编的）
bad = []
for s in SEGS:
    txt = (ROOT / "景观设计基础" / "_chapters" / s["chapter"]).read_text(encoding="utf-8")
    for a in s["anchors"]:
        if a not in txt:
            bad.append((s["seg"], a))
figs = [f for s in SEGS for f in s["figures"]]
print("segments", len(SEGS), "figs", len(figs), "unique", len(set(figs)))
print("anchors_not_in_chapter:", bad)
print("written", out)
