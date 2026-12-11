# _find_figtime_204.py — 定位 cad-2-04 教材图 2-7 的锁句窗
import re
from pathlib import Path

html = Path("runs/cad-2-04/code/index.html").read_text(encoding="utf-8-sig")
i = html.find("教材图 2-7")
print("tag 命中 @", i)
for m in re.finditer(r".{260}教材图 2-7", html, re.S):
    print("ctx:", m.group(0).replace("\n", " "))
