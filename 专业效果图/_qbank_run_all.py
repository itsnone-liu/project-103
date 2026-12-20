# -*- coding: utf-8 -*-
"""《专业效果图》题库批跑器：12 章 × 2 批串行，跳过已完成，失败重试 3 次。"""
import re, subprocess, sys, time
from pathlib import Path

BASE = Path(__file__).resolve().parent
QB = BASE / '_qbank'
PY = sys.executable


def done(n, b):
    p = QB / f'ch{n:02d}_b{b}.md'
    if not p.exists():
        return False
    t = p.read_text(encoding='utf-8')
    return len(re.findall(r'^%d-(?:1[0-9]|20|[1-9])\.' % n, t, re.M)) >= 10


def main():
    log = QB / '_run.log'
    QB.mkdir(exist_ok=True)
    fails = []
    for n in range(1, 13):
        for b in (0, 1):
            if done(n, b):
                print(f'ch{n:02d}_b{b} 已完成，跳过', flush=True)
                continue
            ok = False
            for attempt in range(3):
                r = subprocess.run([PY, str(BASE / '_qbank_gen.py'), str(n), str(b)],
                                   capture_output=True, text=True, encoding='utf-8', timeout=900)
                tail = (r.stdout or '').strip().splitlines()[-2:]
                with log.open('a', encoding='utf-8') as f:
                    f.write(f'ch{n:02d}_b{b} try{attempt + 1} rc={r.returncode} :: ' +
                            ' | '.join(tail) + '\n')
                print(f'ch{n:02d}_b{b} try{attempt + 1} rc={r.returncode}', flush=True)
                if r.returncode == 0 and done(n, b):
                    ok = True
                    break
                time.sleep(30)
            if not ok:
                fails.append(f'ch{n:02d}_b{b}')
                print(f'!! ch{n:02d}_b{b} 三次失败，弃', flush=True)
    print('RUN ' + ('DONE 24/24' if not fails else 'FAILS: ' + ','.join(fails)), flush=True)
    with log.open('a', encoding='utf-8') as f:
        f.write('RUN DONE\n' if not fails else 'RUN FAILS ' + ','.join(fails) + '\n')


if __name__ == '__main__':
    main()
