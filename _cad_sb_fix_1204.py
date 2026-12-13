# -*- coding: utf-8 -*-
"""_cad_sb_fix_1204.py — cad-12-04 旁白收口（1484→~1450 总字符），保句数 52／不动 Parameters/Math-check
用法：python -X utf8 _cad_sb_fix_1204.py [--write]
"""
import re
import sys
from pathlib import Path

P = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\cad-12-04\storyboard.md")
WRITE = "--write" in sys.argv

REPL = [
    ("约四分之三在对账修复；组装不只拷贝，小问题到会审就放大。",
     "约四分之三在对账修复；小问题到会审就放大。"),
    ("学期总账：建模深化六十、图纸三档五十、渲染二十五、治理三十、沟通二十、返工十五、学习四十，合计二百四十小时。",
     "学期总账：建模六十、图纸五十、渲染二十五、治理三十、沟通二十、返工十五、学习四十，共二百四十小时。"),
    ("审计是体检不是审判：十二章变成检查表，精确是尺，组织是索引，深度是分档，治理是账，链路是血管，信息是字段，图像是脸。",
     "审计是体检不是审判：十二章变成检查表，精确是尺，组织是索引，深度是分档，治理是账，信息是字段，图像是脸。"),
]

t = P.read_text(encoding="utf-8-sig")
narr = t.split("## Narration")[1].split("## Parameters")[0]
before = re.findall(r"^\d+\.\s*(.+)$", narr, re.M)
print("原：句数", len(before), "总字符", len("".join(before)), "最长句", max(len(s) for s in before))

new = t
for old, rep in REPL:
    assert new.count(old) == 1, f"命中数异常：{old[:20]}"
    new = new.replace(old, rep)
narr2 = new.split("## Narration")[1].split("## Parameters")[0]
after = re.findall(r"^\d+\.\s*(.+)$", narr2, re.M)
print("新：句数", len(after), "总字符", len("".join(after)), "最长句", max(len(s) for s in after))
assert len(after) == len(before) == 52
assert 1445 <= len("".join(after)) <= 1475

if WRITE:
    P.write_text(new, encoding="utf-8")
    print("已写入 storyboard.md")
else:
    print("（dry-run，未写入；加 --write 落盘）")
