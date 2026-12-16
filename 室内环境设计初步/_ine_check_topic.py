# -*- coding: utf-8 -*-
"""_ine_check_topic.py — 批产 topic 稿门禁：54 句、字数 1,420—1,470、禁语 0、对证位/六节表齐。"""
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
BANNED = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围",
          "视觉冲击力", "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]
SOFT = ["3ds Max", "3dsMax", "SketchUp", "AutoCAD", "Photoshop", "CAD", "酷家乐", "Enscape", "V-Ray", "Lumion"]


def check(p: Path):
    t = p.read_text(encoding="utf-8")
    i = t.find("## 口播稿")
    errs = []
    if i < 0:
        return [f"{p.name}: 缺口播稿节"], None
    lines = [l.strip() for l in t[i:].splitlines() if re.match(r"^\s*\d+\.\s", l)]
    nums = [int(re.match(r"^\s*(\d+)\.", l).group(1)) for l in lines]
    if nums != list(range(1, 55)):
        errs.append(f"{p.name}: 句号不是 1—54（{len(nums)} 句，缺/重 {sorted(set(range(1,55))-set(nums))[:5]}）")
    sents = [re.sub(r"^\s*\d+\.\s*", "", l).strip() for l in lines]
    chars = sum(len(s) for s in sents)
    if not (1420 <= chars <= 1470):
        errs.append(f"{p.name}: 字数 {chars} 不在 1420—1470")
    hits = [b for b in BANNED if b in t]
    if hits:
        errs.append(f"{p.name}: 禁语命中 {hits}")
    sft = [b for b in SOFT if b.lower() in t.lower()]
    if sft:
        errs.append(f"{p.name}: 软件名 {sft}")
    if "六节" not in t and "## 六节" not in t:
        errs.append(f"{p.name}: 缺六节预算")
    if "对证" not in t:
        errs.append(f"{p.name}: 缺对证位")
    empty = [n for n, s in zip(nums, sents) if len(s) < 6]
    if empty:
        errs.append(f"{p.name}: 过短句 {empty[:5]}")
    return errs, (chars, len(sents))


def main():
    args = sys.argv[1:]
    if not args:
        args = sorted(str(x) for x in (ROOT / "runs").glob("ine-*/topic-*.md"))
    bad = 0
    for a in args:
        p = Path(a)
        if not p.exists():
            print("MISSING", a); bad += 1; continue
        errs, stat = check(p)
        if errs:
            bad += 1
            print("FAIL", p.parent.name, "; ".join(errs))
        else:
            print(f"PASS {p.parent.name} chars={stat[0]} sents={stat[1]}")
    print("BAD", bad)


if __name__ == "__main__":
    main()
