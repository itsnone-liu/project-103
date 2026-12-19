# -*- coding: utf-8 -*-
"""_zt_topic_check.py — zt topic 校验：54 句／字数窗／禁语／对证图存在／节区间。"""
import io
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FIG = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\专业制图\_figures\png")
BAN = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围", "视觉冲击力",
       "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]

segs = sys.argv[1:] or ["zt-00"]
for seg in segs:
    p = ROOT / "runs" / seg / f"topic-{seg}.md"
    t = io.open(p, encoding="utf-8").read()
    ti = t.find("## 口播稿")
    lines = [l.strip() for l in t[ti:].splitlines() if re.match(r"^\s*\d+\.\s", l)]
    nums = [int(re.match(r"^\s*(\d+)\.", l).group(1)) for l in lines]
    sents = [re.sub(r"^\s*\d+\.\s*", "", l).strip() for l in lines]
    chars = sum(len(s) for s in sents)
    ok_num = nums == list(range(1, 55))
    bans = [b for b in BAN for s in sents if b in s]
    figs = sorted(set(re.findall(r"fig-\d\d-\d\d", t)))
    fig_missing = [f for f in figs if not (FIG / f"{f}.png").exists()]
    # 节区间
    counts = []
    for l in t.splitlines():
        if not l.startswith("|"):
            continue
        cells = [c.strip() for c in l.strip("|").split("|")]
        if len(cells) < 5:
            continue
        m = re.match(r"^(\d+)\s*[—\-–]\s*(\d+)$", cells[1])
        if m and int(m.group(1)) == (sum(counts) + 1):
            counts.append(int(m.group(2)) - int(m.group(1)) + 1)
    est = chars / 4.82
    print(f"{seg}: 句数={len(nums)} 顺序={'OK' if ok_num else 'BAD'} 字数={chars} "
          f"(窗 1440-1470, 预估 {est:.0f}s) 禁语={bans or '零'} 节区间={counts if sum(counts)==54 else 'BAD'} "
          f"figs={figs or '无'} fig缺={fig_missing or '无'}")
