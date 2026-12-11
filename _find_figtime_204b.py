# _find_figtime_204b.py — 找 cad-2-04 教材图绘制的时间门（锁定句窗）
import re
from pathlib import Path

html = Path("runs/cad-2-04/code/index.html").read_text(encoding="utf-8-sig")
# 围绕 21735 向上取 3000 字符找条件
seg = html[max(0, 21735 - 3000): 21735]
for m in re.finditer(r"t[<>=!]=?\s*[\d.]+|[\d.]+\s*[<>=!]=?\s*t|start\(\d+\)|end\(\d+\)|Window\s*=\s*[^\n]{0,80}|[Ss]\d+\s*\(|scene\s*\(|sec\(\d+[^)]{0,30}\)", seg):
    print("|", m.group(0)[:80])
# 也找全局 section/sentence 映射
for m in re.finditer(r"(const|let)\s+(\w*[Ww]indow\w*|\w*fig\w*)\s*=\s*[^\n]{0,90}", html):
    print("def:", m.group(0)[:110])
