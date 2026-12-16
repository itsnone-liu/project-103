# -*- coding: utf-8 -*-
"""题库 QA：结构计数／答案形态／依据／禁语／重复题
用法: python _qbank_qa.py [题库md路径]
"""
import re, sys
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\103\景观设计基础')
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / '景观设计基础_题库_v1.md'
BAN = ['综上', '由此可见', '所谓', '具有重要意义', '高级感', '氛围感', '氛围', '视觉冲击力',
       '考研', '入职', '毋庸置疑', '不言而喻', '赋能', '闭环', '抓手']
LEVELS = {'识记', '领会', '简单应用', '综合应用'}
DIFFS = {'易', '较易', '较难', '难'}

EXP = {'single': 10, 'tf': 6, 'fill': 4, 'term': 4, 'short': 4, 'essay': 2}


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


def field(body, name):
    """取【tag】内容：支持多行（直到下一个【tag】或空行后的新题）"""
    lines = body.splitlines()
    out = []
    hit = False
    for l in lines:
        if l.startswith('【%s】' % name):
            hit = True
            out.append(l[len(name) + 2:])
            continue
        if hit:
            if l.startswith('【') or not l.strip():
                break
            out.append(l)
    return '\n'.join(x.strip() for x in out).strip()


def main():
    problems = []
    stems = defaultdict(list)
    counts, lvls, diffs = Counter(), Counter(), Counter()
    for n in range(1, 13):
        items = parse(n)
        c = Counter()
        for it in items:
            body = '\n'.join(it['body'])
            ans = field(body, '答案')
            t = it['type']
            if '单项选择题' in t:
                c['single'] += 1
                if not re.fullmatch(r'[A-D]', ans):
                    problems.append(f'{it["no"]} 单选答案异常: {ans!r}')
                opts = re.findall(r'^[A-D][.、]', body, re.M)
                if len(opts) < 4:
                    problems.append(f'{it["no"]} 单选选项数 {len(opts)}')
            elif '判断题' in t:
                c['tf'] += 1
                if not re.match(r'^[对错]', ans):
                    problems.append(f'{it["no"]} 判断答案异常: {ans!r}')
            elif '填空题' in t:
                c['fill'] += 1
                blanks = len(re.findall(r'＿{2,}|_{2,}', it['stem']))
                if blanks == 0:
                    problems.append(f'{it["no"]} 填空无空位')
                elif len(re.split(r'[、，,；;]', ans)) != blanks and blanks > 1:
                    problems.append(f'{it["no"]} 填空空数{blanks} vs 答案段数: {ans[:40]!r}')
            elif '解释题' in t:
                c['term'] += 1
                if len(ans) < 30:
                    problems.append(f'{it["no"]} 解释答案过短({len(ans)})')
            elif '简答题' in t:
                c['short'] += 1
                if len(ans) < 50:
                    problems.append(f'{it["no"]} 简答答案过短({len(ans)})')
            elif '论述题' in t:
                c['essay'] += 1
                if len(ans) < 80:
                    problems.append(f'{it["no"]} 论述答案过短({len(ans)})')
            else:
                problems.append(f'{it["no"]} 题型未识别: {t!r}')
            lv, df, ev = field(body, '层次'), field(body, '难度'), field(body, '依据')
            if lv not in LEVELS:
                problems.append(f'{it["no"]} 层次异常: {lv!r}')
            if df not in DIFFS:
                problems.append(f'{it["no"]} 难度异常: {df!r}')
            if not re.search(r'ch%d[·\s]' % n, ev):
                problems.append(f'{it["no"]} 依据章号不符: {ev[:40]!r}')
            lvls[lv] += 1; diffs[df] += 1
            for w in BAN:
                if w in body:
                    problems.append(f'{it["no"]} 禁语: {w}')
            key = re.sub(r'[^\u4e00-\u9fff]', '', it['stem'])[:20]
            if key:
                stems[key].append(it['no'])
        counts[n] = c
        if dict(c) != EXP:
            problems.append(f'ch{n:02d} 计数不符: {dict(c)}')
    for k, v in stems.items():
        if len(v) > 1:
            problems.append(f'题干重复: {k} → {v}')
    tot = Counter()
    for c in counts.values():
        tot.update(c)
    print('总题数', sum(tot.values()), dict(tot))
    print('层次', dict(lvls))
    print('难度', dict(diffs))
    for p in problems:
        print('FAIL', p)
    print('bad', len(problems))
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
