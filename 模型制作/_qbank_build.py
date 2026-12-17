# -*- coding: utf-8 -*-
"""题库装配：把 12 章 × 2 批的原始 md 合成《模型制作_题库_v1.md》＋答案 CSV
用法: python _qbank_build.py
"""
import re, csv
from pathlib import Path

BASE = Path(r'D:\AI-Teaching-Assistant\output\模型制作')
CH_DIR = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\103\模型制作\_chapters')
QB = BASE / '_qbank'

PARTS = [('认知篇（第 1—4 章）', [1, 2, 3, 4]),
         ('材料与工艺篇（第 5—9 章）', [5, 6, 7, 8, 9]),
         ('制作与交付篇（第 10—12 章）', [10, 11, 12])]

HEADER = """# 《模型制作》题库 v1.0

> **课程**：05420 模型制作（笔试）｜浙江省自考 环境艺术设计（专科 550106）｜6 学分｜主考 中国美术学院｜推荐选考课（序号 13）
> **编制依据**：本课程自编读本 v1.1（12 章）＋自编《考试大纲》v1.0（附录 A 结构表）
> **说明**：本课程为笔试课，题库服务两类用途——① 客观题（单选／多选／判断／填空）用于检查概念与数值（识记、领会）；② 名词解释、简答与计算论述题用于笔试主观题与六次作业 CP1—CP6 的自测（简单应用、综合应用）。
> **规模**：12 章 × 20 题＝**240 题**；每章 单选 8／多选 2／判断 2／填空 2／名词解释 2／简答 2／计算·案例·论述 2。
> **标注体例**：每题附【答案】【层次】（识记／领会／简单应用／综合应用）【难度】（易／较易／较难／难）【依据】（读本 chN·节号）。
> **来源声明**：全部题目取自读本原文；青禾巷一案三模数据（甲 1:100/4h/40 元、乙 1:50/16h/90 元含外协、丙 1:25/40h/120 元等）为读本冻结的教学假设，在题中作给定条件使用。**本库不是官方题库**；官方题型与大纲落盘后按官方校订。
"""


def norm(text):
    """规范化：去行尾空格；依据 ch0N→chN 归一；【答案】X（注）→【答案】X＋【解析】注"""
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
    out.append('\n> 题库说明：单选 4 选 1；多选 4—5 选 2—4（练习题型，试卷暂不设多选）；判断题答"对"或"错"，错题在【解析】指明错在哪；'
               '填空一题一空；名词解释与简答答案给要点；计算论述题给算式、过程与结论（含单位），可用于自测与互评。\n')
    dst = BASE / '模型制作_题库_v1.md'
    dst.write_text('\n'.join(out).strip() + '\n', encoding='utf-8')
    with open(BASE / '模型制作_题库_v1_答案.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerows(rows)
    print('题目数', total, '输出', dst.name, dst.stat().st_size, 'bytes; csv', len(rows) - 1, '行')


if __name__ == '__main__':
    main()
