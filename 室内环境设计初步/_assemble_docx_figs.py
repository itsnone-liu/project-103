# -*- coding: utf-8 -*-
"""《室内环境设计初步》装配 v1.1（配图 96 幅·图随文走）
输入: chNN_*.md（12 章）+ _figures/png/fig-NN-MM.png（96 幅）
输出: 装配/室内环境设计初步_教材读本_v1.1_配图96幅.docx
规则: 配图按"内容关键词 × 小节正文"最大重合落位，插在该小节末尾；《配图位规划》表不入正文。
"""
import re, os, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BASE = r'D:\AI-Teaching-Assistant\output\室内环境设计初步'
PNG_DIR = os.path.join(BASE, '_figures', 'png')
OUT = os.path.join(BASE, '装配', '室内环境设计初步_教材读本_v1.1_配图96幅.docx')
SUB = '教材读本 v1.1（配图 96 幅·图随文走）'
INFO = ('课程代码 03820 · 环境艺术设计（专科）· 7 学分 · 实践课\n'
        '主考院校：中国美术学院 · 推荐选考课 · 自编教材')

ROW_RE = re.compile(r'^\| (fig-(\d+)-(\d+)) \| ([^|]+?) \| (.+?) \| (.+?) \|$')


def norm_cls(s):
    s = s.strip()
    if s in ('A', 'B', 'C', 'F'):
        return s
    if '模拟图版' in s or 'C 类' in s or 'C类' in s or '图版' in s:
        return 'C'
    if '地图' in s or '平面' in s or '图解' in s:
        return 'B'
    if '数据' in s or '图表' in s or '面积' in s or '饼图' in s:
        return 'F'
    return 'A'


CLASS_FIX = {
    'fig-07-01': 'A', 'fig-07-02': 'A', 'fig-07-03': 'F', 'fig-07-04': 'C',
    'fig-07-05': 'A', 'fig-07-06': 'B', 'fig-07-07': 'B', 'fig-07-08': 'F',
    'fig-10-01': 'A', 'fig-10-02': 'B', 'fig-10-03': 'A', 'fig-10-04': 'F',
    'fig-10-05': 'A', 'fig-10-06': 'A', 'fig-10-07': 'B', 'fig-10-08': 'C',
}


def bigrams(s):
    s = re.sub(r'[\s，。、；：""''（）()·—…\-|/]', '', s)
    return {s[i:i + 2] for i in range(len(s) - 1)}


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
        c = t.rows[0].cells[i]; c.text = ''
        p = c.paragraphs[0]
        r = p.add_run(h); r.bold = True; r.font.size = Pt(9)
        r.font.name = 'Microsoft YaHei'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
    for brow in body:
        cells = t.add_row().cells
        for i, v in enumerate(brow[:len(header)]):
            cells[i].text = ''
            add_runs(cells[i].paragraphs[0], v, 9)


def embed_figs(doc, figs):
    for fid, cls, content in figs:
        png = os.path.join(PNG_DIR, fid + '.png')
        if os.path.exists(png):
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(png, width=Cm(15.2))
            cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = cap.add_run(f'{fid} · {cls}类　{content}')
            r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
            r.font.name = 'Microsoft YaHei'
            r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
        else:
            miss = doc.add_paragraph(f'[缺图 {fid}]')
            miss.runs[0].font.color.rgb = RGBColor(0xC0, 0x39, 0x2B)


def plan_sections(lines):
    """返回 [(起始行, 标题, 正文行列表)]，仅 ## 级别小节，排除配图位规划。"""
    idx = [(i, l[3:].strip()) for i, l in enumerate(lines) if l.startswith('## ')]
    idx = [x for x in idx if not x[1].startswith('配图位规划')]
    figplan = next((i for i, l in enumerate(lines) if l.startswith('## 配图位规划')), len(lines))
    idx.append((figplan, '__END__'))
    secs = []
    for k in range(len(idx) - 1):
        a, title = idx[k]
        b = idx[k + 1][0]
        secs.append((a, title, lines[a:b]))
    return secs


def assign(lls):
    """把 8 幅图按关键词重合分到小节（每幅一个最佳小节，不重复占位可多幅同节）。"""
    secs = plan_sections(lls)
    inserts = {}
    for fid, cls, content, intent in lls:
        key = bigrams(content + ' ' + intent)
        best, bestscore = None, -1
        for a, title, body in secs:
            if title.startswith('尾注') or title.startswith('配图位规划'):
                continue
            t = bigrams(' '.join(body))
            score = len(key & t) + 2 * len(bigrams(title) & key)
            if score > bestscore:
                best, bestscore = a, score
        inserts.setdefault(best, []).append((fid, cls, content))
    return inserts


def load_chapter(n):
    cand = [f for f in os.listdir(BASE) if f.startswith('ch%02d_' % n) and f.endswith('.md')]
    path = os.path.join(BASE, cand[0])
    lines = open(path, encoding='utf-8').read().splitlines()
    figs = []
    in_plan = False
    for l in lines:
        if l.startswith('## 配图位规划'):
            in_plan = True
        elif l.startswith('## ') or l.startswith('# '):
            in_plan = False
        if in_plan:
            m = ROW_RE.match(l)
            if m:
                figs.append((m.group(1), CLASS_FIX.get(m.group(1), norm_cls(m.group(4))),
                             m.group(5), m.group(6)))
    return path, lines, figs


def render_chapter(doc, n):
    path, lines, figs = load_chapter(n)
    if len(figs) != 8:
        print('!! 配图位异常', path, len(figs)); sys.exit(1)
    # 转成 (id, cls, content, intent) 四元组给 assign 用
    inserts = {}
    secs = plan_sections(lines)
    for fid, cls, content, intent in figs:
        key = bigrams(content + ' ' + intent)
        best, bestscore = None, -1
        for a, title, body in secs:
            if title.startswith('尾注'):
                continue
            score = len(key & bigrams(' '.join(body))) + 2 * len(bigrams(title) & key)
            if score > bestscore:
                best, bestscore = a + len(body), score  # 落在该小节末尾（下一标题之前）
        inserts.setdefault(best, []).append((fid, cls, content))
    end_of_body = next((i for i, l in enumerate(lines) if l.startswith('## 配图位规划')), len(lines))
    table_buf, in_table = [], False
    for i, line in enumerate(lines):
        if i in inserts:
            if in_table:
                flush_table(doc, table_buf); table_buf, in_table = [], False
            embed_figs(doc, inserts[i])
        if i >= end_of_body:
            break
        s = line.rstrip()
        if s.startswith('|'):
            in_table = True; table_buf.append(s); continue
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
            add_runs(doc.add_paragraph(style='List Number'), re.sub(r'^\d+\. ', '', s))
        elif s.startswith('- ') or s.startswith('* '):
            add_runs(doc.add_paragraph(style='List Bullet'), s[2:])
        elif s.strip() == '---':
            continue
        else:
            add_runs(doc.add_paragraph(), s)
    if in_table:
        flush_table(doc, table_buf)
    if end_of_body in inserts:  # 落到文末的图
        embed_figs(doc, inserts[end_of_body])
    return path


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc = Document()
    st = doc.styles['Normal']; st.font.name = 'Microsoft YaHei'; st.font.size = Pt(10.5)
    st._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
    for lvl, sz in (('Heading 1', 20), ('Heading 2', 15), ('Heading 3', 12.5)):
        s2 = doc.styles[lvl]; s2.font.size = Pt(sz); s2.font.name = 'Microsoft YaHei'
        s2._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
        s2.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
    for text, sz, bold in (('《室内环境设计初步》', 26, True), (SUB, 16, False), (INFO, 11, False)):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text); r.bold = bold; r.font.size = Pt(sz)
        r.font.name = 'Microsoft YaHei'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
    doc.add_page_break()
    doc.add_heading('编写说明', level=1)
    for para in [
        '本读本为《室内环境设计初步》（课程代码 03820，环境艺术设计专科，7 学分，实践课）自编教材，'
        '按"从任务书到方案册"一条线组织 12 章：认知篇（第 1—4 章）、要素篇（第 5—10 章）、交付篇（第 11—12 章）。',
        '全书以青禾巷社区咖啡＋自习店（室内 89.4 平方米，外摆 30 平方米）为贯穿案例，七位人物（江晓白、程野、闻笛、'
        '高老师、周慧兰、郑师傅、老曹）在 12 章中反复出现；六次作业（CP1—CP6）与 12 页 A3 方案册构成作业链。',
        '每章含十二部件，配图位规划 8 幅、全书 96 幅（A 概念示意／B 流程操作／C 图版模拟／F 数据图表），'
        '本版按各幅主题插到对应小节末尾（图随文走）；C 类图版均为模拟图版，非实拍。',
        '人物、店铺与情节均为教学虚构；尺寸与价格为教学常用值；工程数值以现行规范、厂家技术资料与现场实测为准。',
    ]:
        add_runs(doc.add_paragraph(), para)
    doc.add_page_break()
    doc.add_heading('目录', level=1)
    for n in range(1, 13):
        cand = [f for f in os.listdir(BASE) if f.startswith('ch%02d_' % n) and f.endswith('.md')]
        title = open(os.path.join(BASE, cand[0]), encoding='utf-8').readline().lstrip('# ').strip()
        add_runs(doc.add_paragraph(), title)
    doc.add_page_break()
    for n in range(1, 13):
        p = render_chapter(doc, n)
        print('渲染', os.path.basename(p))
        if n < 12:
            doc.add_page_break()
    n_pic = len(doc.inline_shapes)
    n_cap = sum(1 for para in doc.paragraphs for r in para.runs
                if re.match(r'^fig-\d+-\d+ · [ABCF]类', r.text or ''))
    print('核验: 内嵌图 %d / 图注 %d' % (n_pic, n_cap))
    if n_pic != 96 or n_cap != 96:
        print('!! 数量异常，中止保存'); sys.exit(1)
    doc.save(OUT)
    print('已保存:', OUT, os.path.getsize(OUT), 'bytes')


if __name__ == '__main__':
    main()
