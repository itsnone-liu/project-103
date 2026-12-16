# -*- coding: utf-8 -*-
"""figure_catalog.md 生成 + 章表类栏同步
用法: python _figs_catalog.py          # 只生成目录
      python _figs_catalog.py --sync   # 同时把 12 章《配图位规划》类栏改成归一后的类
"""
import re, sys
from pathlib import Path

BASE = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\103\景观设计基础')
sys.path.insert(0, str(BASE))
from _figs_gen import rows_of, CLASS_FIX  # noqa: E402
from collections import Counter  # noqa: E402

ROW_RE = re.compile(r'^(\| (fig-(\d+)-(\d+)) \| )([^|]+?)( \| .+? \| .+? \|)$')


def main():
    sync = '--sync' in sys.argv
    allrows = []
    for n in range(1, 13):
        rows, summary, chfile = rows_of(n)
        assert len(rows) == 8, (n, len(rows))
        allrows += rows
        if sync:
            p = BASE / '_chapters' / chfile
            lines = p.read_text(encoding='utf-8').splitlines()
            out, changed = [], 0
            for l in lines:
                m = ROW_RE.match(l)
                if m:
                    newcls = CLASS_FIX.get(m.group(2), m.group(5).strip())
                    if newcls != m.group(5).strip():
                        l = f'{m.group(1)}{newcls}{m.group(6)}'
                        changed += 1
                out.append(l)
            if changed:
                p.write_text('\n'.join(out) + '\n', encoding='utf-8')
            print(f'ch{n:02d} {chfile} 类栏改 {changed}')
    cnt = Counter(r[1] for r in allrows)
    print('总', len(allrows), dict(cnt))
    txt = ['# 《景观设计基础》配图目录 figure_catalog v1.0', '',
           '| 图号 | 类 | 内容 | 表达意图 |', '|---|---|---|---|']
    for fid, cls, content, intent in allrows:
        txt.append(f'| {fid} | {cls} | {content} | {intent} |')
    def pct(k):
        return f'{cnt[k]}（{cnt[k]/96*100:.1f}%）'
    txt += ['', f'> 类配额（bible §7）：A 类概念示意 {pct("A")}／B 类流程操作 {pct("B")}／C 类图版模拟 {pct("C")}／F 类数据图表 {pct("F")}；共 96 幅。',
            '> 类栏已按 bible 配额归一，并与 12 章《配图位规划》类栏同步；C 类图内一律带"模拟图版，非实拍"。']
    (BASE / 'figure_catalog.md').write_text('\n'.join(txt) + '\n', encoding='utf-8')
    print('写 figure_catalog.md')


if __name__ == '__main__':
    main()
