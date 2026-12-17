# -*- coding: utf-8 -*-
"""_fix_ls902.py — ls-9-02 三处修：sceneFour idx 全局化（31..41）＋句 42 FINAL CHECK 加校验清单＋删 y=1028 进度线。"""
from pathlib import Path

p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\ls-9-02\code\index.html")
s = p.read_text(encoding="utf-8")

# 1) sceneFour idx 重映射（仅在该函数体内）
a = s.index("function sceneFour(t, idx, local) {")
b = s.index("function drawPeopleSplit(")
f = s[a:b]
pairs = [
    ("if (idx === 8) {", "if (idx === 31) {"),
    ("} else if (idx >= 9 && idx <= 11) {", "} else if (idx >= 32 && idx <= 33) {"),
    ("if (idx === 10) {", "if (idx === 33) {"),
    ("} else if (idx === 12) {", "} else if (idx === 34) {"),
    ("} else if (idx >= 13 && idx <= 15) {", "} else if (idx >= 35 && idx <= 37) {"),
    ("} else if (idx === 16) {", "} else if (idx === 38) {"),
    ("} else if (idx === 17) {", "} else if (idx === 39) {"),
    ("} else if (idx === 18) {", "} else if (idx === 40) {"),
]
for old, new in pairs:
    assert f.count(old) == 1, (old, f.count(old))
    f = f.replace(old, new)

# 2) 句 42（idx 41）FINAL CHECK：加"待校验三项"清单，避免只有 1 个数字的稀疏页
old_else = '''  } else {
    rect(135, 240, 1545, 300, COLORS.paper, COLORS.line, 22, 1.4);
    text("FINAL CHECK", 180, 305, 18, COLORS.muted, 800, "left", "ui-monospace");
    mono("1", 905, 430, 72, COLORS.teal, 850, "center");
    text("项待复核", 905, 490, 25, COLORS.ink2, 650, "center");
  }
}'''
new_else = '''  } else {
    rect(95, 154, 1680, 630, COLORS.paper, COLORS.line, 20, 1.3);
    text("FINAL CHECK", 135, 205, 18, COLORS.muted, 800, "left", "ui-monospace");
    const checks = [
      ["密度", "21.8 ㎡ / 座"],
      ["遮荫", "71%"],
      ["峰值在场", "80 人"]
    ];
    checks.forEach((c, i) => {
      const xx = 135 + i * 545;
      rect(xx, 250, 500, 230, COLORS.card, COLORS.line, 17, 1.2);
      text(c[0], xx + 30, 320, 26, COLORS.ink2, 750);
      mono(c[1], xx + 30, 410, 40, COLORS.teal, 850);
      line(xx + 30, 440, xx + 470, 440, COLORS.line, 1.1);
      text(i === 0 ? "待核" : i === 1 ? "待核" : "已知", xx + 30, 468, 19, COLORS.muted, 650);
    });
    rect(135, 520, 1545, 190, COLORS.tealPale, null, 18);
    mono("1", 205, 655, 64, COLORS.teal, 850);
    text("项校验没做 · 下一步回看", 275, 640, 30, COLORS.ink2, 750);
  }
}'''
assert f.count(old_else) == 1
f = f.replace(old_else, new_else)
s = s[:a] + f + s[b:]

# 3) 删掉 y=1028 进度线（落在字幕带 y>=930）
old_dec = '''  line(110, 1028, 1810, 1028, "#D7E3E0", 2);
  const p = clamp(t / DURATION);
  line(110, 1028, 110 + 1700 * p, 1028, COLORS.teal, 4);
  for (let i = 0; i < 6; i++) {
    const x = 110 + 1700 * (i / 5);
    circle(x, 1028, i === Math.min(5, Math.floor(p * 6)) ? 7 : 4, i === 0 ? COLORS.teal : "#AFC6C1");
  }
'''
assert s.count(old_dec) == 1
s = s.replace(old_dec, "")

p.write_text(s, encoding="utf-8")
print("ls-9-02 patched", len(s))
