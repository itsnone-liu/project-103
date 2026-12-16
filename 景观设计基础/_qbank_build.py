# -*- coding: utf-8 -*-
"""题库装配：把 12 章 × 2 批的原始 md 合成《景观设计基础_题库_v1.md》＋答案 CSV
用法: python _qbank_build.py
"""
import re, csv
from pathlib import Path

BASE = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\103\景观设计基础')
QB = BASE / '_qbank'

PARTS = [('认知篇（第 1—4 章 · 对应大纲第一章）', [1, 2, 3, 4]),
         ('要素篇（第 5—9 章 · 对应大纲第二章）', [5, 6, 7, 8, 9]),
         ('方法篇（第 10—12 章 · 对应大纲第二、三章）', [10, 11, 12])]

HEADER = """# 《景观设计基础》题库 v1.0

> **课程**：13898 景观设计基础｜浙江省自考 环境艺术设计（专科 550106）｜8 学分｜主考 中国美术学院｜专业核心课｜笔试（闭卷）
> **考试口径**：150 分钟 · 满分 100 分 · 60 分及格 · 不许使用计算器 · 题型＝单项选择／判断／填空／解释／简答／论述
> **编制依据**：本课程自编读本 v1.0（12 章）＋自编《考试大纲 v1.0》（§5 组卷蓝图、附录 A 题库结构）
> **规模**：12 章 × 30 题＝**360 题**；每章 单选 10／判断 6／填空 4／解释 4／简答 4／论述 2
> **标注体例**：每题附【答案】【层次】（识记／领会／简单应用／综合应用）【难度】（易／较易／较难／难）【依据】（读本 chN·节号）
> **来源声明**：全部题目取自读本原文；青禾巷口三角地数据（960 ㎡、52 万元、45 天、44 座、12 盏、24 m³ 等）为读本冻结的教学假设，在题中作给定条件使用。**本库不是官方题库**；官方大纲原文落盘后按官方校订。
> **组卷用法**：按大纲 §5 蓝图抽题——单选 20（识记 8／领会 8／应用 4）、判断 10（识记 6／领会 4）、填空 10 空（识记 2／领会 4／应用 4）、解释 4（识记 1／领会 2／应用 1）、简答 4（领会 1／应用 3）、论述 2（综合）；A／B 卷同层同分、同考点不同题。
"""


def short_type(s):
    for k in ('单项选择题', '判断题', '填空题', '解释题', '简答题', '论述题'):
        if k in s:
            return k
    return s


def norm(text):
    """规范化：去行尾空格；清 <br> 与 **；【答案】X（注）→【答案】X＋【解析】注"""
    text = text.replace('<br>', '\n').replace('<br/>', '\n').replace('<br />', '\n')
    text = text.replace('**', '')
    lines = []
    for s in text.splitlines():
        s = s.rstrip()
        s = re.sub(r'^\*\*(\d+-\d+\.)\*\*', r'\1', s)
        m = re.match(r'^【答案】(.*)$', s)
        if m:
            body = m.group(1).strip()
            mm = re.match(r'^([A-D])(?![\u4e00-\u9fff])\s*(.*)$', body)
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
            mj = re.match(r'^([对错])([：:（(。，]|错在|因为)(.*)$', body)
            if mj:
                lines.append(f'【答案】{mj.group(1)}')
                lines.append('【解析】' + (mj.group(2) + mj.group(3)).strip())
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
            chfile = sorted((BASE / '_chapters').glob(f'ch{n:02d}_*.md'))[0]
            ch_title = chfile.read_text(encoding='utf-8').splitlines()[0].lstrip('# ').strip()
            out.append(f'\n### {ch_title}\n')
            itype = ''
            cur = None
            for line in txt.splitlines():
                if line.startswith('#### '):
                    itype = line[5:].strip()
                    itype = short_type(itype)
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
                if mm and cur is not None and 'ans' not in cur:
                    cur['ans'] = mm.group(1).strip()
                mh = re.match(r'^【层次】(.*)$', line)
                if mh and cur is not None and 'lvl' not in cur:
                    cur['lvl'] = mh.group(1).strip()
                md = re.match(r'^【难度】(.*)$', line)
                if md and cur is not None and 'dif' not in cur:
                    cur['dif'] = md.group(1).strip()
                mg = re.match(r'^【依据】(.*)$', line)
                if mg and cur is not None and 'ev' not in cur:
                    cur['ev'] = mg.group(1).strip()
                    rows.append([f'ch{n:02d}', cur['no'], cur.get('type', ''),
                                 cur.get('ans', ''), cur.get('lvl', ''), cur.get('dif', ''), cur['ev']])
                    cur = None
    out.append('\n---\n')
    out.append('\n> 题库说明：单选 4 选 1；判断题干后写"对"或"错"，错题在【解析】指明错在哪；'
               '填空题按空序用顿号分隔答案；解释题给 2—3 句，答案按要点给分；简答题答案分条（①②③），'
               '论述题答案给"论点＋展开＋结合案例＋可引章节"提纲。难度与层次为命题设定值，组卷时按大纲 §5 矩阵配平。\n')
    dst = BASE / '景观设计基础_题库_v1.md'
    dst.write_text('\n'.join(out).strip() + '\n', encoding='utf-8')
    csvp = BASE / '景观设计基础_题库_v1_答案.csv'
    with open(csvp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerows(rows)
    print('题目数', total, '输出', dst.name, dst.stat().st_size, 'bytes; csv', len(rows) - 1, '行')


if __name__ == '__main__':
    main()
