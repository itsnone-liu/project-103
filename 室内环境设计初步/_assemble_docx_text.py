# -*- coding: utf-8 -*-
"""《室内环境设计初步》（03820）装配脚本 v1.0.0（文本版，无内嵌配图）
输入: ch01..ch12.md ；教师手册_v1.md + _manual/ch01..ch12.md
输出: 装配/室内环境设计初步_教材读本_v1.0.docx
      装配/室内环境设计初步_教师手册_v1.0.docx
说明: 《配图位规划》表不入正文（配图态在下一版）；其余体例与 103 装配模板一致。
"""
import re, os, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BASE = r'D:\AI-Teaching-Assistant\output\室内环境设计初步'
OUT_DIR = os.path.join(BASE, '装配')

TITLE = '《室内环境设计初步》'
SUB = '教材读本 v1.0（文本版·配图待配）'
INFO = ('课程代码 03820 · 环境艺术设计（专科）· 7 学分 · 实践课\n'
        '主考院校：中国美术学院 · 推荐选考课 · 自编教材')
INFO_MANUAL = ('课程代码 03820 · 环境艺术设计（专科）· 7 学分 · 实践课\n'
               '教师手册 v1.0（总纲＋12 章六栏）')

HEAD_RE = re.compile(r'^(#{1,3})\s+(.*)$')


def set_cjk(run_or_style, font='思源黑体'):
    rPr = run_or_style.font
    if rPr.element.rPr is not None:
        rPr.element.rPr.rFonts.set(qn('w:eastAsia'), font)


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
            p = cells[i].paragraphs[0]
            add_runs(p, v, 9)


def render_md(doc, path, skip_figplan=True):
    lines = open(path, encoding='utf-8').read().splitlines()
    body_end = len(lines)
    if skip_figplan:
        for i, s in enumerate(lines):
            if s.startswith('## 配图位规划'):
                body_end = i
                break
    table_buf, in_table = [], False
    i = 0
    while i < body_end:
        s = lines[i].rstrip()
        i += 1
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


def title_page(doc, sub, info):
    t1 = doc.add_paragraph(); t1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t1.add_run(TITLE); r.bold = True; r.font.size = Pt(26)
    r.font.name = 'Microsoft YaHei'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
    t2 = doc.add_paragraph(); t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t2.add_run(sub); r.font.size = Pt(16)
    r.font.name = 'Microsoft YaHei'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
    t3 = doc.add_paragraph(); t3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t3.add_run(info); r.font.size = Pt(11)
    r.font.name = 'Microsoft YaHei'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
    doc.add_page_break()


def build_reader():
    doc = new_doc()
    title_page(doc, SUB, INFO)
    # 编写说明
    doc.add_heading('编写说明', level=1)
    for para in [
        '本读本为《室内环境设计初步》（课程代码 03820，环境艺术设计专科，7 学分，实践课）自编教材，'
        '按"从任务书到方案册"的一条线组织 12 章：认知篇（第 1—4 章）、要素篇（第 5—10 章）、交付篇（第 11—12 章）。',
        '全书以青禾巷社区咖啡＋自习店（室内 89.4 平方米，外摆 30 平方米）为贯穿案例，七位人物（江晓白、程野、闻笛、'
        '高老师、周慧兰、郑师傅、老曹）在 12 章中反复出现；六次作业（CP1—CP6）与 12 页 A3 方案册构成作业链。',
        '每章含十二部件：开篇故事、本章要解决什么、六个设问小节、设计实训走查、算给你看、先例卡、想一想、'
        '实践任务卡（基础版＋进阶版）、本章小结、尾注、配图位规划。配图位规划共 96 幅，本版为文本版，配图在下一版补齐。',
        '人物、店铺与情节均为教学虚构；尺寸与价格为教学常用值；工程数值以现行规范、厂家技术资料与现场实测为准。',
    ]:
        p = doc.add_paragraph()
        add_runs(p, para)
    doc.add_page_break()
    # 目录（静态页）
    doc.add_heading('目录', level=1)
    for n in range(1, 13):
        path = os.path.join(BASE, 'ch%02d' % n)
        cand = [f for f in os.listdir(BASE) if f.startswith('ch%02d_' % n) and f.endswith('.md')]
        if not cand:
            print('缺章 ch%02d' % n); sys.exit(1)
        title = open(os.path.join(BASE, cand[0]), encoding='utf-8').readline().lstrip('# ').strip()
        p = doc.add_paragraph()
        add_runs(p, title)
    doc.add_page_break()
    for n in range(1, 13):
        cand = [f for f in os.listdir(BASE) if f.startswith('ch%02d_' % n) and f.endswith('.md')]
        print('渲染', cand[0])
        render_md(doc, os.path.join(BASE, cand[0]))
        if n < 12:
            doc.add_page_break()
    out = os.path.join(OUT_DIR, '室内环境设计初步_教材读本_v1.0.docx')
    doc.save(out)
    print('已保存:', out, os.path.getsize(out), 'bytes')


def build_manual():
    doc = new_doc()
    title_page(doc, '教师手册 v1.0（总纲＋12 章六栏）', INFO_MANUAL)
    doc.add_heading('使用说明', level=1)
    for para in [
        '本手册与读本配套：总纲给课程定位、学时、CP1—CP6 检查点、考核与评分量规；'
        '分章条目按六栏展开——教学目标（对应考核要求）、重点与难点、课堂活动建议、参考答案要点、常见失误与纠正、评分建议。',
        '六栏中的数字与读本一致；凡"教学常用值"的表述，规则同读本尾注：以现行规范、厂家资料与现场实测为准。',
    ]:
        p = doc.add_paragraph()
        add_runs(p, para)
    doc.add_page_break()
    # 总纲
    render_md(doc, os.path.join(BASE, '教师手册_v1.md'))
    doc.add_page_break()
    for n in range(1, 13):
        p = os.path.join(BASE, '_manual', 'ch%02d.md' % n)
        if not os.path.exists(p):
            print('缺分章条目:', p); sys.exit(1)
        print('渲染手册 ch%02d' % n)
        render_md(doc, p)
        if n < 12:
            doc.add_page_break()
    out = os.path.join(OUT_DIR, '室内环境设计初步_教师手册_v1.0.docx')
    doc.save(out)
    print('已保存:', out, os.path.getsize(out), 'bytes')


if __name__ == '__main__':
    os.makedirs(OUT_DIR, exist_ok=True)
    build_reader()
    build_manual()
