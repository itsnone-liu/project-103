# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\ls-9-03\code\index.html")
s = p.read_text(encoding="utf-8")
old = '''  function drawBottomDecor(t) {
    line(72, 884, 1848, 884, "#D7E3E0", 1.5);
  }'''
new = '''  function drawBottomDecor(t) {
    // 字幕带（y>=930）与底部账目面板区（726—898）留空：原 884 横线与面板相交，去掉
  }'''
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")
print("ok")
