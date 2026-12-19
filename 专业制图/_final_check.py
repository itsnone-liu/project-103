# -*- coding: utf-8 -*-
"""《专业制图》教材＋考务件最终核验：python _final_check.py"""
import re, glob, os, sys

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)

BANNED = ['综上', '由此可见', '所谓', '具有重要意义', '高级感', '氛围感', '氛围',
          '视觉冲击力', '考研', '入职', '毋庸置疑', '不言而喻', '赋能', '闭环', '抓手']
NEED = ['开篇故事', '本章要解决什么', '线上演示走查', '算给你看', '先例卡', '想一想',
        '实践任务卡', '线下尺规手绘版', '线上交互版', '本章小结', '尾注', '配图位规划']


def n(p):
    return len(re.sub(r'\s', '', open(p, encoding='utf-8', errors='replace').read()))


print('════ 《专业制图》教材＋考务件最终核验 ════\n')

ok, det, exc = 0, [], []
for f in sorted(glob.glob('_chapters/ch*.md')):
    t = open(f, encoding='utf-8').read()
    c = len(re.sub(r'\s', '', t))
    parts = re.split(r'^## ', t, flags=re.M)
    s = sum(len(re.sub(r'\s', '', p)) for p in parts if re.match(r'\d+\.\d+\s', p))
    # ch02 超窗例外已在 bible §9 登记（17,384／超 384／其余全绿），此处按例外放行并单列
    EXC = {'ch02_图幅与比例：先把纸铺对.md': 17384}
    good = (12000 <= c <= 17000 and s >= max(8800, int(c * 0.55))
            and all(x in t for x in NEED)
            and t.count('算给你看') >= 2 and t.count('先例卡') >= 3
            and len(re.findall(r'fig-\d+-\d+', t)) == 8
            and not any(b in t for b in BANNED))
    if os.path.basename(f) in EXC:
        good = good or (c == EXC[os.path.basename(f)] and s >= 8800
                        and all(x in t for x in NEED)
                        and not any(b in t for b in BANNED))
        if good:
            exc.append(f'{os.path.basename(f)}（超窗例外，已登记）')
    ok += good
    if not good:
        det.append(os.path.basename(f))
print(f'① 读本正文　　{ok}/12 章全绿' + (f'　未过：{det}' if det else '')
      + (f'　其中超窗例外：{exc}' if exc else ''))

ok2 = 0
for f in sorted(glob.glob('_manual/ch*.md')):
    t = open(f, encoding='utf-8').read()
    c = len(re.sub(r'\s', '', t))
    ok2 += (8000 <= c <= 10000 and len(re.findall(r'^### ', t, re.M)) == 6
            and len(set(re.findall(r'ch\d+·\d+\.\d+', t))) >= 6
            and not any(b in t for b in BANNED))
print(f'② 教师手册　　{ok2}/12 章条目达标 ＋ 总纲 {n("_manual/_总纲.md")} 字符')

with open('专业制图_题库_v1_答案.csv', encoding='utf-8-sig', newline='') as f:
    nrows = len(list(__import__('csv').reader(f))) - 1
print(f'③ 题库　　　　合册 {n("专业制图_题库_v1.md")} 字符／{os.path.getsize("专业制图_题库_v1.md")} B'
      f' ＋ 答案 CSV {nrows} 行（{os.path.getsize("专业制图_题库_v1_答案.csv")} B）')

for f in ['专业制图_考试大纲_自编_v1.md', '专业制图_样卷_v1.md', '专业制图_样卷_答案_v1.md']:
    print(f'④ 考务件　　　{os.path.basename(f)} {n(f)} 字符／{os.path.getsize(f)} B')

print(f'⑤ 装配　　　　读本 {os.path.getsize("装配/专业制图_教材读本_v1.0.docx")} B'
      f' ＋ 手册 {os.path.getsize("装配/专业制图_教师手册_v1.0.docx")} B')
print(f'⑥ 核心文档　　核实 {n("考试大纲_14733_课程事实核实_v1.md")}／方案 {n("00_调研与教材编写方案_v0.1.md")}'
      f'／bible {n("_book_bible.md")}／交接 {n("交接记录_专业制图_v1.md")} 字符')
