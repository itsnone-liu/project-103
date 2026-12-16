# -*- coding: utf-8 -*-
"""_ls_sb_check.py — storyboard 旁白字数/句数检查（与 topic 预算比对）"""
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SEG = "ls-7-03"
sb = (ROOT / "runs" / SEG / "storyboard.md").read_text(encoding="utf-8")
nar = sb.split("## Narration")[1].split("## Parameters")[0]
lines = [l.strip() for l in nar.splitlines() if re.match(r"^\d+\.\s", l.strip())]
texts = [re.sub(r"^\d+\.\s*", "", l) for l in lines]
chars = sum(len(x) for x in texts)
print(f"句数={len(texts)} 字数(标点计)={chars}")
lens = sorted(((len(x), i + 1) for i, x in enumerate(texts)), reverse=True)[:6]
print("最长 6 句:", lens)
print("最短 3 句:", sorted((len(x), i + 1) for i, x in enumerate(texts))[:3])
ban = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围", "视觉冲击力",
       "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]
print("禁语命中:", [w for w in ban if any(w in x for x in texts)] or "无")
