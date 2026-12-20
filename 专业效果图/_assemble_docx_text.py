# -*- coding: utf-8 -*-
"""《专业效果图》（14731）装配脚本 v1.0.0（文本版，无内嵌配图）
输入: _chapters/ch01..ch12.md
输出: 装配/专业效果图_教材读本_v1.0.docx ＋ 装配/专业效果图_读本_v1.0.md（合订）
说明: 《配图位规划》表不入正文（配图在下一版）；体例与 103 装配模板一致。
"""
import re, os, sys, glob
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BASE = r'D:\qjcNetDiskDownload\deepseek-harness\project\103\专业效果图'
CH_DIR = os.path.join(BASE, '_chapters')
OUT_DIR = os.path.join(BASE, '装配')

TITLE = '《专业效果图》'
SUB = '教材读本 v1.0（文本版·配图待配）'
INFO = ('课程代码 14731 · 环境艺术设计（专科 550106）· 专业核心课 · 6 学分\n'
        '当前建设范围：线上教学部分 · 自编教材（按线上教学要求组织）')

INTRO = [
    '本读本为《专业效果图》（课程代码 14731，环境艺术设计专科 550106，专业核心课，6 学分）自编教材，'
    '当前建设范围为线上教学部分。全书按一条"表现工作链"组织 12 章：'
    '认知篇（第 1—4 章，认职能·备工具·立一点·转两点）、'
    '表现篇（第 5—8 章，画圆影网格·从图起线稿·分光与黑白灰·定色彩调子）、'
    '成图篇（第 9—12 章，画六种材质·练马克笔·收成稿与焦点·汇报与交图）。',
    '全书以青禾巷 17 号工作室为主线贯穿（净 5600×4500＝25.20 ㎡、净高 2600、吊顶 2400、层高 2800、梁底 2440、'
    '南窗 1800×1400 台 900、东高窗 1200×1200 台 1400），'
    '以一层小开间（净 6000×4000＝24.00 ㎡、切角 1200×1200、φ1200 采光罩）为对照对象；'
    '七位人物（江晓白、程野、闻笛、高老师、周慧兰、郑师傅、老曹）在 12 章中反复出现；'
    '六次作业（CP1—CP6）构成作业链，每份作业含一张"错例对照"。',
    '全书的"效果图口径包"在 12 章内保持一致：视高 1500、视距 4200、画面线距南墙 1400、两墙夹角 30°／60°、'
    '南窗日光 45° 斜入、马克笔灰阶 3 支＋主色 3 支、纸为 A4 复印纸与 A3 马克纸、'
    '成图时间盒 40 分钟（线稿 15／铺底 15／加深收边 10）。所有尺寸、比例与算式在正文与算例中可复算。',
    '每章含十二部件：开篇故事、本章要解决什么、六个设问小节、线上演示走查、算给你看、先例卡、想一想、'
    '实践任务卡（手绘表现版＋线上提交版）、本章小结、尾注、配图位规划。'
    '其中「线上演示走查」是可直接录成视频的脚本底稿，「线上提交版」指向后续线上练习的交互接口。'
    '配图位规划共 96 幅（8 位／章），本版为文本版，配图在下一版补齐。',
    '本教材按线上教学要求组织：以尺规手绘＋马克笔为教学主线，软件只作校核与加速手段，不作替代；'
    '每章通过线上演示走查、双版任务卡与当堂过闸完成"判读—落笔—交得出"。',
    '人物、场地与情节均为教学虚构；尺寸、比例与价格为教学常用值；'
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
    c = sorted(glob.glob(os.path.join(CH_DIR, 'ch%02d_*.md' % n)))
    if not c:
        print('缺章 ch%02d' % n); sys.exit(1)
    return c[0]


def build_reader_md():
    out = os.path.join(OUT_DIR, '专业效果图_读本_v1.0.md')
    buf = ['# %s 教材读本 v1.0' % TITLE, '', '> ' + SUB.replace('\n', ' '), '', '> ' + INFO.replace('\n', ' ｜ '), '', '## 编写说明', '']
    buf += [p + '\n' for p in INTRO]
    buf += ['## 目录', '']
    for n in range(1, 13):
        buf.append('%d. %s' % (n, open(ch_path(n), encoding='utf-8').readline().lstrip('# ').strip()))
    buf.append('')
    for n in range(1, 13):
        buf.append('---\n')
        buf.append(open(ch_path(n), encoding='utf-8').read().rstrip() + '\n')
    open(out, 'w', encoding='utf-8').write('\n'.join(buf))
    print('已保存:', out, os.path.getsize(out), 'bytes')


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
    out = os.path.join(OUT_DIR, '专业效果图_教材读本_v1.0.docx')
    doc.save(out)
    print('已保存:', out, os.path.getsize(out), 'bytes')


if __name__ == '__main__':
    os.makedirs(OUT_DIR, exist_ok=True)
    build_reader_md()
    build_reader()
