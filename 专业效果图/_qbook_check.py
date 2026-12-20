# -*- coding: utf-8 -*-
"""题库数字三问：审计标记的数值 token 是否在读本全书任一处出现（真值 vs 自造）。"""
import re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
CH_DIR = BASE / '_chapters'
QB = BASE / '_qbank'

BOOK = '\n'.join(sorted(CH_DIR.glob('ch*.md'))[i].read_text(encoding='utf-8') for i in range(12))
BOOK_NC = re.sub(r'(?<=\d),(?=\d)', '', BOOK)  # 千分位归一版

SEC = re.compile(r'^\d+\.\d+$')  # 节号形态
SKIP = {'14731', '14733', '000'}  # 课程码与千分位残片

# 1) nums 审计的未在白名单 token（排除节号/课程码）
num_tok = {}
for f in sorted(QB.glob('ch*_b*.md')):
    t = f.read_text(encoding='utf-8')
    # 只取题干+选项+答案区（含依据行，排除节号即从依据行抠掉）
    for m in re.finditer(r'\d+(?:\.\d+)?', t):
        v = m.group(0)
        if SEC.match(v) or v in SKIP:
            continue
        num_tok.setdefault(v, 0)
        num_tok[v] += 1

# 2) basis 审计的"未见于依据小节"强锚点
miss_tok = set()
for f in sorted(QB.glob('ch*_b*.md')):
    t = f.read_text(encoding='utf-8')
    # 与 _qbank_basis 同口径：题干中 KEY 类强数值
    KEY = re.compile(r'(?<![\d.])(?:0\.86|1\.50|0\.27|0\.70|0\.77|0\.24|6\.16|24\.6|12\.3|1\.9|25\.20|24\.00|'
                     r'5600|4500|2600|2400|2800|2440|4200|1500|1400|1200|7274|2425|291|97|336|194|168|135|78|'
                     r'60|45|54|42|27|69|40\.5|55|58|74|900|2300|1800|2100|1600|2000|300|750|450|'
                     r'420|297|390|267|130|133\.5|260|4961|3508|35|18)(?![\d.])')
    stem = t.split('\n【答案】')[0]
    for m in KEY.finditer(stem):
        miss_tok.add(m.group(0))

unknown_anywhere = []
for v in sorted(set(num_tok) | miss_tok, key=lambda s: (len(s), s)):
    if v in BOOK or v in BOOK_NC:
        continue
    unknown_anywhere.append((v, num_tok.get(v, 0)))

print(f'== 题库数值 token 共 {len(num_tok) + len(miss_tok)} 种（去重 {len(set(num_tok) | miss_tok)}），'
      f'其中 {len(unknown_anywhere)} 种在读本全书（含千分位归一）任一处都找不到 ==')
for v, c in unknown_anywhere:
    print(f'  {v}  (题库出现 {c} 次)')
