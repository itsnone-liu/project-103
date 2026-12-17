# -*- coding: utf-8 -*-
"""_fix_ls701.py — ls-7-01：drawScene 传 1-based 场景号（原传 0-based idx → 第 1 句全空、全段画面晚一句）；case 19 分隔页加字幕与边框避免过稀。"""
from pathlib import Path

p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\ls-7-01\code\index.html")
s = p.read_text(encoding="utf-8")

old = """  drawBase(idx,t);
  drawScene(idx,p,t);
  if(t>=DURATION){
    ctx.fillStyle=C.paper;ctx.fillRect(0,0,W,H);
    drawBase(53,t);
    drawScene(53,1,t);
  }"""
new = """  drawBase(idx,t);
  drawScene(idx+1,p,t);
  if(t>=DURATION){
    ctx.fillStyle=C.paper;ctx.fillRect(0,0,W,H);
    drawBase(53,t);
    drawScene(54,1,t);
  }"""
assert s.count(old) == 1
s = s.replace(old, new)

old = """    case 19:{
      txt("先分型",960,400,62,C.teal,700,"center");
      line(570,500,1350,500,C.teal,5);
      break;
    }"""
new = """    case 19:{
      rr(520,255,880,330,28,C.card,C.teal,2);
      txt("先分型",960,400,62,C.teal,700,"center");
      line(570,500,1350,500,C.teal,5);
      txt("静水 · 动水 · 落水",960,545,36,C.ink2,600,"center");
      break;
    }"""
assert s.count(old) == 1
s = s.replace(old, new)

p.write_text(s, encoding="utf-8")
print("ls-7-01 patched")
