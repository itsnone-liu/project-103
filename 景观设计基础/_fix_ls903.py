# -*- coding: utf-8 -*-
"""_fix_ls903.py — ls-9-03 三处修：
1) sectionTransition 的 exit 在 local>6.8 s 就把 alpha 归零 → 每节后 40—60 s 全白；改硬切（只留 0.35 s 淡入）。
2) drawBottomDecor 里 y=930 刻度与 y=970 微光横线落在字幕带 → 删。
3) drawCostPanel/drawPowerPanel 声明 h=150 但内部画到 y+430 → 溢出到画面底部；改紧凑版（h=172，落 y=726..898）。
"""
from pathlib import Path

p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\ls-9-03\code\index.html")
s = p.read_text(encoding="utf-8")

# --- 1) sectionTransition
old = '''  function sectionTransition(section, t, drawFn) {
    const boundaries = [0, 33.057, 105.031, 171.772, 230.324, 275.68];
    const local = t - boundaries[section];
    const enter = ease(clamp(local / 0.8));
    const exit = 1 - ease(clamp((local - 6.0) / 0.8));'''
new = '''  function sectionTransition(section, t, drawFn) {
    const boundaries = [0, 33.057, 105.031, 171.772, 230.324, 275.68, duration];
    const local = t - boundaries[section];
    const enter = ease(clamp(local / 0.35));
    const exit = 1;'''
assert s.count(old) == 1
s = s.replace(old, new)

# --- 2) drawBottomDecor
old = '''  function drawBottomDecor(t) {
    line(72, 884, 1848, 884, "#D7E3E0", 1.5);
    for (let i = 0; i < 42; i++) {
      const x = 72 + i * 42.5;
      const h = 7 + (i % 5) * 2;
      line(x, 930, x, 930 + h, "#D6E2DF", 2);
    }
    const shimmer = 0.12 * (0.5 + 0.5 * Math.sin(t * 0.7));
    ctx.save();
    ctx.globalAlpha = shimmer;
    line(72, 970, 1848, 970, "#0E7C6B", 2);
    ctx.restore();
  }'''
new = '''  function drawBottomDecor(t) {
    line(72, 884, 1848, 884, "#D7E3E0", 1.5);
  }'''
assert s.count(old) == 1
s = s.replace(old, new)

# --- 3a) drawCostPanel 紧凑版
old = '''  function drawCostPanel(x, y, w, h, alpha = 1) {
    ctx.save();
    ctx.globalAlpha = alpha;
    roundedRect(x, y, w, h, 14, "#FFFFFF", "#D3E0DD", 1.5);
    text("这笔账", x + 30, y + 42, 28, "#20312f", 700);
    line(x + 30, y + 66, x + w - 30, y + 66, "#D7E3E0", 1.5);

    const rows = [
      ["灯具 + 基础 + 电缆", "12 × 3,000", "36,000 元"],
      ["电缆", "115 m × 40 元", "4,600 元"],
      ["合计", "—", "40,600 元"]
    ];
    rows.forEach((r, i) => {
      const yy = y + 112 + i * 80;
      label(r[0], x + 32, yy, 21, i === 2 ? "#20312f" : "#607874", "left", i === 2 ? 700 : 500);
      text(r[1], x + 350, yy, 23, "#607874", 500);
      text(r[2], x + w - 32, yy, 26, i === 2 ? "#0E7C6B" : "#20312f", i === 2 ? 800 : 650, "right");
      if (i < 2) line(x + 30, yy + 30, x + w - 30, yy + 30, "#E4ECEA", 1);
    });
    roundedRect(x + 30, y + 358, w - 60, 72, 10, "#EEF4F2");
    text("40,600 元", x + 58, y + 394, 30, "#0E7C6B", 800);
    text("占 52 万的 7.8%", x + w - 58, y + 394, 23, "#20312f", 700, "right");
    ctx.restore();
  }'''
new = '''  function drawCostPanel(x, y, w, h, alpha = 1) {
    ctx.save();
    ctx.globalAlpha = alpha;
    roundedRect(x, y, w, h, 14, "#FFFFFF", "#D3E0DD", 1.5);
    text("这笔账", x + 26, y + 32, 22, "#20312f", 700);
    label("建设投资", x + w - 26, y + 31, 17, "#607874", "right", 600);
    line(x + 24, y + 46, x + w - 24, y + 46, "#D7E3E0", 1.2);
    label("灯具 + 基础 + 电缆  12 × 3,000", x + 26, y + 76, 18, "#607874");
    text("36,000 元", x + w - 26, y + 77, 20, "#20312f", 700, "right");
    label("电缆  115 m × 40 元", x + 26, y + 106, 18, "#607874");
    text("4,600 元", x + w - 26, y + 107, 20, "#20312f", 700, "right");
    roundedRect(x + 24, y + 122, w - 48, 38, 9, "#EEF4F2");
    text("合计 40,600 元", x + 42, y + 149, 22, "#0E7C6B", 800);
    text("占 52 万的 7.8%", x + w - 42, y + 148, 18, "#20312f", 700, "right");
    ctx.restore();
  }'''
assert s.count(old) == 1
s = s.replace(old, new)

# --- 3b) drawPowerPanel 紧凑版
old = '''  function drawPowerPanel(x, y, w, h, alpha = 1) {
    ctx.save();
    ctx.globalAlpha = alpha;
    roundedRect(x, y, w, h, 14, "#20312f");
    text("电费", x + 30, y + 42, 28, "#FFFFFF", 700);
    label("运行账", x + w - 30, y + 42, 19, "#A8BCB7", "right", 600);

    text("20 W × 12 盏 × 5 h", x + 34, y + 106, 24, "#DCE8E5", 600);
    text("1.2 kWh / 晚", x + 34, y + 158, 34, "#7DD4C3", 800);
    line(x + 32, y + 192, x + w - 32, y + 192, "#3C534F", 1.5);

    text("438 kWh / 年", x + 34, y + 240, 25, "#DCE8E5", 600);
    text("约 263 元", x + 34, y + 294, 38, "#FFFFFF", 800);
    text("22 元 / 盏·年", x + w - 34, y + 294, 31, "#7DD4C3", 800, "right");

    roundedRect(x + 32, y + 350, w - 64, 84, 10, "#263A37");
    text("喷泉泵 1,080 元 / 年", x + 58, y + 382, 21, "#C5D3D0", 600);
    text("照明便宜 4 倍", x + 58, y + 416, 25, "#FFFFFF", 700);
    ctx.restore();
  }'''
new = '''  function drawPowerPanel(x, y, w, h, alpha = 1) {
    ctx.save();
    ctx.globalAlpha = alpha;
    roundedRect(x, y, w, h, 14, "#20312f");
    text("电费", x + 26, y + 32, 22, "#FFFFFF", 700);
    label("运行账", x + w - 26, y + 31, 17, "#A8BCB7", "right", 600);
    text("20 W × 12 盏 × 5 h", x + 30, y + 76, 21, "#DCE8E5", 600);
    text("→", x + 330, y + 76, 21, "#7DD4C3", 600);
    text("1.2 kWh / 晚", x + 380, y + 76, 26, "#7DD4C3", 800);
    line(x + 26, y + 96, x + w - 26, y + 96, "#3C534F", 1.2);
    text("438 kWh / 年", x + 30, y + 130, 20, "#DCE8E5", 600);
    text("约 263 元", x + 250, y + 131, 24, "#FFFFFF", 800);
    text("22 元 / 盏·年", x + 470, y + 130, 21, "#7DD4C3", 800);
    label("喷泉泵 1,080 元 / 年 · 照明便宜 4 倍", x + w - 26, y + 130, 16, "#A8BCB7", "right", 600);
    ctx.restore();
  }'''
assert s.count(old) == 1
s = s.replace(old, new)

# --- 3c) 调用处：h 150 → 172，y 742 → 726
old = '''    if (idx >= 25) {
      const alpha = ease((t - narrStarts[25]) / 0.8);
      drawCostPanel(90, 742, 770, 150, alpha);
    }
    if (idx >= 27) {
      const alpha = ease((t - narrStarts[27]) / 0.8);
      drawPowerPanel(910, 742, 910, 150, alpha);
    }'''
new = '''    if (idx >= 25) {
      const alpha = ease((t - narrStarts[25]) / 0.8);
      drawCostPanel(90, 726, 770, 172, alpha);
    }
    if (idx >= 27) {
      const alpha = ease((t - narrStarts[27]) / 0.8);
      drawPowerPanel(910, 726, 910, 172, alpha);
    }'''
assert s.count(old) == 1
s = s.replace(old, new)

p.write_text(s, encoding="utf-8")
print("ls-9-03 patched", len(s))
