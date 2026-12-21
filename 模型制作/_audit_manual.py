# -*- coding: utf-8 -*-
"""《模型制作》教师手册审计：字数窗、六栏结构、禁语、术语漂移、演示暂停点与 L 卡投屏。

用法：python _audit_manual.py            # 审 _manual/_总纲.md ＋ ch01..ch12.md
      python _audit_manual.py ch03 md   # 只审指定章
"""
import re, sys, pathlib

sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parent / "_manual"

# 泛化 / 外部口径禁语（读本 _audit.py 同源＋考试外部口径）
BAN = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围",
       "视觉冲击力", "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手",
       "真题", "试卷", "样卷", "自考", "统考", "主考", "考试院", "评分点", "卷面"]
# 术语漂移（读本 §6 锁定表：统一用词）
DRIFT = ["下料单", "备料单", "工作模型", "缩尺模型"]

COLS = ["### 教学目标", "### 重点与难点", "### 线上课堂活动建议",
        "### 参考答案要点", "### 常见失误与纠正", "### 作业反馈与评分建议"]

NAMES = ["走进模型制作", "模型的类型与深度", "比例与尺度", "模型总体设计与读图转译",
         "工具与工位", "纸材与板材", "塑形材料", "硬质、透明与数控加工",
         "粘接、涂装与配景", "建筑与外环境模型", "室内与剖切模型", "线上演示与提交"]

CH_TITLE = ["第1章 走进模型制作", "第2章 模型的类型与深度", "第3章 比例与尺度",
            "第4章 模型总体设计与读图转译", "第5章 工具与工位", "第6章 纸材与板材",
            "第7章 塑形材料", "第8章 硬质、透明与数控加工", "第9章 粘接、涂装与配景",
            "第10章 建筑与外环境模型", "第11章 室内与剖切模型", "第12章 线上演示与提交"]

CARD = ["L01", "L02", "L03", "L04", "L05", "L06", "L07", "L08", "L09", "L10", "L11", "L12"]


def nb(text):
    return len(re.sub(r"\s", "", text))


def main():
    args = [a for a in sys.argv[1:] if a != "md"]
    only = set(args)
    ok = True
    total = 0
    for i in range(1, 13):
        tag = "ch%02d" % i
        if only and tag not in only:
            continue
        p = ROOT / f"{tag}.md"
        if not p.exists():
            print(f"[MISS] {p.name}")
            ok = False
            continue
        t = p.read_text(encoding="utf-8")
        n = nb(t)
        total += n
        probs = []
        if f"## 第{i}章" not in t:
            probs.append("缺章标题")
        head3 = "\n".join(t.splitlines()[:3])
        if NAMES[i - 1] not in head3:
            probs.append("章名不符")
        for c in COLS:
            if c not in t:
                probs.append(f"缺栏 {c.strip('# ')}")
        for b in BAN:
            if b in t:
                probs.append(f"禁语「{b}」")
        for d in DRIFT:
            if d in t:
                probs.append(f"术语漂移「{d}」")
        if not (8000 <= n <= 9000):
            probs.append(f"字数出窗 {n}（窗 8000—9000）")
        refs = len(re.findall(r"ch\d+[·.]\d+", t))
        if refs < 6:
            probs.append(f"读本引用仅 {refs} 处（≥6）")
        if "演示暂停点" not in t:
            probs.append("缺演示暂停点")
        if CARD[i - 1] not in t:
            probs.append(f"缺卡号 {CARD[i - 1]}")
        if "/mzlab/" not in t:
            probs.append("缺 /mzlab/ 投屏路径")
        if "话术" not in t:
            probs.append("缺话术")
        # 六栏每栏最少字符（防挂空栏）
        secs = re.split(r"^### ", t, flags=re.M)
        per = {}
        for s in secs[1:]:
            head = s.splitlines()[0].strip()
            per[head] = nb(s)
        for c in COLS:
            k = c[4:]
            v = per.get(k, 0)
            if v < 400:
                probs.append(f"栏「{k}」仅 {v} 字（≥400）")
        flag = "OK " if not probs else "ERR"
        if probs:
            ok = False
        print(f"[{flag}] {tag}.md  {n:>6} 字  refs {refs}  卡 {CARD[i - 1]}  {'；'.join(probs)}")
    print(f"\n12 章合计 {total} 字")

    z = ROOT / "_总纲.md"
    if z.exists() and not only:
        t = z.read_text(encoding="utf-8")
        n = nb(t)
        zt = "\n".join(l for l in t.splitlines() if "禁写" not in l)
        probs = [f"禁语「{b}」" for b in BAN if b in t]
        probs += [f"术语漂移「{d}」" for d in DRIFT if d in zt]
        secs = re.findall(r"^## (.+)$", t, flags=re.M)
        if len(secs) != 12:
            probs.append(f"## 节数={len(secs)}")
        if not (12000 <= n <= 14000):
            probs.append(f"字数出窗 {n}（窗 12000—14000）")
        print(f"[{'OK ' if not probs else 'ERR'}] _总纲.md  {n:>6} 字  {len(secs)} 节  {'；'.join(probs)}")
        if probs:
            ok = False
    elif not z.exists() and not only:
        print("[MISS] _总纲.md")
        ok = False
    print("\n结论：", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
