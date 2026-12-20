# -*- coding: utf-8 -*-
"""《专业效果图》深度依据核验：对每道题，检查其【依据】所指小节的正文是否真的含有该题所依赖的关键数值/术语。
比"节号存在"严格——能抓出"节号真实但内容对不上"的题（如引用了不含透视口径的节）。
"""
import re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
CH_DIR = BASE / '_chapters'
QB = BASE / '_qbank'

# 题干中出现的、必须能在依据小节正文中找到的关键 token（排除题号/章号等结构性数字）
KEY = re.compile(r'(?<![\d.])(?:0\.86|1\.50|0\.27|0\.70|0\.77|0\.24|6\.16|24\.6|12\.3|1\.9|25\.20|24\.00|'
                 r'5600|4500|2600|2400|2800|2440|4200|1500|1400|1200|7274|2425|'
                 r'291|97|336|194|168|135|78|60|45|54|42|27|69|40\.5|55|58|74|'
                 r'900|2300|1800|2100|1600|2000|300|750|450|'
                 r'5600|104000|62400|31200|10400|62,400|31,200|10,400|104,000|'
                 r'420|297|390|267|130|133\.5|260|4961|3508|'
                 r'35|18|900|1800)(?![\d.])')

# 这些 token 在本章内几乎处处出现，不适合作依据核验锚点（弱化）
WEAK = {'100', '50', '25', '120', '240', '900', '4500', '5600', '1800', '1400', '1200', '15', '10', '30', '60', '5', '35'}


def sec_bodies(n):
    p = sorted(CH_DIR.glob('ch%02d_*.md' % n))[0]
    t = p.read_text(encoding='utf-8')
    parts = re.split(r'(?m)^(#{2,3})\s*', t)
    bodies = {}
    for i in range(1, len(parts) - 1, 2):
        seg = parts[i + 1]
        head = seg.split('\n')[0].strip()
        m = re.match(r'(\d+\.\d+)', head)
        if m:
            bodies[m.group(1)] = seg
    return bodies


def parse(txt, n):
    idxs = [(m.start(), int(m.group(1))) for m in re.finditer(r'^%d-(\d+)\.' % n, txt, re.M)]
    out = []
    for i, (pos, num) in enumerate(idxs):
        end = idxs[i + 1][0] if i + 1 < len(idxs) else len(txt)
        out.append((num, txt[pos:end]))
    return out


def main():
    chs = [int(x) for x in sys.argv[1:]] or list(range(1, 13))
    total = weak = 0
    for n in chs:
        bodies = sec_bodies(n)
        print(f'===== ch{n:02d} =====')
        for f in sorted(QB.glob('ch%02d_b*.md' % n)):
            for num, body in parse(f.read_text(encoding='utf-8'), n):
                m = re.search(r'【依据】\s*([^\n]*)', body)
                if not m:
                    print(f'  {n}-{num}: 无依据行')
                    continue
                j = m.group(1)
                exp = j
                for mm in re.finditer(r'ch(\d+)\s*[·\.]\s*(\d+)\.(\d+)\s*[—\-–~至]\s*(\d+)\.(\d+)', j):
                    c, a, b, x, y = (int(mm.group(k)) for k in range(1, 6))
                    for k in range(x, y + 1):
                        exp += f' ch{c}·{a}.{k}'
                secs = [f'{int(a)}.{int(b)}' for c, a, b in
                        re.findall(r'ch(\d+)\s*[·\.]\s*(\d+)\.(\d+)', exp) if int(c) == n]
                if not secs:
                    continue
                stem = body.split('\n【答案】')[0]
                stem = re.sub(r'^\d+-\d+\.', '', stem)
                # 千分位归一（62,400 → 62400），便于与正文两种写法互对
                stem_n = re.sub(r'(?<=\d),(?=\d)', '', stem)
                toks = set(KEY.findall(stem)) | set(re.sub(r'(?<=\d),(?=\d)', '', t) for t in KEY.findall(stem_n))
                strong = [t for t in toks if t not in WEAK]
                if not strong:
                    continue
                blob = ''.join(bodies.get(s, '') for s in secs)
                blob_n = re.sub(r'(?<=\d),(?=\d)', '', blob)
                missing = [t for t in strong if t not in blob and t not in blob_n]
                total += 1
                if missing:
                    weak += 1
                    print(f'  ! {n}-{num}  依据={"、".join(secs)}  题干关键值未见于依据小节正文: {missing}')
                    print(f'      题干: {stem.strip()[:110]}')
    print(f'\n== 深度依据核验：共核 {total} 题（带强锚点），其中 {total - weak} 题依据正文可对上，{weak} 题对不上 ==')


if __name__ == '__main__':
    main()
