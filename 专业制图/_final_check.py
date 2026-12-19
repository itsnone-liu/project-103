# -*- coding: utf-8 -*-
"""《专业制图》教材工程最终核验：python _final_check.py

检查：
① 12 章读本正文（篇幅/密度/十二部件/禁语/外部口径零命中）
② 12 章教师手册条目＋总纲
③ 教学配套（纲要、阶段练习卷、参考答案、练习题库＋CSV）
④ 核心文档（方案、bible、课程定位、交接记录、batch_state）
⑤ DOCX 装配存在且非空
⑥ 活跃交付整体零命中：地区名/外部考试口径/旧图幅规格
⑦ 旧口径文件已移出活跃根目录
"""
import re, glob, os, sys, csv

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)

BANNED = ['综上', '由此可见', '所谓', '具有重要意义', '高级感', '氛围感', '氛围',
          '视觉冲击力', '考研', '入职', '毋庸置疑', '不言而喻', '赋能', '闭环', '抓手']
NEED = ['开篇故事', '本章要解决什么', '线上演示走查', '算给你看', '先例卡', '想一想',
        '实践任务卡', '线下尺规手绘版', '线上交互版', '本章小结', '尾注', '配图位规划']
EXTERNAL = ['浙江', '上海', '甘肃', '考试', '考场', '真题', '考纲', '大纲', '评分点',
            '卷面', '试卷', '样卷', '自考', '统考', '主考', '考试院', '四开', '444', '597']


def n(p):
    return len(re.sub(r'\s', '', open(p, encoding='utf-8', errors='replace').read()))


def external_hits(text):
    # “学校自主考核课程”是课程性质，允许；先剔除再查外部口径词
    clean = text.replace('学校自主考核课程', '').replace('自主考核', '')
    hits = [w for w in EXTERNAL if w in clean]
    if '考核' in clean:
        hits.append('考核(非自主考核)')
    return hits


def main():
    print('════ 《专业制图》教材工程最终核验 ════\n')
    failures = []

    # ① 读本
    ok = 0
    det = []
    for f in sorted(glob.glob('_chapters/ch*.md')):
        t = open(f, encoding='utf-8').read()
        c = len(re.sub(r'\s', '', t))
        parts = re.split(r'^## ', t, flags=re.M)
        s = sum(len(re.sub(r'\s', '', p)) for p in parts if re.match(r'\d+\.\d+\s', p))
        good = (12000 <= c <= 17000 and s >= max(8800, int(c * 0.55))
                and all(x in t for x in NEED)
                and t.count('算给你看') >= 2 and t.count('先例卡') >= 3
                and len(re.findall(r'fig-\d+-\d+', t)) == 8
                and not any(b in t for b in BANNED)
                and not external_hits(t))
        ok += good
        if not good:
            det.append(os.path.basename(f))
    print(f'① 读本正文　　{ok}/12 章全绿' + (f'　未过：{det}' if det else ''))
    if ok != 12:
        failures.append('读本正文')

    # ② 教师手册
    ok2 = 0
    for f in sorted(glob.glob('_manual/ch*.md')):
        t = open(f, encoding='utf-8').read()
        c = len(re.sub(r'\s', '', t))
        good = (8000 <= c <= 10000 and len(re.findall(r'^### ', t, re.M)) == 6
                and len(set(re.findall(r'ch\d+·\d+\.\d+', t))) >= 6
                and not any(b in t for b in BANNED)
                and not external_hits(t))
        ok2 += good
    z = open('_manual/_总纲.md', encoding='utf-8').read()
    zgood = (not any(b in z for b in BANNED) and not external_hits(z))
    print(f'② 教师手册　　{ok2}/12 章达标 ＋ 总纲 {n("_manual/_总纲.md")} 字符'
          + ('' if zgood else '（总纲有命中）'))
    if ok2 != 12 or not zgood:
        failures.append('教师手册')

    # ③ 教学配套
    comp = ['专业制图_课程教学纲要_v1.md', '专业制图_阶段练习卷_v1.md',
            '专业制图_阶段练习卷_参考答案_v1.md', '专业制图_练习题库_v1.md']
    comp_ok = all(os.path.exists(f) for f in comp)
    for f in comp:
        if os.path.exists(f):
            if external_hits(open(f, encoding='utf-8').read()):
                comp_ok = False
                failures.append(f'{f} 外部口径命中')
    with open('专业制图_练习题库_v1_答案.csv', encoding='utf-8-sig', newline='') as fh:
        nrows = len(list(csv.reader(fh))) - 1
    print(f'③ 教学配套　　纲要 {n(comp[0])}／练习卷 {n(comp[1])}／答案 {n(comp[2])}／'
          f'题库 {n(comp[3])} 字符＋CSV {nrows} 行')
    if not comp_ok or nrows != 240:
        failures.append('教学配套')

    # ④ 核心文档
    core = ['00_调研与教材编写方案_v0.1.md', '_book_bible.md',
            '课程定位_14733_事实核实_v1.md', '交接记录_专业制图_v1.md', '_batch_state.md']
    cok = True
    for f in core:
        if not os.path.exists(f):
            cok = False
            continue
        if external_hits(open(f, encoding='utf-8').read()):
            cok = False
            failures.append(f'{f} 外部口径命中')
    print('④ 核心文档　　' + '／'.join(f'{os.path.basename(f)} {n(f)}' for f in core))
    if not cok:
        failures.append('核心文档')

    # ⑤ DOCX
    r = '装配/专业制图_教材读本_v1.0.docx'
    m = '装配/专业制图_教师手册_v1.0.docx'
    dok = os.path.exists(r) and os.path.exists(m) and os.path.getsize(r) > 100000 and os.path.getsize(m) > 100000
    print(f'⑤ 装配　　　　读本 {os.path.getsize(r) if os.path.exists(r) else 0:,} B'
          f' ＋ 手册 {os.path.getsize(m) if os.path.exists(m) else 0:,} B')
    if not dok:
        failures.append('DOCX 装配')

    # ⑥ 活跃交付整体零命中（根目录/章节/手册下的 md 与 csv，排除 _retired_old）
    active = []
    for pat in ('*.md', '*.csv'):
        active += glob.glob(pat)
    active += glob.glob('_chapters/*.md') + glob.glob('_manual/*.md')
    allhits = {}
    for f in active:
        t = open(f, encoding='utf-8', errors='replace').read()
        h = external_hits(t)
        if h:
            allhits[f] = h
    print(f'⑥ 活跃文本零命中　扫描 {len(active)} 个 md/csv，命中 {len(allhits)} 个' +
          ('' if not allhits else '：' + str(allhits)))
    if allhits:
        failures.append('活跃交付外部口径命中')

    # ⑦ 旧口径文件移出
    old_names = ['专业制图_考试大纲_自编_v1.md', '专业制图_样卷_v1.md',
                 '专业制图_样卷_答案_v1.md', '专业制图_题库_v1.md',
                 '考试大纲_14733_课程事实核实_v1.md']
    leftover = [f for f in old_names if os.path.exists(f)]
    print(f'⑦ 旧口径隔离　根目录残留 {len(leftover)} 件；留档目录 _retired_old 存在={os.path.isdir("_retired_old")}')
    if leftover or not os.path.isdir('_retired_old'):
        failures.append('旧口径隔离')

    print(f'\n【结论】{"全部通过" if not failures else "未通过：" + "；".join(failures)}')
    sys.exit(0 if not failures else 1)


if __name__ == '__main__':
    main()
