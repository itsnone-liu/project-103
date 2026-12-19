# -*- coding: utf-8 -*-
"""《专业制图》冻结包矛盾检查：python _crosscheck.py
判定规则：
1. 只在“同一对象上下文明确”时判矛盾：对象锚点取当前分句（。；！？换行以内）最近出现的对象词；
2. 分句没有锚点、但数值在冻结表中只属于一个对象时，按该数值反推对象（避免“6000 即副对象 B”这类无主语句误报）；
3. 仍无法确定对象的，跳过不判（宁可不报，不制造假矛盾）。
"""
import re, sys, glob, os
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
CH_DIR = os.path.join(BASE, '_chapters')

OBJ_ANCHOR = [
    ('B', r'(小开间|副对象|沿街)'),
    ('STAIR', r'(楼梯|梯段|踏步)'),
    ('A', r'(工作室|主对象|青禾巷 17 号|这间房|这间工作室)'),
]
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
    ('净长', r'净长[^0-9|]{0,4}(\d{4})'),
    ('净宽', r'净宽[^0-9|]{0,4}(\d{4})'),
    ('净高', r'净高[^0-9|]{0,4}(\d{4})'),
    ('踢面', r'踢面[^0-9|]{0,4}(\d{3})'),
    ('踏面', r'踏面[^0-9|]{0,4}(\d{3})'),
]
# (key, value) -> 可能对象集合
VALUE_OBJS = defaultdict(set)
for _obj, _d in ALLOWED.items():
    for _k, _vs in _d.items():
        for _v in _vs:
            VALUE_OBJS[(_k, _v)].add(_obj)


def clause_before(body, pos):
    cut = -1
    for c in '。；！？\n':
        cut = max(cut, body.rfind(c, 0, pos))
    return body[cut + 1:pos]


def obj_at(body, pos, key, value):
    sent = clause_before(body, pos)
    hits = []
    for k, pat in OBJ_ANCHOR:
        ms = list(re.finditer(pat, sent))
        if ms:
            hits.append((ms[-1].start(), k))
    if hits:
        hits.sort()
        return hits[-1][1]
    objs = VALUE_OBJS.get((key, value), set())
    if len(objs) == 1:
        return next(iter(objs))
    return None


def check_value(obj, key, value, bad):
    if obj is None:
        return
    allowed = ALLOWED.get(obj, {}).get(key)
    if allowed is None:
        return
    if value not in allowed:
        bad[f'{obj}.{key}'].add(value)


def main():
    files = sorted(glob.glob(os.path.join(CH_DIR, 'ch*.md')))
    print(f'章数 {len(files)}\n')
    issues = 0
    for f in files:
        t = open(f, encoding='utf-8').read()
        body = t.split('## 尾注')[0]
        bad = defaultdict(set)
        # 先处理“净长×净宽 | 5600×4500”这类合并单元格，避免把第一个数误判给净宽
        combined_spans = []
        for m in re.finditer(r'净长[^0-9|]{0,4}(\d{4})\s*[×xX]\s*净宽[^0-9|]{0,6}(\d{4})', body):
            combined_spans.append((m.start(), m.end()))
            obj = obj_at(body, m.start(), '净长', m.group(1))
            check_value(obj, '净长', m.group(1), bad)
            check_value(obj, '净宽', m.group(2), bad)
        for key, pat in PATTERNS:
            for m in re.finditer(pat, body):
                if any(s <= m.start() < e for s, e in combined_spans):
                    continue
                v = m.group(1)
                obj = obj_at(body, m.start(), key, v)
                check_value(obj, key, v, bad)
        if bad:
            issues += 1
            print(f'  [矛盾] {os.path.basename(f)}:')
            for k, vs in bad.items():
                print(f'      {k}: {sorted(vs)}（允许 {sorted(ALLOWED[k.split(".")[0]][k.split(".")[1]])}）')
    print(f'\n矛盾章数 {issues}/{len(files)}')
    sys.exit(1 if issues else 0)


if __name__ == '__main__':
    main()
