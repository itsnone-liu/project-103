# -*- coding: utf-8 -*-
"""_gl_tune_narration.py — 把 gl-1-01 旁白补到 1420—1580 字区间并校验句长/禁语"""
import pathlib
import re

p = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\gl-1-01\_narration.txt")
t = p.read_text(encoding="utf-8")
rep = {
    "教材把它放在第一章的第一页，图号是一杠一。": "教材把它放在第一章的第一页，图号是一杠一，标题很小。",
    "这个“先想、再做”，就是设计最早的样子。": "这个“先想、再做”，就是设计最早的样子，也是全课的起点。",
    "说法这么多，它们的共同点其实只有一条：事前有安排。": "说法这么多，它们的共同点其实只有一条：事前有安排，事后有交代。",
    "抓住两个字：改变。": "抓住两个字：改变；没有改变，就没有设计。",
    "那动物的造物，算不算设计？教材的答案很干脆：不算。": "那动物的造物，算不算设计？教材的答案很干脆：不算，也不算创造。",
    "更关键的是尺度，这是第二条界线，也是马克思的重点。": "更关键的是尺度，这是第二条界线，也是马克思那段话的重点。",
    "还有第三条界线，比尺度更狠，说的是观念。": "还有第三条界线，比尺度更狠，说的是观念，也就是先想后做。",
    "所以设计有两个关键词：观念在先，目的在内。": "所以设计有两个关键词：观念在先，目的在内，缺一个都不算设计。",
    "从一块石斧到一座城市，走的其实都是同一条路。": "从一块石斧到一座城市，走的其实都是同一条路，只是尺度不同。",
}
for a, b in rep.items():
    assert a in t, a[:12]
    t = t.replace(a, b)
p.write_text(t, encoding="utf-8")

lines = [l for l in t.splitlines() if l.strip()]
texts = [re.sub(r"^\d+\.\s*", "", l) for l in lines]
print("句数", len(texts), "字符", sum(len(x) for x in texts),
      "超34", [(i + 1, len(x)) for i, x in enumerate(texts) if len(x) > 34])
for w in ("综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "视觉冲击力", "考研", "入职"):
    if any(w in x for x in texts):
        print("禁语命中", w)
