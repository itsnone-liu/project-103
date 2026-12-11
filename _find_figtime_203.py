# _find_figtime_203.py — 定位 cad-2-03 教材图 2-6 的绘制时间门
import re
from pathlib import Path

html = Path("runs/cad-2-03/code/index.html").read_text(encoding="utf-8-sig")
i = html.find("教材图 2-6", 15000)  # tag 调用处（第二个出现点）
seg = html[max(0, i - 2500): i + 200]
# 找区间条件（t>=X && t<Y 形态）与 clamp 调用
for m in re.finditer(r"t[<>=!]=?\s*\d+(?:\.\d+)?|\d+(?:\.\d+)?\s*[<>=!]=?\s*t|clamp\(t,\s*[\d.]+,\s*[\d.]+\)", seg):
    print("|", m.group(0))
# 也找函数名
for m in re.finditer(r"function\s+(\w+)\s*\(", seg):
    print("fn:", m.group(1))
print("---tag 行上下文---")
print(seg[-300:].replace("\n", " "))
