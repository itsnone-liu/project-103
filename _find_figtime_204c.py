# _find_figtime_204c.py — passWindows 定义 + 教材图面板的调用分支
import re
from pathlib import Path

html = Path("runs/cad-2-04/code/index.html").read_text(encoding="utf-8-sig")
i = html.find("const passWindows=[")
print(html[i:i + 400].replace("\n", " "))
# 谁调用了含教材图 2-7 的函数：向上找函数名
j = 21735
k = html.rfind("function", 0, j)
print("---函数头---")
print(html[k:k + 120].replace("\n", " "))
# 调用该函数处
fname = re.match(r"function\s+(\w+)", html[k:k + 60]).group(1)
for m in re.finditer(r".{130}\b" + fname + r"\(t", html, re.S):
    print("call:", m.group(0).replace("\n", " "))
