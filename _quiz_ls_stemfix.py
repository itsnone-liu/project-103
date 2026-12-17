# -*- coding: utf-8 -*-
"""_quiz_ls_stemfix.py — 把 3 条过于宽泛的题干改写为具体问句（不改选项/答案）。"""
import json
from pathlib import Path

D = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\_quiz_ls")
FIX = {
    "ls-6-05": "口播说行道树列植的株距按什么定，举了哪两个例子？",
    "ls-7-01": "口播说落水在动静、声音、耗水三方面各是什么特点？",
    "ls-7-05": "三角地雨水花园示范账里，来水、蓄水、溢流三处数字怎么分？",
}
for seg, stem in FIX.items():
    p = D / f"{seg}.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    old = d["stem"]
    d["stem"] = stem
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(seg, "|", old, "→", stem)
