# -*- coding: utf-8 -*-
"""《模型制作》（05420）装配脚本 v1.0.0（文本版，无内嵌配图）
输入: _chapters/ch01..ch12.md
输出: 装配/模型制作_教材读本_v1.0.docx
说明: 《配图位规划》表不入正文（配图在下一版）；体例与 103 装配模板一致。
"""
import re, os, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BASE = r'D:\AI-Teaching-Assistant\output\模型制作'
CH_DIR = r'D:\qjcNetDiskDownload\deepseek-harness\project\103\模型制作\_chapters'
OUT_DIR = os.path.join(BASE, '装配')

TITLE = '《模型制作》'
SUB = '教材读本 v1.0（文本版·配图待配）'
INFO = ('课程代码 05420 · 环境艺术设计（专科 550106）· 6 学分 · 推荐选考课（笔试）\n'
        '主考院校：中国美术学院 · 自编教材（对齐《环境艺术模型制作》知识域）')

INTRO = [
    '本读本为《模型制作》（课程代码 05420，环境艺术设计专科 550106，6 学分，推荐选考课，笔试考核）自编教材，'
    '按"从认知到交付"一条线组织 12 章：认知篇（第 1—4 章）、材料与工艺篇（第 5—9 章）、制作与交付篇（第 10—12 章）。',
    '全书以青禾巷社区咖啡＋自习店改造为一案三模贯穿：甲模 1:100 地形研究模（40 元·16 小时）、'
    '乙模 1:50 单体表现模（100 元·8 小时）、丙模 1:25 室内剖切表现模（120 元·40 小时）；'
    '七位人物（江晓白、程野、闻笛、高老师、周慧兰、郑师傅、老曹）在 12 章中反复出现；'
    '六次作业（CP1—CP6，CP6 无线上答辩）与 12 张线上交互练习卡（L01—L12）构成作业链。',
    '每章含十二部件：开篇故事、本章要解决什么、六个设问小节、工序演示走查、算给你看、先例卡、想一想、'
    '实践任务卡（线下动手版＋线上交互版）、本章小结、尾注、配图位规划。配图位规划共 96 幅'
    '（A 概念示意 24／B 流程与工序分解 38／C 图版模拟 19／F 数据图表 15），本版为文本版，配图在下一版补齐。',
    '人物、店铺与情节均为教学虚构；尺寸与价格为教学常用值；工艺参数以厂家技术资料与现场试切为准；'
    '课程身份信息已核实，考试口径以浙江省教育考试院公布为准。',
]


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


def ch_path(n):
    import glob
    c = sorted(glob.glob(os.path.join(CH_DIR, 'ch%02d_*.md' % n)))
    if not c:
        print('缺章 ch%02d' % n); sys.exit(1)
    return c[0]


def build_reader():
    doc = new_doc()
    title_page(doc, SUB, INFO)
    doc.add_heading('编写说明', level=1)
    for para in INTRO:
        add_runs(doc.add_paragraph(), para)
    doc.add_page_break()
    doc.add_heading('目录', level=1)
    for n in range(1, 13):
        title = open(ch_path(n), encoding='utf-8').readline().lstrip('# ').strip()
        add_runs(doc.add_paragraph(), title)
    doc.add_page_break()
    for n in range(1, 13):
        p = ch_path(n)
        print('渲染', os.path.basename(p))
        render_md(doc, p)
        if n < 12:
            doc.add_page_break()
    out = os.path.join(OUT_DIR, '模型制作_教材读本_v1.0.docx')
    doc.save(out)
    print('已保存:', out, os.path.getsize(out), 'bytes')


if __name__ == '__main__':
    os.makedirs(OUT_DIR, exist_ok=True)
    build_reader()
