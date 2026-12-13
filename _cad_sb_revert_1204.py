# -*- coding: utf-8 -*-
"""_cad_sb_revert_1204.py — 回滚 cad-12-04 旁白到原稿（用户裁定：不改长度）
用法：python -X utf8 _cad_sb_revert_1204.py [--write]
"""
import re
import sys
from pathlib import Path

P = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\cad-12-04\storyboard.md")
WRITE = "--write" in sys.argv

BACK = [
    ("约四分之三在对账修复；小问题到会审就放大。",
     "约四分之三在对账修复；组装不只拷贝，小问题到会审就放大。"),
    ("学期总账：建模六十、图纸五十、渲染二十五、治理三十、沟通二十、返工十五、学习四十，共二百四十小时。",
     "学期总账：建模深化六十、图纸三档五十、渲染二十五、治理三十、沟通二十、返工十五、学习四十，合计二百四十小时。"),
    ("审计是体检不是审判：十二章变成检查表，精确是尺，组织是索引，深度是分档，治理是账，信息是字段，图像是脸。",
     "审计是体检不是审判：十二章变成检查表，精确是尺，组织是索引，深度是分档，治理是账，链路是血管，信息是字段，图像是脸。"),
]

t = P.read_text(encoding="utf-8-sig")
for cur, orig in BACK:
    assert t.count(cur) == 1, f"命中异常：{cur[:20]}"
    t = t.replace(cur, orig)
narr = t.split("## Narration")[1].split("## Parameters")[0]
sents = re.findall(r"^\d+\.\s*(.+)$", narr, re.M)
print("回滚后：句数", len(sents), "总字符", len("".join(sents)))
assert len(sents) == 52 and len("".join(sents)) == 1474
if WRITE:
    P.write_text(t, encoding="utf-8")
    print("已还原 storyboard.md（1474 字符原稿）")
else:
    print("dry-run")
