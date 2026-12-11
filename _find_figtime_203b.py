# _find_figtime_203b.py — 向上追 evidence() 的调用点与时间参数
import re
from pathlib import Path

html = Path("runs/cad-2-03/code/index.html").read_text(encoding="utf-8-sig")
# evidence( 的所有调用（带参数）
for m in re.finditer(r"evidence\([^)]{0,120}\)", html):
    print("call:", m.group(0)[:130].replace("\n", " "))
# evidence 函数定义体
i = html.find("function evidence")
if i >= 0:
    print("---def---")
    print(html[i:i + 700].replace("\n", " "))
