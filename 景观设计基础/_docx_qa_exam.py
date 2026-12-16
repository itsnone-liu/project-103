# -*- coding: utf-8 -*-
"""考务四件 DOCX QA：字数/段/表/图；样卷题号连续；题库题号总量；答案 CSV 行数
用法: python _docx_qa_exam.py
"""
import re, csv
from pathlib import Path
from docx import Document

BASE = Path(r'D:\AI-Teaching-Assistant\output\景观设计基础')
ASM = BASE / '装配'
FILES = ['景观设计基础_考试大纲_自编_v1.docx', '景观设计基础_样卷_v1.docx',
         '景观设计基础_样卷_答案_v1.docx', '景观设计基础_题库_v1.docx']
bad = 0
for f in FILES:
    p = ASM / f
    d = Document(str(p))
    txt = '\n'.join(x.text for x in d.paragraphs)
    tt = '\n'.join(c.text for t in d.tables for row in t.rows for c in row.cells)
    chars = len(re.sub(r'\s', '', txt + tt))
    imgs = len(d.inline_shapes)
    print(f'{f}: {p.stat().st_size:,} B | 段 {len(d.paragraphs)} | 表 {len(d.tables)} | 图 {imgs} | 非空白字符 {chars:,}')
    if chars < 3000 or imgs:
        print('  FAIL 字数或图异常'); bad += 1

# 样卷题号连续性
sp = (BASE / '景观设计基础_样卷_v1.md').read_text(encoding='utf-8')
nums = [int(m.group(1)) for m in re.finditer(r'^\*\*(\d+)\.\*\* ', sp, re.M)]
print('样卷题号', len(nums), nums[0], nums[-1], '连续' if nums == list(range(1, len(nums) + 1)) else '断号')
if nums != list(range(1, len(nums) + 1)):
    bad += 1

# 题库 md 题数
qb = (BASE / '景观设计基础_题库_v1.md').read_text(encoding='utf-8')
qnums = re.findall(r'^(\d+)-(\d+)\. ', qb, re.M)
print('题库题数', len(qnums))
rows = list(csv.reader(open(BASE / '景观设计基础_题库_v1_答案.csv', encoding='utf-8-sig')))
hdr, rows = rows[0], rows[1:]
print('CSV 表头', hdr, '行数', len(rows), '字段数一致', all(len(r) == len(hdr) for r in rows))
if len(rows) != 360 or not all(len(r) == len(hdr) for r in rows):
    bad += 1
print('bad', bad)
