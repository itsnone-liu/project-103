# -*- coding: utf-8 -*-
"""《专业效果图》配图 QA: python _figs_qa.py —— 结构/配色/禁语/尺寸/非空白/角标 检查"""
import re, sys
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
SVG_DIR = BASE / '_figures' / 'svg'
PNG_DIR = BASE / '_figures' / 'png'

ALLOWED = {'#253736', '#3d5450', '#5b7370', '#8aa3a0', '#afcbc6', '#d7e7e3', '#e4efec', '#f1f6f4',
           '#0e7c6b', '#c0392b', '#ffffff', '#fff', 'none', 'white'}
BANNED = ['综上', '由此可见', '所谓', '具有重要意义', '高级感', '氛围感', '氛围', '视觉冲击力',
          '考研', '入职', '毋庸置疑', '不言而喻', '赋能', '闭环', '抓手',
          '浙江', '上海', '甘肃', '考试', '考场', '真题', '考纲', '大纲', '评分点',
          '卷面', '试卷', '样卷', '自考', '统考', '主考', '考试院', '四开']
COLOR_RE = re.compile(r'(?:fill|stroke|stop-color|color)="(#[0-9a-fA-F]{3,6})"')
COLOR_ATTR = re.compile(r'(?:fill|stroke)="([^"]+)"')
CLASSES = {}
_cr = re.compile(r'^\| (fig-\d+-\d+) \| ([A-Z]) \|')
for _cf in sorted((BASE / '_chapters').glob('ch*.md')):
    for _ln in _cf.read_text(encoding='utf-8').splitlines():
        _m = _cr.match(_ln)
        if _m:
            CLASSES[_m.group(1)] = _m.group(2)

FORBIDDEN_SUB = ['AutoCAD', 'CAD界面', 'SketchUp', 'Revit', 'Photoshop', '3ds Max', 'V-Ray',
                 '界面截图', '软件截图']


def check_svg(p):
    t = p.read_text(encoding='utf-8')
    problems = []
    if 'viewBox="0 0 1600 1200"' not in t:
        problems.append('viewBox 缺')
    if 'width="1600"' not in t or 'height="1200"' not in t:
        problems.append('宽高缺')
    if '<script' in t or '<image' in t or 'http' in re.sub(r'xmlns(?::[A-Za-z0-9]+)?="[^"]+"', '', t):
        problems.append('含外链/图片/脚本')
    try:
        ET.fromstring(t)
    except ET.ParseError as e:
        problems.append('XML 不合法' + str(e))
    cols = {c.lower() for c in COLOR_RE.findall(t)}
    bad = sorted(c for c in cols if c not in ALLOWED)
    for v in COLOR_ATTR.findall(t):
        v = v.strip()
        if v.startswith('url(') or v.startswith('#') or v in ('none', 'white', 'currentColor'):
            continue
        bad.append('非色值 ' + v)
    if bad:
        problems.append('越界色 ' + ','.join(bad))
    for w in BANNED:
        if w in t:
            problems.append('禁语 ' + w)
    for w in FORBIDDEN_SUB:
        if w in t:
            problems.append('软件字样 ' + w)
    if p.stem not in t:
        problems.append('缺图号水印')
    ntext = len(re.findall(r'<text', t))
    need = 5 if CLASSES.get(p.stem) == 'C' else 8
    if ntext < need:
        problems.append(f'文字过少 {ntext}')
    return problems, len(t), ntext


def check_png(p):
    if not p.exists():
        return ['PNG 缺'], ''
    im = Image.open(p).convert('L')
    if im.size != (1600, 1200):
        return [f'尺寸 {im.size}']
    px = im.resize((200, 150)).tobytes()
    nonwhite = sum(1 for v in px if v < 246)
    if nonwhite < 1200:
        return [f'近乎空白（非白像素 {nonwhite}）']
    return [], f'ink={nonwhite}'


def main():
    svgs = sorted(SVG_DIR.glob('fig-*.svg'))
    print('SVG', len(svgs))
    bad = 0
    for s in svgs:
        probs, n, ntext = check_svg(s)
        pprobs, info = check_png(PNG_DIR / (s.stem + '.png'))
        probs += pprobs
        if probs:
            bad += 1
            print('FAIL', s.name, n, 'B', ntext, 'text →', '；'.join(probs))
    print('bad', bad, '/', len(svgs))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
