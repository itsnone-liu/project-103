# -*- coding: utf-8 -*-
"""深度依据核验：对每道题，检查其【依据】所指小节的正文是否真的含有该题所依赖的关键数值/术语。
这比"节号存在"严格得多——能抓出"节号真实但内容对不上"的题（如引用了不含线宽表的节）。
"""
import re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
CH_DIR = BASE / '_chapters'
QB = BASE / '_qbank'

# 题干中出现的、必须能在依据小节正文中找到的关键 token（排除题号/章号等结构性数字）
KEY = re.compile(r'(?<![\d.])(?:0\.7|0\.5|0\.25|0\.82|0\.354|0\.707|5600|4500|25\.20|24\.00|5840|4740|6080|4980|2600|2400|2800|2440|2380|2580|2420|1800|1400|1200|900|700|500|400|300|250|240|160|140|120|100|75|50|420|297|444|597|1189|841|594|210|385|277|237|180|56|45|112|90|225|280|4920|3280|2132|424|984|3200|3500|4250|960|3060|4400|5360|4700|4480|1697)(?![\d.])')

# 这些 token 在本章内几乎处处出现，不适合作依据核验锚点（弱化）
WEAK = {'100', '50', '25', '120', '240', '900', '4500', '5600', '1800', '1400', '1200'}


def sec_bodies(n):
    p = sorted(CH_DIR.glob('ch%02d_*.md' % n))[0]
    t = p.read_text(encoding='utf-8')
    # 切出各设问小节正文（## X.Y 到下一个 ## 之间）
    parts = re.split(r'(?m)^(#{2,3})\s*', t)
    bodies = {}
    # re.split 带一个捕获组 → [pre, sep, text, sep, text, ...]，sep 是 '##'/'###'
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
    chs = [int(x) for x in sys.argv[1:]] or list(range(1, 7))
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
                # 题干+选项（不含【答案】及以后）中的关键 token
                stem = body.split('\n【答案】')[0]
                stem = re.sub(r'^\d+-\d+\.', '', stem)
                toks = set(KEY.findall(stem))
                strong = [t for t in toks if t not in WEAK]
                if not strong:
                    continue
                blob = ''.join(bodies.get(s, '') for s in secs)
                missing = [t for t in strong if t not in blob]
                total += 1
                if missing:
                    weak += 1
                    print(f'  ! {n}-{num}  依据={"、".join(secs)}  题干关键值未见于依据小节正文: {missing}')
                    print(f'      题干: {stem.strip()[:110]}')
    print(f'\n== 深度依据核验：共核 {total} 题（带强锚点），其中 {total - weak} 题依据正文可对上，{weak} 题对不上 ==')


if __name__ == '__main__':
    main()
