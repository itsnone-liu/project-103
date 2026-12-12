# -*- coding: utf-8 -*-
"""_fix_1201_pack.py — cad-12-01 pack() 去窗口化：删标题条横线＋三红点，改为纸箱封条与提手"""
from pathlib import Path

p = Path("runs/cad-12-01/code/index.html")
s = p.read_text(encoding="utf-8")

old = """  ln(x+8,y+coverH-5,x+w-8,y+coverH-5,'#B4CEC3',1);
  box(x+w*.41,y+coverH*.39,w*.18,Math.min(10,coverH*.29),C.sheet,C.line,4);
  for(let i=0;i<dots;i++)circ(x+w-16-i*(w<180?10:15),y+Math.min(16,coverH*.5),w<180?3:4,C.red);"""
new = """  // 纸箱提手（两枚短竖笔＋一道弧）——刻意不用窗口标题条与交通灯圆点
  g.save();g.beginPath();g.arc(x+w/2,y+coverH*.34,Math.min(26,w*.11),Math.PI,0,false);
  g.lineWidth=2.2;g.strokeStyle=C.green;g.stroke();g.restore();
  // 封条：一段斜贴的胶带，长度随 dots 递增
  const tapeW=Math.min(w*.44,26+dots*11);
  g.save();g.translate(x+w*.5,y+coverH*.72);g.rotate(-0.16);
  box(-tapeW/2,-5,tapeW,10,'#E8EFE6',C.line,2);
  g.restore();"""
assert old in s, "pack 片段未命中"
s = s.replace(old, new)
p.write_text(s, encoding="utf-8")
print("已改 pack()")
