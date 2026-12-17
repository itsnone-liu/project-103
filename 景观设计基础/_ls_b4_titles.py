# -*- coding: utf-8 -*-
"""_ls_b4_titles.py — 列出 index.html 里 titles 数组（54 条）与 topic 句号并排，查标题对齐。"""
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
seg = sys.argv[1]
t = (ROOT / "runs" / seg / "code" / "index.html").read_text(encoding="utf-8")
m = re.search(r"const titles\s*=\s*\[(.*?)\];", t, re.S)
items = re.findall(r'"([^"]*)"|\'([^\']*)\'', m.group(1))
items = [a or b for a, b in items]
print("titles count:", len(items))
topic = (ROOT / "runs" / seg / f"topic-{seg}.md").read_text(encoding="utf-8")
S = {int(mm.group(1)): mm.group(2).strip() for mm in re.finditer(r"^(\d{1,2})\.\s+(.+)$", topic, re.M)}
for i, x in enumerate(items):
    s = S.get(i + 1, "")
    print(f"{i + 1:>2} title={x} || 句={s[:46]}")
