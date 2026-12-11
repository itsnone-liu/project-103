# _find_figtime_203c.py — figureWindow 值与 evidence(t) 调用的分支条件
import re
from pathlib import Path

html = Path("runs/cad-2-03/code/index.html").read_text(encoding="utf-8-sig")
for m in re.finditer(r"figureWindow\s*=\s*\[[^\]]+\]", html):
    print("win:", m.group(0))
for m in re.finditer(r".{200}evidence\(t\)", html, re.S):
    print("ctx:", m.group(0).replace("\n", " "))
