# -*- coding: utf-8 -*-
"""《专业效果图》练习题库总表：题号完整性 / 四行标注 / 依据节号 / 分布 / 禁语 / 口径 / 软件名 —— 汇总打印。"""
import re, sys, glob
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _qbank_check as C

BASE = Path(__file__).resolve().parent
QB = BASE / '_qbank'

LV = ['识记', '领会', '简单应用', '综合应用']
DF = ['易', '较易', '较难', '难']
TYPES = [(1, 8, '单选'), (9, 10, '多选'), (11, 12, '判断'), (13, 14, '填空'),
         (15, 16, '名释'), (17, 18, '简答'), (19, 20, '计算/案例/论述')]

tot_lv = {k: 0 for k in LV}
tot_df = {k: 0 for k in DF}
tot = 0
rows = []
for n in range(1, 13):
    r = C.check_chapter(n)
    items = []
    for f in sorted(QB.glob('ch%02d_b*.md' % n)):
        items += C.parse_batch(f.read_text(encoding='utf-8'), n)
    nums = [i['num'] for i in items]
    complete = (nums == list(range(1, 21)))
    four = sum(1 for i in items if all(k in i['text'] for k in ('【答案】', '【层次】', '【难度】', '【依据】')))
    # 依据节号真实数（复用 check 的解析逻辑）
    secs, _ = C.chapter_sections(n)
    real = 0
    for i in items:
        m = re.search(r'【依据】\s*([^\n]*)', i['text'])
        if not m:
            continue
        j = m.group(1); exp = j
        for mm in re.finditer(r'ch(\d+)\s*[·\.]\s*(\d+)\.(\d+)\s*[—\-–~至]\s*(\d+)\.(\d+)', j):
            c, a, b, x, y = (int(mm.group(k)) for k in range(1, 6))
            for k in range(x, y + 1):
                exp += f' ch{c}·{a}.{k}'
        got = re.findall(r'ch(\d+)\s*[·\.]\s*(\d+)\.(\d+)', exp)
        if got and all(int(c) == n and f'{int(a)}.{int(b)}' in secs for c, a, b in got):
            real += 1
    for i in items:
        ml = re.search(r'【层次】\s*(\S+)', i['text']); md = re.search(r'【难度】\s*(\S+)', i['text'])
        if ml and ml.group(1) in tot_lv: tot_lv[ml.group(1)] += 1
        if md and md.group(1) in tot_df: tot_df[md.group(1)] += 1
    tot += len(items)
    # 题型分布
    tdist = {}
    for lo, hi, nm in TYPES:
        c = sum(1 for i in items if lo <= i['num'] <= hi)
        tdist[nm] = c
    rows.append((n, len(items), complete, four, real, r['ok'],
                 r['counts']['层次分布'], r['counts']['难度分布'], r['counts']['节覆盖'], tdist))

print('=' * 96)
print(f'{"章":<5}{"题数":<6}{"题号连续":<10}{"四行齐全":<12}{"依据真实":<12}{"校验":<8}')
print('=' * 96)
for n, c, comp, four, real, ok, lvd, dfd, sec, td in rows:
    print(f'ch{n:02d}  {c:<6}{str(comp):<10}{f"{four}/20":<12}{f"{real}/20":<12}{"PASS" if ok else "FAIL":<8}')
print('=' * 96)
print(f'合计 {tot} 题；四行齐全率 {sum(r[3] for r in rows)}/{tot}；依据节号真实率 {sum(r[4] for r in rows)}/{tot}')
print()
print('层次分布（全 240 题）：', tot_lv)
print('难度分布（全 240 题）：', tot_df)
print()
print('各章小节覆盖（依据被引用次数）：')
for n, c, comp, four, real, ok, lvd, dfd, sec, td in rows:
    print(f'  ch{n:02d}: {sec}')
print()
print('各章题型分布：')
for n, c, comp, four, real, ok, lvd, dfd, sec, td in rows:
    print(f'  ch{n:02d}: {td}')
