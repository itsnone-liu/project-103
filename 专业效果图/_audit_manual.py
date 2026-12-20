# -*- coding: utf-8 -*-
"""教师手册审计：字数、六栏结构、禁语与外部口径。"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent / "_manual"

BAN = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围",
       "视觉冲击力", "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手",
       "考核", "浙江", "上海", "甘肃", "考试", "考场", "真题", "考纲", "大纲",
       "评分点", "卷面", "试卷", "样卷", "自考", "统考", "主考", "考试院",
       "四开", "444", "597"]

COLS = ["### 教学目标", "### 重点与难点", "### 线上课堂活动建议",
        "### 参考答案要点", "### 常见失误与纠正", "### 作业反馈与评分建议"]

NAMES = ["走进专业效果图", "工具与工作台", "一点透视", "两点透视", "圆与影与网格",
         "从施工图起线稿", "光影与黑白灰", "色彩与调子", "六种材质",
         "马克笔技法", "整图成稿：光感与焦点", "从成稿到交付"]

def nb(p):
    return len(re.sub(r"\s", "", p.read_text(encoding="utf-8")))

def main():
    ok = True
    total = 0
    for i, name in enumerate(NAMES, 1):
        p = ROOT / f"ch{i:02d}.md"
        if not p.exists():
            print(f"[MISS] {p.name}")
            ok = False
            continue
        t = p.read_text(encoding="utf-8")
        n = nb(p)
        total += n
        probs = []
        if f"## 第{i}章" not in t:
            probs.append("缺章标题")
        for c in COLS:
            if c not in t:
                probs.append(f"缺栏 {c.strip('# ')}")
        for b in BAN:
            if b in t:
                probs.append(f"禁词/外部口径「{b}」")
        flag = "OK " if not probs else "ERR"
        if probs:
            ok = False
        print(f"[{flag}] ch{i:02d}.md  {n:>6} 字  {'；'.join(probs)}")
    print(f"\n12 章合计 {total} 字，平均 {total // 12} 字/章")

    z = ROOT / "_总纲.md"
    if z.exists():
        t = z.read_text(encoding="utf-8")
        n = nb(z)
        probs = [f"禁词「{b}」" for b in BAN if b in t]
        secs = re.findall(r"^## (.+)$", t, flags=re.M)
        if len(secs) != 12:
            probs.append(f"## 节数={len(secs)}")
        print(f"[{'OK ' if not probs else 'ERR'}] _总纲.md  {n:>6} 字  {len(secs)} 节  {'；'.join(probs)}")
        if probs:
            ok = False
    else:
        print("[MISS] _总纲.md")
        ok = False
    print("\n结论：", "PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
