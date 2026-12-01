# -*- coding: utf-8 -*-
"""《计算机辅助设计（环境设计）》教材读本装配脚本 v0.1.1
输入: _chapters/ch01..ch12.md + _figures/png/fig-N-M.png (96 幅)
输出: 装配/计算机辅助设计_教材读本_v0.1.1_配图96幅.docx
规则(v0.1.1): 配图按各章语义锚点插入正文（图随文走）——每幅图插在其主题
小节的末尾；不再章末堆图；《配图位规划》表只作落位依据，不入正文。
锚点 FIG_ANCHOR: fig → 该图所属小节标题前缀（## 或 ### 均可，取节末落位）。
"""
import re, sys, os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BASE = r'D:\AI-Teaching-Assistant\output\计算机辅助设计'
CH_DIR = os.path.join(BASE, '_chapters')
PNG_DIR = os.path.join(BASE, '_figures', 'png')
OUT_DIR = os.path.join(BASE, '装配')
OUT = os.path.join(OUT_DIR, '计算机辅助设计_教材读本_v0.1.1_配图96幅.docx')

# ---- 96 幅图随文走落位表（fig → 所属小节标题前缀） ----
FIG_ANCHOR = {
    # ch01
    'fig-1-1': '1.1', 'fig-1-2': '1.3', 'fig-1-3': '例证走查',
    'fig-1-4': '算例一', 'fig-1-5': '1.4', 'fig-1-6': '1.5',
    'fig-1-7': '1.6', 'fig-1-8': '实践任务卡',
    # ch02
    'fig-2-1': '2.1', 'fig-2-8': '2.1', 'fig-2-2': '2.2', 'fig-2-3': '2.2',
    'fig-2-5': '2.3', 'fig-2-6': '2.3', 'fig-2-4': '2.4', 'fig-2-7': '2.5',
    # ch03
    'fig-3-2': '3.1', 'fig-3-1': '3.2', 'fig-3-4': '3.4', 'fig-3-8': '3.4',
    'fig-3-5': '3.5', 'fig-3-7': '3.5', 'fig-3-3': '算例一', 'fig-3-6': '算例二',
    # ch04
    'fig-4-1': '4.1', 'fig-4-2': '4.2', 'fig-4-3': '4.2', 'fig-4-4': '4.2',
    'fig-4-5': '4.3', 'fig-4-6': '算例二', 'fig-4-7': '4.4', 'fig-4-8': '4.5',
    # ch05
    'fig-5-1': '5.1', 'fig-5-3': '5.2', 'fig-5-2': '5.3', 'fig-5-7': '5.4',
    'fig-5-6': '5.5', 'fig-5-5': '例证走查', 'fig-5-4': '算例一', 'fig-5-8': '算例二',
    # ch06
    'fig-6-1': '6.1', 'fig-6-2': '6.1', 'fig-6-3': '6.2', 'fig-6-4': '算例二',
    'fig-6-5': '6.3', 'fig-6-6': '6.4', 'fig-6-7': '6.5', 'fig-6-8': '6.5',
    # ch07
    'fig-7-1': '7.1', 'fig-7-2': '7.2', 'fig-7-8': '7.2', 'fig-7-5': '7.3',
    'fig-7-6': '7.4', 'fig-7-3': '7.5', 'fig-7-4': '算例一', 'fig-7-7': '算例二',
    # ch08
    'fig-8-1': '8.1', 'fig-8-2': '8.2', 'fig-8-3': '8.2', 'fig-8-4': '8.3',
    'fig-8-7': '8.4', 'fig-8-5': '算例二', 'fig-8-6': '8.5', 'fig-8-8': '例证走查',
    # ch09
    'fig-9-1': '9.1', 'fig-9-2': '9.2', 'fig-9-3': '9.2', 'fig-9-5': '9.3',
    'fig-9-6': '9.4', 'fig-9-7': '9.5', 'fig-9-4': '算例二', 'fig-9-8': '例证走查',
    # ch10
    'fig-10-1': '10.1', 'fig-10-4': '开篇故事', 'fig-10-2': '10.2', 'fig-10-5': '10.2',
    'fig-10-3': '10.3', 'fig-10-6': '10.4', 'fig-10-7': '10.5', 'fig-10-8': '算例二',
    # ch11
    'fig-11-1': '11.2', 'fig-11-2': '先例卡 3', 'fig-11-3': '11.3',
    'fig-11-4': '算例二', 'fig-11-6': '11.4', 'fig-11-7': '11.4',
    'fig-11-5': '11.5', 'fig-11-8': '11.5',
    # ch12
    'fig-12-1': '12.1', 'fig-12-6': '开篇故事', 'fig-12-2': '12.2', 'fig-12-5': '12.3',
    'fig-12-4': '12.4', 'fig-12-7': '12.5', 'fig-12-8': '12.5', 'fig-12-3': '例证走查',
}

HEAD_RE = re.compile(r'^(#{2,3})\s+(.*)$')
FIG_RE = re.compile(r'^\| (fig-(\d+)-(\d+)) \| ([ABCF]) \| (.+?) \| (.+?) \|$')

def set_cjk(style_or_run, font='思源黑体', size=None):
    rPr = style_or_run.font
    if size: rPr.size = Pt(size)
    rPr.element.rPr.rFonts.set(qn('w:eastAsia'), font) if rPr.element.rPr is not None else None

def add_runs(par, text, base_bold=False):
    """按 **bold** 切分写入 runs"""
    parts = re.split(r'(\*\*.+?\*\*)', text)
    for p in parts:
        if not p: continue
        if p.startswith('**') and p.endswith('**'):
            r = par.add_run(p[2:-2]); r.bold = True
        else:
            r = par.add_run(p); r.bold = base_bold
        r.font.name = 'Microsoft YaHei'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
        r.font.size = Pt(10.5)

def flush_table(doc, rows):
    if not rows: return False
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
            add_runs(p, v)
            for r in p.runs: r.font.size = Pt(9)
    return True

def embed_figs(doc, fig_rows):
    doc.add_paragraph()
    for fig_id, cls, desc in fig_rows:
        png = os.path.join(PNG_DIR, fig_id + '.png')
        if os.path.exists(png):
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(png, width=Cm(15.2))
            cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = cap.add_run(f'{fig_id} · {cls}类　{desc}')
            r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
            r.font.name = 'Microsoft YaHei'
            r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
        else:
            miss = doc.add_paragraph(f'[缺图 {fig_id}]')
            miss.runs[0].font.color.rgb = RGBColor(0xC0, 0x39, 0x2B)

def fignum(fid):
    m = re.match(r'fig-(\d+)-(\d+)', fid)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)

def plan_inserts(lines, fig_rows):
    """预扫描: 返回 {插入行号: [fig 行...]}，图插在锚点小节末尾。"""
    heads = []  # (level, text, idx)
    figplan_idx = None
    for i, s in enumerate(lines):
        m = HEAD_RE.match(s)
        if m:
            level, text = len(m.group(1)), m.group(2).strip()
            heads.append((level, text, i))
            if text.startswith('配图位规划'):
                figplan_idx = i
    inserts = {}
    for fig_id, cls, desc in fig_rows:
        anchor = FIG_ANCHOR.get(fig_id)
        tgt = None
        if anchor:
            for level, text, i in heads:
                if text.startswith('配图位规划'): continue
                if text.startswith(anchor):
                    tgt = (level, i); break
        if tgt is None:
            # 兜底: 插到配图位规划前（即正文之末）
            end = figplan_idx if figplan_idx is not None else len(lines)
            inserts.setdefault(end, []).append((fig_id, cls, desc))
            continue
        level, hi = tgt
        end = len(lines)
        for lv2, t2, i2 in heads:
            if i2 > hi and lv2 <= level:
                end = i2; break
        if figplan_idx is not None and end > figplan_idx:
            end = figplan_idx
        inserts.setdefault(end, []).append((fig_id, cls, desc))
    for k in inserts:
        inserts[k].sort(key=lambda r: fignum(r[0]))
    return inserts

def render_chapter(doc, path):
    lines = open(path, encoding='utf-8').read().splitlines()
    # 收集配图行 + 定位配图位规划区
    fig_rows, figplan_idx = [], None
    in_figplan = False
    for i, s in enumerate(lines):
        if s.startswith('## 配图位规划'):
            figplan_idx = i; in_figplan = True
        elif s.startswith('## ') or s.startswith('# '):
            in_figplan = False
        if in_figplan:
            m = FIG_RE.match(s)
            if m: fig_rows.append((m.group(1), m.group(4), m.group(5)))
    inserts = plan_inserts(lines, fig_rows)
    end_of_body = figplan_idx if figplan_idx is not None else len(lines)
    table_buf, in_table = [], False
    for i, line in enumerate(lines):
        if i >= end_of_body:  # 配图位规划表不入正文
            break
        # 图随文走: 在插入点先嵌图（含表缓冲先冲刷）
        if i in inserts:
            if in_table:
                flush_table(doc, table_buf); table_buf, in_table = [], False
            embed_figs(doc, inserts.pop(i))
        s = line.rstrip()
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
    if in_table: flush_table(doc, table_buf)
    if inserts:  # 兜底: 残余图(锚点异常时)插章末
        rest = [r for lst in inserts.values() for r in lst]
        rest.sort(key=lambda r: fignum(r[0]))
        embed_figs(doc, rest)

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    doc = Document()
    style = doc.styles['Normal']
    style.font.name = 'Microsoft YaHei'
    style.font.size = Pt(10.5)
    style._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
    for lvl, sz in (('Heading 1', 20), ('Heading 2', 15), ('Heading 3', 12.5)):
        st = doc.styles[lvl]; st.font.size = Pt(sz); st.font.name = 'Microsoft YaHei'
        st._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
        st.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
    # 扉页
    t1 = doc.add_paragraph(); t1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t1.add_run('《计算机辅助设计（环境设计）》'); r.bold = True; r.font.size = Pt(26)
    r.font.name = 'Microsoft YaHei'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
    t2 = doc.add_paragraph(); t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t2.add_run('教材读本 v0.1.1（配图 96 幅·图随文走）'); r.font.size = Pt(16)
    r.font.name = 'Microsoft YaHei'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
    t3 = doc.add_paragraph(); t3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t3.add_run('课程代码 04856 · 环境设计专升本 · 5 学分 · 学位课程 ★\n自编教材（无指定实体书）· 多辅助设计理念·方法论·技术框架')
    r.font.size = Pt(11)
    r.font.name = 'Microsoft YaHei'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '思源黑体')
    doc.add_page_break()
    total_figs = 0
    for n in range(1, 13):
        p = os.path.join(CH_DIR, f'ch{n:02d}.md')
        if not os.path.exists(p):
            print('缺章:', p); sys.exit(1)
        print('渲染 ch%02d' % n)
        render_chapter(doc, p)
        if n < 12: doc.add_page_break()
    # 核验: 图片数与图注数
    n_pic = len(doc.inline_shapes)
    n_cap = 0
    for para in doc.paragraphs:
        for run in para.runs:
            if re.match(r'^fig-\d+-\d+ · [ABCF]类', run.text or ''):
                n_cap += 1
    print('核验: 内嵌图 %d / 图注 %d' % (n_pic, n_cap))
    if n_pic != 96 or n_cap != 96:
        print('!! 数量异常，中止保存'); sys.exit(1)
    doc.save(OUT)
    print('已保存:', OUT, os.path.getsize(OUT), 'bytes')

if __name__ == '__main__':
    main()
