# -*- coding: utf-8 -*-
"""一次性修码 3：ls-5-01 sceneSix 首屏太稀（0.89%）→ 卡片加高加字，后续块下移让位。"""
from pathlib import Path

p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\ls-5-01\code\index.html")
s = p.read_text(encoding="utf-8")

old_head = '''    const a = smooth(276.757, 278.4, t);
    ctx.save(); ctx.globalAlpha = a;
    rr(120, 185, 1680, 155, 22, C.white, C.line2, 2);
    const cards = [
      { x: 165, t: "识记考点", s: "三句口诀 / 三件套", c: C.teal },
      { x: 720, t: "教学假设", s: "三角地数字", c: C.ink2 },
      { x: 1275, t: "须核验", s: "规范 / 实测", c: C.ink2 }
    ];
    cards.forEach(it => {
      rr(it.x, 220, 420, 88, 16, C.card, null);
      text(it.t, it.x + 24, 248, 24, it.c, "left", 750);
      text(it.s, it.x + 24, 286, 18, C.pale, "left", 500);
    });
    ctx.restore();'''

new_head = '''    const a = smooth(274.6, 276.2, t);
    ctx.save(); ctx.globalAlpha = a;
    rr(120, 170, 1680, 280, 22, C.white, C.line2, 2);
    const cards = [
      { x: 160, t: "识记考点", s: "三句口诀 / 三件套", d: "考试要能默写的那几句", c: C.teal },
      { x: 720, t: "教学假设", s: "三角地数字", d: "课堂演示用，不当结论", c: C.ink2 },
      { x: 1280, t: "须核验", s: "规范 / 实测", d: "做题以外，以规范和实测为准", c: C.ink2 }
    ];
    cards.forEach((it, i) => {
      rr(it.x, 200, 420, 220, 16, C.card, null);
      circle(it.x + 46, 252, 24, C.white, it.c, 2);
      text(String(i + 1), it.x + 46, 260, 22, it.c, "center", 800);
      text(it.t, it.x + 86, 262, 27, it.c, "left", 750);
      text(it.s, it.x + 30, 330, 23, C.ink, "left", 650);
      text(it.d, it.x + 30, 378, 18, C.ink2, "left", 500);
    });
    ctx.restore();'''

assert s.count(old_head) == 1
s = s.replace(old_head, new_head)

# 后续块整体下移，给加高的卡片让位（下面 3 处 y 坐标）
moves = [
    ('rr(120, 380, 1680, 120, 22, C.card, C.line2, 1.5);', 'rr(120, 478, 1680, 108, 22, C.card, C.line2, 1.5);'),
    ('text("三角地这组数字是教学假设", 230, 440, 28, C.ink2, "left", 700);', 'text("三角地这组数字是教学假设", 200, 543, 28, C.ink2, "left", 700);'),
    ('text("等高距与坡度口径：考试以指定教材为准", 980, 440, 24, C.ink2, "left", 600);', 'text("等高距与坡度口径：考试以指定教材为准", 900, 543, 24, C.ink2, "left", 600);'),
    ('rr(1170, 380, 630, 120, 22, C.tealPale, C.teal, 1.5);', 'rr(1250, 478, 550, 108, 22, C.tealPale, C.teal, 1.5);'),
    ('text("实务以规范和实测为准", 1485, 440, 29, C.teal, "center", 750);', 'text("实务以规范和实测为准", 1525, 543, 28, C.teal, "center", 750);'),
    ('rr(120, 545, 1680, 185, 24, C.white, C.teal, 2.5);', 'rr(120, 610, 1680, 165, 24, C.white, C.teal, 2.5);'),
    ('text("今天就能做", 170, 590, 27, C.teal, "left", 750);', 'text("今天就能做", 170, 652, 27, C.teal, "left", 750);'),
    ('circle(s.x, 665, 29, C.tealPale, C.teal, 1.5);', 'circle(s.x, 715, 29, C.tealPale, C.teal, 1.5);'),
    ('text(s.n, s.x, 665, 18, C.teal, "center", 750);', 'text(s.n, s.x, 715, 18, C.teal, "center", 750);'),
    ('text(s.t, s.x, 705, 20, C.ink2, "center", 650);', 'text(s.t, s.x, 754, 20, C.ink2, "center", 650);'),
    ('arrow(s.x + 100, 665, steps[i+1].x - 48, 665, C.teal, 3, 11);', 'arrow(s.x + 100, 715, steps[i+1].x - 48, 715, C.teal, 3, 11);'),
]
for a, b in moves:
    n = s.count(a)
    print(f"  {a[:52]!r} ×{n}")
    assert n == 1, (a, n)
    s = s.replace(a, b)

p.write_text(s, encoding="utf-8")
print("ls-5-01 sceneSix rewritten")
