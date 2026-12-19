# -*- coding: utf-8 -*-
"""《专业制图》冻结包矛盾检查：python _crosscheck.py
按**对象上下文**判定：同一冻结量在同一对象下出现不同数值才判矛盾。
对象＝主对象A（青禾巷 17 号工作室）／副对象B（一层沿街小开间）／楼梯／通用规范。
判定：以"最近出现的对象锚点词"（小开间／工作室／楼梯／一层／主对象）为准。
"""
import re, sys, glob, os
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
CH_DIR = os.path.join(BASE, '_chapters')

OBJ_ANCHOR = [
    ('B', r'(小开间|副对象|沿街|一层)'),
    ('STAIR', r'(楼梯|梯段|踏步)'),
    ('A', r'(工作室|主对象|青禾巷 17 号|这间房|这间工作室)'),
]
# 每个对象下，各冻结量的合法值集合
ALLOWED = {
    'A': {
        '净长': {'5600'}, '净宽': {'4500'}, '净高': {'2600', '2580'},
        '外皮长': {'6080'}, '外皮宽': {'4980'}, '轴线长': {'5840'}, '轴线宽': {'4740'},
    },
    'B': {
        '净长': {'6000'}, '净宽': {'4000'}, '净高': {'2600', '2580'},
    },
    'STAIR': {
        '净宽': {'1000'}, '踢面': {'160'}, '踏面': {'280'}, '升高': {'1600'},
    },
}
PATTERNS = [
    ('净长', r'净长[^0-9]{0,4}(\d{4})'),
    ('净宽', r'净宽[^0-9]{0,4}(\d{4})'),
    ('净高', r'净高[^0-9]{0,4}(\d{4})'),
    ('踢面', r'踢面[^0-9]{0,4}(\d{3})'),
    ('踏面', r'踏面[^0-9]{0,4}(\d{3})'),
]


def obj_at(body, pos):
    """取 pos 之前最近出现的对象锚点；锚点须在最近 400 字内，否则默认 A。"""
    best = ('A', -1)
    for key, pat in OBJ_ANCHOR:
        ms = list(re.finditer(pat, body[:pos]))
        if ms and ms[-1].start() > best[1]:
            best = (key, ms[-1].start())
    if pos - best[1] > 400:
        return 'A'
    return best[0]


def main():
    files = sorted(glob.glob(os.path.join(CH_DIR, 'ch*.md')))
    print(f'章数 {len(files)}\n')
    issues = 0
    for f in files:
        t = open(f, encoding='utf-8').read()
        body = t.split('## 尾注')[0]
        bad = defaultdict(set)
        for key, pat in PATTERNS:
            for m in re.finditer(pat, body):
                v = m.group(1)
                obj = obj_at(body, m.start())
                allowed = ALLOWED.get(obj, {}).get(key)
                if allowed is None:
                    continue
                if v not in allowed:
                    bad[f'{obj}.{key}'].add(v)
        if bad:
            issues += 1
            print(f'  [矛盾] {os.path.basename(f)}:')
            for k, vs in bad.items():
                print(f'      {k}: {sorted(vs)}（允许 {sorted(ALLOWED[k.split(".")[0]][k.split(".")[1]])}）')
    print(f'\n矛盾章数 {issues}/{len(files)}')


if __name__ == '__main__':
    main()
