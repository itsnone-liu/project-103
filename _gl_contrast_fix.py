# -*- coding: utf-8 -*-
"""_gl_contrast_fix.py — 提高 gl-1-01 画面次要文字的对比度（浅青灰纸底上过浅文字）
原则：只改文字色（txt/center/right/small/title 调用与常量 L），不动背景/大色块。
"""
import pathlib
import re

p = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\gl-1-01\code\index.html")
t = p.read_text(encoding="utf-8")

# 常量 L 是次要文字主色，从 #B6CDC7（亮度 200）降到 #7A948F（亮度 145）
t = t.replace('L="#B6CDC7"', 'L="#7A948F"')

repl = {
    "#C5DED5": "#6E8A85",
    "#C5DCD2": "#6E8A85",
    "#C6DAD4": "#6E8A85",
    "#C8DAD3": "#6E8A85",
    "#D0E7E0": "#7A948F",
}
n = 0
lines = t.splitlines(keepends=True)
for i, ln in enumerate(lines):
    if re.search(r"\b(txt|center|right|small|title)\(", ln):
        for a, b in repl.items():
            if a in ln:
                ln = ln.replace(a, b)
                n += 1
        lines[i] = ln
p.write_text("".join(lines), encoding="utf-8")
print("着色替换", n, "处；常量 L 已改")

# 校验：把 L 用作文字的地方不再出现 #B6CDC7
bad = [i + 1 for i, ln in enumerate("".join(lines).splitlines())
       if "#B6CDC7" in ln and re.search(r"\b(txt|center|right|small|title)\(", ln)]
print("残留过浅文字行:", bad)
