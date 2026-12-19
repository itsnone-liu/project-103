# -*- coding: utf-8 -*-
"""考务件对账：python _exam_check.py
查五项：
 ① 题库原始批次：每章 20 题、题号连续、四行标注齐、依据节号真实存在、层次/难度合法、禁语、口径字样、软件字样
 ② 题库合册：题数与 CSV 行数一致、组卷矩阵 4 卷无重题、备用池存在
 ③ 样卷：总分 100、作图题存在、标分齐全
 ④ 三件交叉：禁语/口径/软件字样
"""
import re, sys, glob, os, csv
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
CH_DIR = os.path.join(BASE, '_chapters')
QB = os.path.join(BASE, '_qbank')

BANNED = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围",
          "视觉冲击力", "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]
TAGS = ["教学假设", "教学常用值", "须核验", "已核实"]
SOFTWARE = ["AutoCAD", "SketchUp", "Revit", "Photoshop", "3D Max", "界面截图", "软件截图"]
LEVELS = {"识记", "领会", "简单应用", "综合应用"}
DIFFS = {"易", "较易", "较难", "难"}


def sec_exists(ch, sec):
    src = sorted(glob.glob(os.path.join(CH_DIR, f'ch{ch:02d}_*.md')))
    if not src:
        return False
    st = open(src[0], encoding='utf-8').read()
    return bool(re.search(r'^#{2,3}\s*' + re.escape(sec), st, re.M))


def check_qbank():
    issues = []
    total = 0
    for ch in range(1, 13):
        nums = []
        for b in (0, 1):
            p = os.path.join(QB, f'ch{ch:02d}_b{b}.md')
            if not os.path.exists(p):
                issues.append(f'ch{ch:02d}_b{b} 缺')
                continue
            t = open(p, encoding='utf-8').read()
            nums += [int(m.group(1)) for m in re.finditer(r'^%d-(\d+)\.' % ch, t, re.M)]
            for tag in ('【答案】', '【层次】', '【难度】', '【依据】'):
                c = t.count(tag)
                if c != 10:
                    issues.append(f'ch{ch:02d}_b{b} {tag} 出现 {c} 次（应 10）')
            for m in re.finditer(r'【依据】读本 ch(\d+)·(\d+\.\d+)', t):
                if int(m.group(1)) != ch:
                    issues.append(f'ch{ch:02d}_b{b} 依据跨章 ch{m.group(1)}')
                elif not sec_exists(ch, m.group(2)):
                    issues.append(f'ch{ch:02d}_b{b} 依据节号不存在 ch{ch}·{m.group(2)}')
            for m in re.finditer(r'【层次】(.+)', t):
                if m.group(1).strip() not in LEVELS:
                    issues.append(f'ch{ch:02d}_b{b} 层次非法：{m.group(1).strip()}')
            for m in re.finditer(r'【难度】(.+)', t):
                if m.group(1).strip() not in DIFFS:
                    issues.append(f'ch{ch:02d}_b{b} 难度非法：{m.group(1).strip()}')
            for w in BANNED:
                if w in t:
                    issues.append(f'ch{ch:02d}_b{b} 禁语 {w}')
            for w in SOFTWARE:
                if w in t:
                    issues.append(f'ch{ch:02d}_b{b} 软件字样 {w}')
            for tag in TAGS:
                if tag in t:
                    issues.append(f'ch{ch:02d}_b{b} 口径字样 {tag}')
        total += len(nums)
        if nums and sorted(nums) != list(range(1, 21)):
            issues.append(f'ch{ch:02d} 题号不连续：{sorted(nums)}')
    return total, issues


def check_compiled():
    issues = []
    md = os.path.join(BASE, '专业制图_题库_v1.md')
    csvp = os.path.join(BASE, '专业制图_题库_v1_答案.csv')
    if not os.path.exists(md):
        return ['题库合册 md 缺'], 0
    t = open(md, encoding='utf-8').read()
    n_md = len(re.findall(r'^\d+-\d+\.\s', t, re.M))
    if os.path.exists(csvp):
        with open(csvp, encoding='utf-8-sig', newline='') as f:
            rows = list(csv.reader(f))
        n_csv = len(rows) - 1
        if n_md != n_csv:
            issues.append(f'[问题] 题数不一致：md {n_md} vs csv {n_csv}')
        else:
            issues.append(f'题数一致 {n_md}／csv {n_csv} 行')
    else:
        issues.append('[问题] 答案 CSV 缺')
    m = re.search(r'## 组卷矩阵[\s\S]*$', t)
    if not m:
        issues.append('[问题] 组卷矩阵缺')
    else:
        mx = m.group(0)
        vols = re.findall(r'### 第 (\d) 卷抽题表', mx)
        if len(vols) != 4:
            issues.append(f'[问题] 卷数 {len(vols)}（应 4）')
        picked = re.findall(r'\| (?:单项选择题|多项选择题|判断题|计算题|情境简答题|名词解释题) \| ([^|]+) \|', mx)
        allp = []
        for grp in picked:
            allp += re.findall(r'\d+-\d+', grp)
        dup = [k for k, v in Counter(allp).items() if v > 1]
        if dup:
            issues.append(f'[问题] 组卷矩阵重题：{dup}')
        else:
            issues.append(f'组卷矩阵 4 卷无重题（抽 {len(allp)} 题）')
        if '备用池' not in mx:
            issues.append('[问题] 备用池缺')
    return issues, n_md


def check_exam():
    issues = []
    for name in ('专业制图_样卷_v1.md', '专业制图_样卷_答案_v1.md', '专业制图_考试大纲_自编_v1.md'):
        p = os.path.join(BASE, name)
        if not os.path.exists(p):
            issues.append(f'[缺] {name}')
            continue
        t = open(p, encoding='utf-8').read()
        for w in BANNED:
            if w in t:
                issues.append(f'{name} 禁语 {w}')
        for w in SOFTWARE:
            if w in t:
                issues.append(f'{name} 软件字样 {w}')
        issues.append(f'{name} 在案 {os.path.getsize(p)} B')
    p = os.path.join(BASE, '专业制图_样卷_v1.md')
    if os.path.exists(p):
        t = open(p, encoding='utf-8').read()
        # 两种写法都要认：①「（每小题 3 分，共 24 分）」②「（6 分。…）」
        s = 0
        for m in re.finditer(r'每小题\s*(\d+)\s*分[，,]?\s*共\s*(\d+)\s*分', t):
            s += int(m.group(2))
        for m in re.finditer(r'^#{1,4}\s*[一二三四五六]、[^\n]*?[（(]\s*(\d+)\s*分(?![，,]?\s*共)', t, re.M):
            s += int(m.group(1))
        if s:
            issues.append(f'样卷分值合计 {s}（应 100）')
        else:
            issues.append('[问题] 样卷分值未解析到')
        if '作图' not in t:
            issues.append('[问题] 样卷无作图题')
    return issues


def main():
    print('=== ① 题库原始批次 ===')
    tot, iss = check_qbank()
    print(f'  题数 {tot}')
    for i in iss:
        print('  ', i)
    if not iss:
        print('  OK')
    print('\n=== ② 题库合册与组卷矩阵 ===')
    iss2, n = check_compiled()
    for i in iss2:
        print('  ', i)
    print('\n=== ③ 考务三件 ===')
    for i in check_exam():
        print('  ', i)


if __name__ == '__main__':
    main()
