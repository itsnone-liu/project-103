# -*- coding: utf-8 -*-
"""gc-6-03 重制：删掉页面自绘的“教材图 6-4”占位卡（真图由叠图层注入）。"""
import io

P = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\gc-6-03\code\index.html"
s = io.open(P, encoding="utf-8").read()

old = """      const a=ease((p-.45)/.45);ctx.save();ctx.globalAlpha=a;
      rr(1580,230,270,430,16,C.paper,"#AABDB8",3);
      txt("教材图 6-4",1715,270,25,C.ink,750,"center",240);
      for(let r=0;r<3;r++){
        ratioBar(1610,330+r*82,210,48,r===0?1:r===1?1/3:1/3,EXP.yellow,EXP.purple,"","");
      }
      txt("来源对证",1715,610,20,C.muted,600,"center");
      ctx.restore();
"""
assert s.count(old) == 1
s = s.replace(old, "")
io.open(P, "w", encoding="utf-8").write(s)
print("placeholder card removed; 教材图 left:", s.count("教材图 6-4"))