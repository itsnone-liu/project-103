# -*- coding: utf-8 -*-
"""_fix_ls801.py — ls-8-01 句 19（idx 18）正文墨迹 1.10% 过稀：drawEquationIntro 加收束条。"""
from pathlib import Path

p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\ls-8-01\code\index.html")
s = p.read_text(encoding="utf-8")
old = """  line(650, 465, 1270, 465, C.line2, 2);
  text("WIDTH", 960, 540, 19, C.muted, 700, "center");
  ctx.restore();"""
new = """  line(650, 465, 1270, 465, C.line2, 2);
  text("WIDTH", 960, 540, 19, C.muted, 700, "center");
  rr(560, 580, 800, 92, 18);
  ctx.fillStyle = C.teal; ctx.fill();
  text("这道 2.4 m，是三个人错身的算术题", 960, 638, 32, C.white, 750, "center");
  ctx.restore();"""
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")
print("ok")
