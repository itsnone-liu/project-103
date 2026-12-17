# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\ls-8-05\code\index.html")
s = p.read_text(encoding="utf-8")
old = """    if(idx>=49){
      const p=smooth((t-starts[49])/1.3);
      ctx.save();ctx.globalAlpha=p;
      rr(515,780,850,80,20,C.ink,null);
      txt("图纸层级  =  设计层级",940,832,31,C.white,780,"center");
      ctx.restore();
    }"""
new = """    if(idx>=49){
      const p=smooth((t-starts[49])/1.3);
      ctx.save();ctx.globalAlpha=p;
      rr(64,140,1850,650,28,C.white,"rgba(30,73,66,.12)",1.5);
      chip("层级",96,126,C.card,C.ink2,128);
      txt("图纸层级",430,330,58,C.ink,800);
      txt("=",860,330,58,C.teal,800,"center");
      txt("设计层级",1150,330,58,C.ink,800);
      const lv=[["骨架","主次园路 · 环线"],["节点","五个节点一串"],["设施","灯 12 · 坐凳 44 · 坡道"]];
      lv.forEach((L,i)=>{
        const x=400+i*380;
        rr(x,420,330,140,20,C.ink,null);
        txt(L[0],x+165,478,32,C.tealPale,800,"center");
        txt(L[1],x+165,526,19,C.white,550,"center");
      });
      rr(360,640,1200,104,24,C.teal,null);
      txt("图纸层级 = 设计层级",960,710,40,C.white,800,"center");
      ctx.restore();
    }"""
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")
print("ok")
