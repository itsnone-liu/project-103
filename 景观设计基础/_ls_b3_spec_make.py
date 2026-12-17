# -*- coding: utf-8 -*-
"""_ls_b3_spec_make.py — 生成 景观设计基础/_ls_b3_spec.json（15 段：ls-7-01—7-05、ls-8-01—8-05、ls-9-01—9-05）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CH7 = "ch07_水体：理水与亲水.md"
CH8 = "ch08_道路：园路与游线.md"
CH9 = "ch09_环境设施：坐憩与小品.md"

SEGS = [
    dict(seg="ls-7-01", row_title="理水三型：静水、动水、落水", type="S1/S8", chapter=CH7,
         figures=["fig-07-02"],
         anchors=["静水", "动水", "落水", "80 ㎡", "60 ㎡", "1.5 千瓦", "手压泵", "跌水"],
         next="ls-7-02"),
    dict(seg="ls-7-02", row_title="亲水安全：人怎么靠水", type="S5/S2", chapter=CH7,
         figures=["fig-07-03"],
         anchors=["0.3—0.5 m", "0.6 m", "1.05—1.1 m", "110 mm", "1:2—1:3", "0.2 m", "边缘态", "介入态"],
         next="ls-7-03"),
    dict(seg="ls-7-03", row_title="80 平方米接 1200 平方米：雨水花园的三笔账", type="S3/S4", chapter=CH7,
         figures=["fig-07-04", "fig-07-05"],
         anchors=["80 ㎡", "1200 ㎡", "6.7%", "30 mm", "0.85", "30.6 m³", "24 m³", "6.6 m³",
                  "12.5 mm/h", "15.3 m³", "24 h"],
         next="ls-7-04"),
    dict(seg="ls-7-04", row_title="关闸账：水景的全生命周期", type="S3/S5", chapter=CH7,
         figures=["fig-07-01", "fig-07-06"],
         anchors=["关闸", "旱溪", "14.5 万", "2 万", "12.5 万", "1,080 元", "3,240 元", "0.6 元/度"],
         next="ls-7-05"),
    dict(seg="ls-7-05", row_title="海绵口径与水的去处图", type="S3/S7", chapter=CH7,
         figures=["fig-07-07", "fig-07-08"],
         anchors=["渗、滞、蓄、净、用、排", "年径流总量控制率", "70%—75%", "1200 ㎡", "30.6 m³",
                  "24 m³", "6.6 m³", "6.7%"],
         next="ls-8-01"),
    dict(seg="ls-8-01", row_title="分级与尺度：路的四张身份证", type="S1/S3", chapter=CH8,
         figures=["fig-08-02", "fig-08-04", "fig-08-06"],
         anchors=["2.4", "1.5", "0.8—1.2", "600×300", "180 ㎡", "63,000", "12.1%", "9,450",
                  "3.5 m", "46%"],
         next="ls-8-02"),
    dict(seg="ls-8-02", row_title="线型：为什么是曲线", type="S4/S5", chapter=CH8,
         figures=["fig-08-03", "fig-08-01"],
         anchors=["直线", "曲线", "短", "轴", "通", "顺", "绕", "15—20 m", "30%"],
         next="ls-8-03"),
    dict(seg="ls-8-03", row_title="游线：把人带着走一遍", type="S4/S7", chapter=CH8,
         figures=["fig-08-05"],
         anchors=["起承转合", "75 m", "60 ㎡", "70%", "20—30 m", "50—80 m", "37"],
         next="ls-8-04"),
    dict(seg="ls-8-04", row_title="铺装：脚底下的设计", type="S3/S5", chapter=CH8,
         figures=[],
         anchors=["透水砖", "200×100", "4.6 m³", "1.9 m³", "2.7 m³", "伸缩缝", "4—6 m", "防滑"],
         next="ls-8-05"),
    dict(seg="ls-8-05", row_title="踩线：图纸的第二次校订", type="S2/S5", chapter=CH8,
         figures=["fig-08-07", "fig-08-08"],
         anchors=["14.4 m", "20 m", "5.6 m", "28%", "7,560", "10,500", "2,940", "1,920", "CP8"],
         next="ls-9-01"),
    dict(seg="ls-9-01", row_title="坐憩：请人留下的那把尺", type="S1/S3", chapter=CH9,
         figures=["fig-09-02", "fig-09-01"],
         anchors=["450", "400—450", "350—400", "500—600", "7,200", "0 座", "6 座", "背有靠"],
         next="ls-9-02"),
    dict(seg="ls-9-02", row_title="座位账：44 座是怎么算出来的", type="S3/S5", chapter=CH9,
         figures=["fig-09-03", "fig-09-06"],
         anchors=["44 座", "55%", "28", "16", "21.8 ㎡/座", "71%", "20,000 元", "3.8%"],
         next="ls-9-03"),
    dict(seg="ls-9-03", row_title="照明：把人看得清，把景照亮", type="S3/S8", chapter=CH9,
         figures=["fig-09-04", "fig-09-05"],
         anchors=["5—10 lx", "15—20 lx", "3—4 m", "15—25 m", "12 盏", "18.8 m", "3000 K", "3 m"],
         next="ls-9-04"),
    dict(seg="ls-9-04", row_title="标识与服务设施：让人找得到、坐得稳", type="S1/S4", chapter=CH9,
         figures=["fig-09-07"],
         anchors=["导向标识", "说明标识", "警示标识", "科普标识", "50—100 m", "3 个", "1:12", "110 mm"],
         next="ls-9-05"),
    dict(seg="ls-9-05", row_title="小品：装饰与可用的分寸", type="S5/S3", chapter=CH9,
         figures=["fig-09-08"],
         anchors=["七列", "支撑依据", "7,200", "5,600", "1,600", "6 座", "留白", "主小品"],
         next="ls-10-01"),
]

spec = {"batch": "B3", "model": "solapi", "effort": "high", "segments": SEGS}
out = ROOT / "景观设计基础" / "_ls_b3_spec.json"
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
figs = [f for s in SEGS for f in s["figures"]]
print("segments", len(SEGS), "figs", len(figs), "unique", len(set(figs)))
print(sorted(set(figs)))
print("written", out)
