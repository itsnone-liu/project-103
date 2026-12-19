# -*- coding: utf-8 -*-
"""生成 figure_catalog.md: python _figs_catalog.py
读: _chapters 表 + _figures/_gen_log.jsonl + svg 文件大小 → 配图总目
"""
import re, os, json, glob
from pathlib import Path
from collections import Counter

BASE = Path(__file__).resolve().parent
CH_DIR = Path(__file__).resolve().parent / '_chapters'
SVG_DIR = BASE / '_figures' / 'svg'
OUT = BASE / '_figures' / 'figure_catalog.md'

ROW_RE = re.compile(r'^\| (fig-(\d+)-(\d+)) \| ([^|]+?) \| (.+?) \| (.+?) \|$')


def main():
    rows = []
    for f in sorted(CH_DIR.glob('ch*.md')):
        ch = f.name[2:4]
        for line in f.read_text(encoding='utf-8').splitlines():
            m = ROW_RE.match(line)
            if m:
                rows.append((m.group(1), m.group(4).strip(), m.group(5).strip(), m.group(6).strip()))
    assert len(rows) == 96, len(rows)
    c = Counter(r[1].strip()[:1] for r in rows)
    log = {}
    lp = BASE / '_figures' / '_gen_log.jsonl'
    if lp.exists():
        for line in lp.read_text(encoding='utf-8').splitlines():
            d = json.loads(line)
            for fid in d.get('ids', []):
                log[fid] = d
    lines = [
        '# 《专业制图》配图总目（figure_catalog）',
        '',
        '> 96 幅＝12 章×8；类配额（bible §8 冻结）：**B 类流程操作 ≈40%**（动作分解/步骤分解/纠错对照）／A 类概念示意 ≈30%／C 类图版模拟 ≈15%／F 类数据图表 ≈15%。',
        '> 产线：llmapi.pro 直连 astra 6.3（gpt-6.3-astra，effort=high）生成 SVG→_figs_qa 结构配色禁语→_figs_layout_qa 版面几何→_figs_render PNG（1600×1200）。',
        '> B 类图内只落极简短标签（2—5 字）；C 类图内标注"模拟图版，非实拍"；全图不得出现软件界面与品牌字样。',
        '',
        f'实际配额：A {c["A"]}／B {c["B"]}／C {c["C"]}／F {c["F"]}（共 {sum(c.values())}）',
        '',
        '| 图位 | 类 | 内容 | 图注要点 | SVG | 生成(s) |',
        '|---|---|---|---|---|---|',
    ]
    miss = []
    for fid, cls, content, intent in rows:
        svg = SVG_DIR / f'{fid}.svg'
        sz = f'{svg.stat().st_size // 1024}KB' if svg.exists() else '—'
        if not svg.exists():
            miss.append(fid)
        g = log.get(fid)
        secs = str(g['secs']) if g else '—'
        lines.append(f'| {fid} | {cls} | {content} | {intent} | {sz} | {secs} |')
    lines += ['', f'SVG 落盘 {96 - len(miss)}/96' + (f'（缺：{", ".join(miss)}）' if miss else ''), '']
    OUT.write_text('\n'.join(lines), encoding='utf-8')
    print('写', OUT, f'缺 {len(miss)}')


if __name__ == '__main__':
    main()


