# -*- coding: utf-8 -*-
"""_ine_fix_sb_narr.py — 用已校准口播稿替换 storyboard 的 Narration 段（54 句）"""
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
topic = (ROOT / "runs" / "ine-3-02" / "topic-ine-3-02.md").read_text(encoding="utf-8")
i = topic.find("## 口播稿")
sents = [l.split(". ", 1)[1].strip() for l in topic[i:].splitlines() if re.match(r"^\d+\. ", l)]
assert len(sents) == 54

sb_path = ROOT / "runs" / "ine-3-02" / "storyboard.md"
sb = sb_path.read_text(encoding="utf-8")
m = re.search(r"(## Narration\n)(.*?)(\n## )", sb, re.S)
assert m, "no Narration section"
new = "\n".join(f"{k}. {s}" for k, s in enumerate(sents, 1))
sb2 = sb[:m.start(2)] + new + "\n" + sb[m.end(2):]
sb_path.write_text(sb2, encoding="utf-8")
print("patched narration; chars", sum(len(s) for s in sents))
