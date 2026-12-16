# -*- coding: utf-8 -*-
"""考务四件 DOCX 装配 v1.0（考试大纲／样卷／样卷答案／题库）
用法: python _assemble_docx_exam.py
输出: 装配/景观设计基础_考试大纲_自编_v1.docx
      装配/景观设计基础_样卷_v1.docx
      装配/景观设计基础_样卷_答案_v1.docx
      装配/景观设计基础_题库_v1.docx
"""
import os, re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BASE = r'D:\AI-Teaching-Assistant\output\景观设计基础'
OUT_DIR = os.path.join(BASE, '装配')
CJK = '思源黑体'


def set_cjk(el, font=CJK):
    el.font.name = 'Microsoft YaHei'
    el._element.rPr.rFonts.set(qn('w:eastAsia'), font)


def add_runs(par, text, size=10.5):
    parts = re.split(r'(\*\*.+?\*\*)', text)
    for p in parts:
        if not p:
            continue
        if p.startswith('**') and p.endswith('**'):
            r = par.add_run(p[2:-2]); r.bold = True
        else:
            r = par.add_run(p)
        r.font.name = 'Microsoft YaHei'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), CJK)
        r.font.size = Pt(size)


def flush_table(doc, rows):
    if not rows:
        return
    header = [c.strip() for c in rows[0].strip().strip('|').split('|')]
    body = [[c.strip() for c in row.strip().strip('|').split('|')]
            for row in rows[2:]] if len(rows) > 2 else []
    t = doc.add_table(rows=1, cols=len(header))
    t.style = 'Table Grid'
    for i, h in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ''
        r = cell.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(9)
        r.font.name = 'Microsoft YaHei'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), CJK)
    for brow in body:
        cells = t.add_row().cells
        for i, v in enumerate(brow[:len(header)]):
            cells[i].text = ''
            add_runs(cells[i].paragraphs[0], v, 9)


def render_md(doc, path):
    lines = open(path, encoding='utf-8').read().splitlines()
    table_buf, in_table = [], False
    for s in lines:
        s = s.rstrip()
        if s.startswith('|'):
            in_table = True
            table_buf.append(s)
            continue
        if in_table:
            flush_table(doc, table_buf); table_buf, in_table = [], False
        if not s.strip() or s.strip() == '---':
            continue
        if s.startswith('# '):
            doc.add_heading(s[2:].strip(), level=1)
        elif s.startswith('## '):
            doc.add_heading(s[3:].strip(), level=2)
        elif s.startswith('### '):
            doc.add_heading(s[4:].strip(), level=3)
        elif s.startswith('#### '):
            doc.add_heading(s[5:].strip(), level=4)
        elif s.startswith('> '):
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.6)
            add_runs(p, s[2:].strip(), 9.5)
        elif re.match(r'^\d+\. ', s):
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.6)
            add_runs(p, s)
        elif s.startswith('- ') or s.startswith('* '):
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.6)
            add_runs(p, s[2:])
        else:
            p = doc.add_paragraph()
            add_runs(p, s)
    if in_table:
        flush_table(doc, table_buf)


def new_doc():
    doc = Document()
    st = doc.styles['Normal']
    st.font.name = 'Microsoft YaHei'
    st.font.size = Pt(10.5)
    st._element.rPr.rFonts.set(qn('w:eastAsia'), CJK)
    for lvl, sz in (('Heading 1', 19), ('Heading 2', 14.5), ('Heading 3', 12.5), ('Heading 4', 11.5)):
        h = doc.styles[lvl]
        h.font.size = Pt(sz); h.font.name = 'Microsoft YaHei'
        h._element.rPr.rFonts.set(qn('w:eastAsia'), CJK)
        h.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
    return doc


def title_page(doc, sub, info):
    for text, size, bold in (('《景观设计基础》', 24, True), (sub, 15, False), (info, 10.5, False)):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text); r.bold = bold; r.font.size = Pt(size)
        r.font.name = 'Microsoft YaHei'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), CJK)
    doc.add_page_break()


JOBS = [
    ('景观设计基础_考试大纲_自编_v1.md', '景观设计基础_考试大纲_自编_v1.docx', '考试大纲（自编 · 教学版 v1.0）',
     '课程代码 13898 · 环境艺术设计（专科 550106）· 8 学分 · 专业核心课\n主考院校：中国美术学院 · 笔试（闭卷）150 分钟 · 满分 100 分'),
    ('景观设计基础_样卷_v1.md', '景观设计基础_样卷_v1.docx', '考试样卷 v1.0',
     '课程代码 13898 · 环境艺术设计（专科 550106）· 8 学分 · 专业核心课\n笔试闭卷 150 分钟 · 满分 100 分 · 60 分及格 · 自编模拟样卷'),
    ('景观设计基础_样卷_答案_v1.md', '景观设计基础_样卷_答案_v1.docx', '样卷参考答案与评分要点 v1.0',
     '课程代码 13898 · 环境艺术设计（专科 550106）· 专业核心课\n答案＋要点＋评分细则＋蓝图对照（教师用）'),
    ('景观设计基础_题库_v1.md', '景观设计基础_题库_v1.docx', '题库 v1.0（360 题 · 12 章）',
     '课程代码 13898 · 环境艺术设计（专科 550106）· 8 学分 · 专业核心课\n单选 120／判断 72／填空 48／解释 48／简答 48／论述 24'),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for src, dst, sub, info in JOBS:
        sp = os.path.join(BASE, src)
        if not os.path.exists(sp):
            print('缺源文件', src); continue
        doc = new_doc()
        title_page(doc, sub, info)
        render_md(doc, sp)
        out = os.path.join(OUT_DIR, dst)
        doc.save(out)
        print('已保存:', dst, os.path.getsize(out), 'bytes', flush=True)


if __name__ == '__main__':
    main()
