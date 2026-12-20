# -*- coding: utf-8 -*-
"""依据指针补精：对 basis 核验对不上的题，把题干强数值真实所在的节并入【依据】行。"""
import re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
CH_DIR = BASE / '_chapters'
QB = BASE / '_qbank'

KEY = re.compile(r'(?<![\d.])(?:0\.86|1\.50|0\.27|0\.70|0\.77|0\.24|6\.16|24\.6|12\.3|1\.9|25\.20|24\.00|'
                 r'5600|4500|2600|2400|2800|2440|4200|1500|1400|1200|7274|2425|291|97|336|194|168|135|78|'
                 r'60|45|54|42|27|69|40\.5|55|58|74|900|2300|1800|2100|1600|2000|300|750|450|'
                 r'420|297|390|267|130|133\.5|260|4961|3508|35|18)(?![\d.])')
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
            bodies[m.group(1)] = re.sub(r'(?<=\d),(?=\d)', '', seg)
    return bodies


def main():
    patched = skipped = 0
    for n in range(1, 13):
        bodies = sec_bodies(n)
        for b in (0, 1):
            f = QB / f'ch{n:02d}_b{b}.md'
            if not f.exists():
                continue
            txt = f.read_text(encoding='utf-8')
            idxs = [(m.start(), int(m.group(1))) for m in re.finditer(r'^%d-(\d+)\.' % n, txt, re.M)]
            changed = False
            for i, (pos, num) in enumerate(idxs):
                end = idxs[i + 1][0] if i + 1 < len(idxs) else len(txt)
                body = txt[pos:end]
                m = re.search(r'【依据】\s*([^\n]*)', body)
                if not m:
                    continue
                j = m.group(1)
                secs = [f'{int(a)}.{int(b)}' for c, a, b in
                        re.findall(r'ch(\d+)\s*[·\.]\s*(\d+)\.(\d+)', j) if int(c) == n]
                if not secs:
                    continue
                stem = body.split('\n【答案】')[0]
                stem = re.sub(r'^\d+-\d+\.', '', stem)
                stem_n = re.sub(r'(?<=\d),(?=\d)', '', stem)
                toks = set(KEY.findall(stem)) | set(KEY.findall(stem_n))
                strong = [t for t in toks if t not in WEAK]
                if not strong:
                    continue
                blob = ''.join(bodies.get(s, '') for s in secs)
                missing = [t for t in strong if t not in blob]
                if not missing:
                    continue
                hit = [s for s, seg in bodies.items()
                       if all(t in seg for t in missing)]
                if not hit:
                    hit = [s for s, seg in bodies.items()
                           if any(t in seg for t in missing)]
                if hit:
                    add = [s for s in hit if s not in secs]
                    if add:
                        newj = j.rstrip('。') + '、' + '、'.join(f'{n}.{s}' for s in add) + '（补指）'
                        newbody = body.replace(m.group(0), f'【依据】{newj}', 1)
                        txt = txt[:pos] + newbody + txt[end:]
                        # 重算 idxs（长度变了）
                        idxs = [(mm.start(), int(mm.group(1))) for mm in re.finditer(r'^%d-(\d+)\.' % n, txt, re.M)]
                        changed = True
                        patched += 1
                        print(f'ch{n:02d} {n}-{num}: 依据 {secs} + 补 {add}（缺值 {missing}）')
                else:
                    skipped += 1
            if changed:
                f.write_text(txt, encoding='utf-8')
    print(f'== 补指 {patched} 题；无节可补（干扰项数值）{skipped} 处 ==')


if __name__ == '__main__':
    main()
