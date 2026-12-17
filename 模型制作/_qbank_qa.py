# -*- coding: utf-8 -*-
"""题库 QA：结构计数／答案形态／依据／禁语／重复题
用法: python _qbank_qa.py [题库md路径]   （默认 模型制作_题库_v1.md）
"""
import re, sys
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(r'D:\AI-Teaching-Assistant\output\模型制作')
QB = BASE / '_qbank'
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / '模型制作_题库_v1.md'
BAN = ['综上', '由此可见', '所谓', '具有重要意义', '高级感', '氛围感', '氛围', '视觉冲击力',
       '考研', '入职', '毋庸置疑', '不言而喻', '赋能', '闭环', '抓手']

TYPE_KEY = {'单项选择题': 'single', '多项选择题': 'multi', '判断题': 'tf', '填空题': 'fill',
            '名词解释': 'term', '简答题': 'short', '计算': 'task', '案例': 'task', '论述': 'task'}
LEVELS = {'识记', '领会', '简单应用', '综合应用'}
DIFFS = {'易', '较易', '较难', '难'}


def parse(n):
    items = []
    cur = None
    itype = ''
    for line in SRC.read_text(encoding='utf-8').splitlines():
        if line.startswith('#### '):
            itype = line[5:].strip()
            continue
        m = re.match(r'^(\d+)-(\d+)\.\s*(.*)$', line)
        if m:
            if int(m.group(1)) != n:
                cur = None
                continue
            cur = {'no': f'{m.group(1)}-{m.group(2)}', 'type': itype, 'stem': m.group(3), 'body': [line]}
            items.append(cur)
            continue
        if cur is not None:
            cur['body'].append(line)
    return items


def ans_of(it):
    for line in it['body']:
        m = re.match(r'^【答案】(.*)$', line)
        if m:
            return m.group(1).strip()
    return ''


def field(it, name):
    for line in it['body']:
        m = re.match(r'^【%s】(.*)$' % name, line)
        if m:
            return m.group(1).strip()
    return ''


def main():
    problems = []
    stems = defaultdict(list)
    counts = Counter()
    for n in range(1, 13):
        items = parse(n)
        c = Counter()
        for it in items:
            body = '\n'.join(it['body'])
            ans = ans_of(it)
            t = it['type']
            if '单项选择题' in t:
                c['single'] += 1
                if not re.fullmatch(r'[A-D]', ans):
                    problems.append(f'{it["no"]} 单选答案异常: {ans!r}')
                if not re.search(r'[A-D][.、]', body):
                    problems.append(f'{it["no"]} 单选缺选项')
            elif '多项选择题' in t:
                c['multi'] += 1
                if not re.fullmatch(r'[A-E]{2,5}', ans.replace('、', '').replace(' ', '')):
                    problems.append(f'{it["no"]} 多选答案异常: {ans!r}')
            elif '判断题' in t:
                c['tf'] += 1
                if not re.match(r'^[对错]', ans):
                    problems.append(f'{it["no"]} 判断答案异常: {ans!r}')
            elif '填空题' in t:
                c['fill'] += 1
                if not (1 <= len(ans) <= 40):
                    problems.append(f'{it["no"]} 填空答案形态异常({len(ans)}): {ans[:20]!r}')
                if '____' not in it['stem'] and '__' not in it['stem']:
                    problems.append(f'{it["no"]} 填空题干缺空位')
            elif '名词解释' in t:
                c['term'] += 1
                if len(ans) < 30:
                    problems.append(f'{it["no"]} 名词解释答案过短({len(ans)})')
            elif '简答题' in t:
                c['short'] += 1
                if len(ans) < 50:
                    problems.append(f'{it["no"]} 简答答案过短({len(ans)})')
            else:
                c['task'] += 1
                if len(ans) < 40:
                    problems.append(f'{it["no"]} 计算论述答案过短({len(ans)})')
            # 标注完整性
            lv = field(it, '层次')
            if not lv:
                problems.append(f'{it["no"]} 缺层次')
            elif lv not in LEVELS:
                problems.append(f'{it["no"]} 层次取值异常: {lv!r}')
            df = field(it, '难度')
            if not df:
                problems.append(f'{it["no"]} 缺难度')
            elif df not in DIFFS:
                problems.append(f'{it["no"]} 难度取值异常: {df!r}')
            ev = field(it, '依据')
            if not ev:
                problems.append(f'{it["no"]} 缺依据')
            else:
                if f'ch{n}' not in ev:
                    problems.append(f'{it["no"]} 依据章号不符: {ev[:40]}')
            # 禁语
            for w in BAN:
                if w in body:
                    problems.append(f'{it["no"]} 禁语: {w}')
            # 重复
            key = re.sub(r'[^\u4e00-\u9fff]', '', it['stem'])[:24]
            if key:
                stems[key].append(it['no'])
        counts[n] = c
        exp = {'single': 8, 'multi': 2, 'tf': 2, 'fill': 2, 'term': 2, 'short': 2, 'task': 2}
        if dict(c) != exp:
            problems.append(f'ch{n:02d} 计数不符: {dict(c)}')
    for k, v in stems.items():
        if len(v) > 1:
            problems.append(f'题干重复: {k} → {v}')
    tot = Counter()
    for c in counts.values():
        tot.update(c)
    print('总题数', sum(tot.values()), dict(tot))
    for p in problems:
        print('FAIL', p)
    print('bad', len(problems))
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
