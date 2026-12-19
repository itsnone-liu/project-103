# -*- coding: utf-8 -*-
"""《专业制图》（14733）装配脚本 v1.0.0（文本版，无内嵌配图）
输入: _chapters/ch01..ch12.md
输出: 装配/专业制图_教材读本_v1.0.docx
说明: 《配图位规划》表不入正文（配图在下一版）；体例与 103 装配模板一致。
"""
import re, os, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BASE = r'D:\qjcNetDiskDownload\deepseek-harness\project\103\专业制图'
CH_DIR = os.path.join(BASE, '_chapters')
OUT_DIR = os.path.join(BASE, '装配')

TITLE = '《专业制图》'
SUB = '教材读本 v1.0（文本版·配图待配）'
INFO = ('课程代码 14733 · 环境艺术设计（专科 550106）· 专业核心课 · 6 学分 · 学校自主考核课程\n'
        '当前建设范围：线上教学部分 · 自编教材（按一般制图教学要求与线上教学特点组织）')

INTRO = [
    '本读本为《专业制图》（课程代码 14733，环境艺术设计专科 550106，专业核心课，6 学分，学校自主考核课程）自编教材，'
    '当前建设范围为线上教学部分。全书按一条"出图工作链"组织 12 章：认知篇（第 1—4 章，认图·铺纸·立规矩·量到底）、'
    '表达篇（第 5—8 章，压成二维·摊平看·切开看·读懂房子）、'
    '施工篇（第 9—12 章，画平面·画立面与详图·画室内·编成一套交出去）。',
    '全书以青禾巷 17 号二层文具工作室为主线贯穿（净 5600×4500＝25.20 ㎡、净高 2600、外墙 240、'
    '南窗 1800×1400），以一层沿街小开间（净 6000×4000＝24.00 ㎡）为投影与轴测练习对象；'
    '七位人物（江晓白、程野、闻笛、高老师、周慧兰、郑师傅、老曹）在 12 章中反复出现；'
    '六次作业（CP1—CP6）与 12 张线上交互练习卡（L01—L12）构成作业链，每份作业含一张"错例对照"。',
    '每章含十二部件：开篇故事、本章要解决什么、六个设问小节、线上演示走查、算给你看、先例卡、想一想、'
    '实践任务卡（线下尺规手绘版＋线上交互版）、本章小结、尾注、配图位规划。'
    '其中「线上演示走查」是可直接录成视频的脚本底稿，「线上交互版」指向本章对应的交互卡。'
    '配图位规划共 96 幅（B 类流程操作约 40%，A 类概念示意约 30%，C 类图版模拟约 15%，F 类数据图表约 15%），'
    '本版为文本版，配图在下一版补齐。',
    '本教材按一般制图教学要求与线上教学特点组织：图幅采用 A 系列（主图 A3 420×297，图框内净 385×277；判读卡 A4），'
    '比例用常用比例系列；以尺规手绘为教学主线，CAD 为可选加速工具，不强制使用；'
    '每章通过线上演示走查、交互卡与双版任务卡完成"判读—落笔—交付"。',
    '人物、场地与情节均为教学虚构；尺寸、比例与价格为教学常用值；规范数值以现行标准与现场实测为准；'
    '课程身份信息以学校教学文件为准；本教材不绑定任何地区性教学要求或外部评价口径。',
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
    out = os.path.join(OUT_DIR, '专业制图_教材读本_v1.0.docx')
    doc.save(out)
    print('已保存:', out, os.path.getsize(out), 'bytes')


if __name__ == '__main__':
    os.makedirs(OUT_DIR, exist_ok=True)
    build_reader()
