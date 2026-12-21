# -*- coding: utf-8 -*-
r"""《模型制作》教师手册装配 v1.0
输入: _manual/_总纲.md（总纲 12 节）＋ _manual/ch01..ch12.md（12 章六栏条目）
输出: 装配/模型制作_教师手册_v1.0.docx ＋ 装配/模型制作_教师手册_v1.0.md（合册）
运行: D:\ComfyUI_windows_portable\python_embeded\python.exe -X utf8 _assemble_docx_manual.py
"""
import re, os, glob
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BASE = os.path.dirname(os.path.abspath(__file__))
MANUAL = os.path.join(BASE, '_manual')
OUT_DIR = os.path.join(BASE, '装配')
OUT = os.path.join(OUT_DIR, '模型制作_教师手册_v1.0.docx')
OUT_MD = os.path.join(OUT_DIR, '模型制作_教师手册_v1.0.md')

TITLE = '《模型制作》教师手册'
SUB = 'v1.0'
INFO = ('课程代码 05420 · 环境艺术设计（专科 550106）· 浙江省高等教育自学考试 · 推荐选考课 · 6 学分 · 笔试课\n'
        '自编读本（《模型制作：从图纸到成模的工序语言》12 章＋96 配图）配套教师用书\n'
        '总纲 12 节 ＋ 第 1—12 章六栏条目')


def add_runs(par, text, size=10.5):
    for p in re.split(r'(\*\*.+?\*\*)', text):
        if not p:
            continue
        if p.startswith('**') and p.endswith('**'):
            r = par.add_run(p[2:-2]); r.bold = True
        else:
            r = par.add_run(p)
        r.font.name = 'Microsoft YaHei'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
        r.font.size = Pt(size)


def flush_table(doc, rows):
    if not rows:
        return
    header = [c.strip() for c in rows[0].strip().strip('|').split('|')]
    body = [[c.strip() for c in row.strip().strip('|').split('|')] for row in rows[2:]] if len(rows) > 2 else []
    t = doc.add_table(rows=1, cols=len(header))
    t.style = 'Table Grid'
    for i, h in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        r = p.add_run(h); r.bold = True; r.font.size = Pt(9)
        r.font.name = 'Microsoft YaHei'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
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
        if not s.strip():
            continue
        if s.startswith('# '):
            doc.add_heading(s[2:].strip(), level=1)
        elif s.startswith('## '):
            doc.add_heading(s[3:].strip(), level=2)
        elif s.startswith('### '):
            doc.add_heading(s[4:].strip(), level=3)
        elif s.startswith('> '):
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.6)
            add_runs(p, s[2:].strip())
        elif re.match(r'^\d+\. ', s):
            p = doc.add_paragraph(style='List Number')
            add_runs(p, re.sub(r'^\d+\. ', '', s))
        elif s.startswith('- ') or s.startswith('* '):
            p = doc.add_paragraph(style='List Bullet')
            add_runs(p, s[2:])
        elif s.strip() == '---':
            continue
        else:
            p = doc.add_paragraph()
            add_runs(p, s)
    if in_table:
        flush_table(doc, table_buf)


def new_doc():
    doc = Document()
    style = doc.styles['Normal']
    style.font.name = 'Microsoft YaHei'
    style.font.size = Pt(10.5)
    style._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
    for lvl, sz in (('Heading 1', 20), ('Heading 2', 15), ('Heading 3', 12.5)):
        st = doc.styles[lvl]
        st.font.size = Pt(sz)
        st.font.name = 'Microsoft YaHei'
        st._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
        st.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
    return doc


def title_page(doc):
    for text, sz, bold in ((TITLE, 26, True), (SUB, 16, False), (INFO, 11, False)):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text); r.bold = bold; r.font.size = Pt(sz)
        r.font.name = 'Microsoft YaHei'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
    doc.add_page_break()


def build_merged_md():
    parts = []
    z = open(os.path.join(MANUAL, '_总纲.md'), encoding='utf-8').read().rstrip()
    parts.append(z)
    for n in range(1, 13):
        p = os.path.join(MANUAL, 'ch%02d.md' % n)
        parts.append(open(p, encoding='utf-8').read().rstrip())
    merged = ('---\n\n'.join(parts)) + '\n'
    open(OUT_MD, 'w', encoding='utf-8', newline='\n').write(merged)
    return len(merged)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    doc = new_doc()
    title_page(doc)
    render_md(doc, os.path.join(MANUAL, '_总纲.md'))
    doc.add_page_break()
    for n in range(1, 13):
        fs = sorted(glob.glob(os.path.join(MANUAL, 'ch%02d.md' % n)))
        if not fs:
            print('缺 ch%02d' % n); continue
        print('渲染', os.path.basename(fs[0]))
        render_md(doc, fs[0])
        if n < 12:
            doc.add_page_break()
    doc.save(OUT)
    print('已保存:', OUT, os.path.getsize(OUT), 'bytes')
    m = build_merged_md()
    print('合册 md:', OUT_MD, os.path.getsize(OUT_MD), 'bytes（字符 %d）' % m)


if __name__ == '__main__':
    main()
