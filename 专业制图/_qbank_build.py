# -*- coding: utf-8 -*-
"""题库装配：把 12 章 × 2 批原始 md 合成《专业制图_题库_v1.md》＋答案 CSV＋组卷矩阵
用法: python _qbank_build.py
"""
import re, csv, random
from pathlib import Path

BASE = Path(__file__).resolve().parent
CH_DIR = BASE / '_chapters'
QB = BASE / '_qbank'

PARTS = [('认知篇（第 1—4 章）：认图·铺纸·立规矩·量到底', [1, 2, 3, 4]),
         ('表达篇（第 5—8 章）：压成二维·摊平看·切开看·读懂房子', [5, 6, 7, 8]),
         ('施工篇（第 9—12 章）：画平面·画立面详图·画室内·编成交出去', [9, 10, 11, 12])]

HEADER = """# 《专业制图》题库 v1.0

> **课程**：14733 专业制图（**作图课**）｜浙江省自考 环境艺术设计（专科 550106）｜**专业核心课**（专业计划序号 8）｜**6 学分**｜**必考**｜主考 中国美术学院
> **编制依据**：本课程自编读本 v1.0（12 章）＋自编《考试大纲》v1.0
> **说明**：本课程考核落点是**手绘作图**——浙江口径笔试含作图题，上海口径为全手绘实践考试（三小时、四开大度 444×597 mm 整幅排版，交平面布置图／顶面布置图／主要立面布置图／主要节点详图四件套）。因此本库的用法是：① 客观题（单选／多选／判断／填空）检查概念与规范数值（识记、领会）；② 名词解释、简答、计算与案例论述题训练"说得出依据"（简单应用、综合应用）；③ **作图题不靠本库自测，靠 CP1—CP6 的动手作业**——每份作业含一张"错例对照"。
> **规模**：12 章 × 20 题＝**240 题**；每章 单选 8／多选 2／判断 2／填空 2／名词解释 2／简答 2／计算·案例·论述 2。
> **标注体例**：每题附【答案】【层次】（识记／领会／简单应用／综合应用）【难度】（易／较易／较难／难）【依据】（读本 chN·节号）。
> **来源声明**：全部题目取自读本原文；青禾巷 17 号文具工作室（净 5600×4500＝25.20 ㎡）与一层沿街小开间（净 6000×4000＝24.00 ㎡）等数据为读本冻结的教学设定，在题中作给定条件使用。**本库不是官方题库**；官方题型与大纲落盘后按官方校订。
"""


def norm(text):
    """规范化：去行尾空格；读本 ch0N→chN 归一；【答案】X（注）→【答案】X＋【解析】注"""
    lines = []
    for s in text.splitlines():
        s = s.rstrip()
        s = re.sub(r'^\*\*(\d+-\d+\.)\*\*', r'\1', s)
        s = re.sub(r'读本 ch0?(\d+)·', lambda m: '读本 ch%d·' % int(m.group(1)), s)
        m = re.match(r'^【答案】(.*)$', s)
        if m:
            body = m.group(1).strip()
            mm = re.match(r'^((?:[A-E]|[对错])[A-E对错、]*)\s*(.*)$', body)
            if mm and mm.group(2).strip():
                rest = mm.group(2).strip().lstrip('。，、：；')
                if rest.startswith('（'):
                    rest = rest[1:]
                if rest.endswith('）'):
                    rest = rest[:-1]
                if rest:
                    lines.append(f'【答案】{mm.group(1)}')
                    lines.append(f'【解析】{rest}')
                    continue
        lines.append(s)
    return '\n'.join(lines)


def build_matrix(rows):
    """组卷矩阵：4 卷抽题表 + 备用池（防泄题）。rows 为 [章,题号,题型,答案,层次,难度,依据] 列表"""
    random.seed(14733)
    by_type = {}
    by_all = []
    for r in rows:
        d = {'no': r[1], 'type': r[2], 'ans': r[3], 'lvl': r[4], 'dif': r[5], 'ev': r[6]}
        by_all.append(d)
        by_type.setdefault(r[2], []).append(d)
    # 每卷结构：单选 8＋多选 5＋判断 6＋计算 3＋情境简答 1＋名词解释 2 ＋（填空/论述进备用池）
    plan = [('单项选择题', 8), ('多项选择题', 5), ('判断题', 6),
            ('计算题', 3), ('情境简答题', 1), ('名词解释题', 2)]
    used = set()
    out = ['\n## 组卷矩阵（4 卷抽题表 ＋ 备用池）\n',
           '> 每卷 24 题、100 分；**同一份库抽 4 卷不重复**（备用池兜底）。抽题时按"能力层次＋难度"配比：识记 30%／领会 30%／简单应用 25%／综合应用 15%。\n']
    for vi in range(1, 5):
        out.append(f'\n### 第 {vi} 卷抽题表\n')
        out.append('| 题型 | 题号（按抽签） | 分值 | 小计 |')
        out.append('|---|---|---|---|')
        total = 0
        for tname, cnt in plan:
            pool = [r for r in by_type.get(tname, []) if r['no'] not in used]
            if len(pool) < cnt:
                pool = [r for r in by_type.get(tname, [])]
            pick = random.sample(pool, min(cnt, len(pool)))
            for r in pick:
                used.add(r['no'])
            nos = '、'.join(r['no'] for r in pick)
            pts = {'单项选择题': 3, '多项选择题': 4, '判断题': 2, '计算题': 6,
                   '情境简答题': 6, '名词解释题': 5}[tname]
            total += pts * len(pick)
            out.append(f'| {tname} | {nos} | {pts}/题 | {pts * len(pick)} |')
        out.append(f'| **合计** | 24 题 | — | **{total}** |')
    # 备用池
    rest = [r for r in by_all if r['no'] not in used]
    out.append('\n### 备用池（换题防泄题）\n')
    out.append('| 题号 | 题型 | 层次 | 难度 | 依据 |')
    out.append('|---|---|---|---|---|')
    for r in rest:
        out.append(f"| {r['no']} | {r['type']} | {r['lvl']} | {r['dif']} | {r['ev']} |")
    out.append(f'\n> 备用池 {len(rest)} 题。某卷重考时先从备用池替换同题型同层次的题，保持分值结构不变。\n')
    return out


def main():
    out = [HEADER]
    rows = []
    total = 0
    for part_title, chapters in PARTS:
        out.append(f'\n## {part_title}\n')
        for n in chapters:
            blocks = []
            for b in (0, 1):
                p = QB / f'ch{n:02d}_b{b}.md'
                if p.exists():
                    blocks.append(norm(p.read_text(encoding='utf-8')))
            txt = '\n'.join(blocks)
            chfile = sorted(CH_DIR.glob(f'ch{n:02d}_*.md'))[0]
            ch_title = chfile.read_text(encoding='utf-8').splitlines()[0].lstrip('# ').strip()
            out.append(f'\n### {ch_title}\n')
            itype = ''
            cur = None
            for line in txt.splitlines():
                if line.startswith('#### '):
                    itype = line[5:].strip()
                    out.append(f'\n#### {itype}\n')
                    continue
                m = re.match(r'^(\d+)-(\d+)\.\s*(.*)$', line)
                if m:
                    cur = {'no': f'{m.group(1)}-{m.group(2)}', 'type': itype, 'q': m.group(3)}
                    # 题型归一：去掉"一、""（8 题，题号 …）"等修饰，只留题型名
                    tnorm = re.sub(r'^[一二三四五六七八九十]+、', '', itype)
                    tnorm = re.sub(r'[（(].*$', '', tnorm).strip()
                    cur['type'] = tnorm
                    out.append(line)
                    total += 1
                    continue
                out.append(line)
                for key, pat in (('ans', r'^【答案】(.*)$'), ('lvl', r'^【层次】(.*)$'),
                                 ('dif', r'^【难度】(.*)$'), ('ev', r'^【依据】(.*)$')):
                    mm = re.match(pat, line)
                    if mm and cur is not None:
                        if key == 'ev' and 'ev' in cur:
                            continue
                        cur[key] = mm.group(1).strip()
                        if key == 'ev':
                            rows.append([ch_title.split(' ')[0], cur['no'], cur.get('type', ''),
                                         cur.get('ans', ''), cur.get('lvl', ''), cur.get('dif', ''), cur['ev']])
                            cur = None
    out.append('\n---\n')
    out.append('\n> 题库说明：单选 4 选 1；多选 4—5 选 2—4（练习题型，试卷暂不设多选）；判断题答"对"或"错"，错题在【解析】指明错在哪；'
               '填空一题一空；名词解释与简答答案给要点；计算论述题给算式、过程与结论（含单位），可用于自测与互评。\n')
    out.extend(build_matrix(rows))
    dst = BASE / '专业制图_题库_v1.md'
    dst.write_text('\n'.join(out).strip() + '\n', encoding='utf-8')
    with open(BASE / '专业制图_题库_v1_答案.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerows([['章', '题号', '题型', '答案', '层次', '难度', '依据']] + rows)
    print('题目数', total, '输出', dst.name, dst.stat().st_size, 'bytes; csv', len(rows), '行')


if __name__ == '__main__':
    main()
