# -*- coding: utf-8 -*-
"""题库装配：把 12 章 × 2 批的原始 md 合成《室内环境设计初步_题库_v1.md》＋答案 CSV
用法: python _qbank_build.py
"""
import re, csv
from pathlib import Path

BASE = Path(r'D:\AI-Teaching-Assistant\output\室内环境设计初步')
QB = BASE / '_qbank'

PARTS = [('认知篇（第 1—4 章）', [1, 2, 3, 4]),
         ('要素篇（第 5—10 章）', [5, 6, 7, 8, 9, 10]),
         ('交付篇（第 11—12 章）', [11, 12])]

HEADER = """# 《室内环境设计初步》题库 v1.0

> **课程**：03820 室内环境设计初步（实践）｜浙江省自考 环境艺术设计（专科 550106）｜7 学分｜主考 中国美术学院｜推荐选考课
> **编制依据**：本课程自编读本 v1.1（12 章）＋自编《考试大纲》v1.0（附录 A 结构表）
> **说明**：本课程为实践课，题库同时服务两类用途——① 客观题用于检查概念与数值（识记、领会）；② 计算、作图与案例分析题用于终期考核与六次作业的自测（应用）。
> **规模**：12 章 × 20 题＝**240 题**；每章 单选 8／多选 3／判断 2／名词解释 2／简答 2／实操 3。
> **标注体例**：每题附【答案】【层次】（识记／领会／应用）【难度】（易／较易／较难／难）【依据】（读本 chN·节号）。
> **来源声明**：全部题目取自读本原文；青禾巷数据（89.4㎡、34 座、25 万元、45 天等）为读本冻结的教学假设，在题中作给定条件使用。**本库不是官方题库**；官方大纲正文落盘后按官方校订。
"""


def norm(text):
    """规范化：去行尾空格；【答案】X（注）→【答案】X＋【解析】注"""
    lines = []
    for s in text.splitlines():
        s = s.rstrip()
        s = re.sub(r'^\*\*(\d+-\d+\.)\*\*', r'\1', s)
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


def main():
    out = [HEADER]
    rows = [['章', '题号', '题型', '答案', '层次', '难度', '依据']]
    total = 0
    for part_title, chapters in PARTS:
        out.append(f'\n## {part_title}\n')
        for n in chapters:
            blocks = []
            for b in (0, 1):
                p = QB / f'ch{n:02d}_b{b}.md'
                blocks.append(norm(p.read_text(encoding='utf-8')))
            txt = '\n'.join(blocks)
            # 章标题：从读本首行取
            chfile = sorted(BASE.glob(f'ch{n:02d}_*.md'))[0]
            ch_title = chfile.read_text(encoding='utf-8').splitlines()[0].lstrip('# ').strip()
            out.append(f'\n### {ch_title}\n')
            # 逐行收集，把 #### 小标题转成 #### 保留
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
                    out.append(line)
                    total += 1
                    continue
                out.append(line)
                mm = re.match(r'^【答案】(.*)$', line)
                if mm and cur is not None:
                    cur['ans'] = mm.group(1).strip()
                mh = re.match(r'^【层次】(.*)$', line)
                if mh and cur is not None:
                    cur['lvl'] = mh.group(1).strip()
                md = re.match(r'^【难度】(.*)$', line)
                if md and cur is not None:
                    cur['dif'] = md.group(1).strip()
                mg = re.match(r'^【依据】(.*)$', line)
                if mg and cur is not None and 'ev' not in cur:
                    cur['ev'] = mg.group(1).strip()
                    rows.append([ch_title.split(' ')[0], cur['no'], cur.get('type', ''),
                                 cur.get('ans', ''), cur.get('lvl', ''), cur.get('dif', ''), cur['ev']])
                    cur = None
    out.append('\n---\n')
    out.append('\n> 题库说明：单选 4 选 1；多选 4—5 选 2—4；判断题干后写"对"或"错"，错题在【解析】指明错在哪；'
               '名词解释与简答答案给要点；实操题含计算、作图与案例分析，答案给算式或图面要点，可用于自测与互评。\n')
    dst = BASE / '室内环境设计初步_题库_v1.md'
    dst.write_text('\n'.join(out).strip() + '\n', encoding='utf-8')
    with open(BASE / '室内环境设计初步_题库_v1_答案.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerows(rows)
    print('题目数', total, '输出', dst.name, dst.stat().st_size, 'bytes; csv', len(rows) - 1, '行')


if __name__ == '__main__':
    main()
