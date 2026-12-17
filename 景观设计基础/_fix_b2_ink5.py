# -*- coding: utf-8 -*-
"""一次性修码 4：ls-4-03 thin 条带溢出（雨水花园标在 y=1037）、ls-6-04 左脊竖条贯到底（x 0—22, y 930+）。"""
from pathlib import Path

R = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs")

# ---- ls-4-03：drawSitePlan 增加 thin 模式（h<250 时省略下溢的雨水花园块与标签）----
p = R / "ls-4-03" / "code" / "index.html"
s = p.read_text(encoding="utf-8")
old = '''    roundedRect(ax + 50, ay + 170, 130, 100, 12, gardenPulse ? "#D7EEE8" : "#E4F0EC", C.teal, 3);
    for (let i = 0; i < 5; i++) {
      circle(ax + 78 + i * 22, ay + 202 + (i % 2) * 28, 9, C.leaf2);
      circle(ax + 88 + i * 19, ay + 248 - (i % 2) * 20, 6, C.teal3);
    }

    circle(ax + 110, ay + 102, 18, C.card2, C.ink3, 2);
    circle(ax + 110, ay + 102, 7, C.white, C.ink3, 1.5);

    text("三角地", ax - 10, ay + 42, 27, C.ink2, 700);
    text("雨水花园", ax + 43, ay + 305, 20, C.teal, 700);'''
new = '''    // 2026-12-18 B2：h<250 的"细条带"版本（scene1 的 y=665/165 那条）不画雨水花园块与标签，
    // 否则它们按大图坐标落到 y=1002/1037（字幕带内）。
    const thin = h < 250;
    if (!thin) {
      roundedRect(ax + 50, ay + 170, 130, 100, 12, gardenPulse ? "#D7EEE8" : "#E4F0EC", C.teal, 3);
      for (let i = 0; i < 5; i++) {
        circle(ax + 78 + i * 22, ay + 202 + (i % 2) * 28, 9, C.leaf2);
        circle(ax + 88 + i * 19, ay + 248 - (i % 2) * 20, 6, C.teal3);
      }
    }

    circle(ax + 110, ay + 102, 18, C.card2, C.ink3, 2);
    circle(ax + 110, ay + 102, 7, C.white, C.ink3, 1.5);

    text("三角地", ax - 10, ay + 42, 27, C.ink2, 700);
    if (!thin) text("雨水花园", ax + 43, ay + 305, 20, C.teal, 700);'''
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")

# ---- ls-6-04：drawPaper 的左脊两条竖条不伸进字幕带 ----
p = R / "ls-6-04" / "code" / "index.html"
s = p.read_text(encoding="utf-8")
old = '''    ctx.fillStyle = C.teal;
    ctx.fillRect(0, 0, 18, H);
    ctx.fillStyle = C.ink;
    ctx.fillRect(18, 0, 4, H);'''
new = '''    ctx.fillStyle = C.teal;
    ctx.fillRect(0, 0, 18, 930);
    ctx.fillStyle = C.ink;
    ctx.fillRect(18, 0, 4, 930);'''
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")
print("ok")
