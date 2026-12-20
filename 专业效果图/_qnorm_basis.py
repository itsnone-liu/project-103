# -*- coding: utf-8 -*-
"""依据行规整：把【依据】里所有节号归一为 `读本 chN·N.X` 全格式（含此前补指行），basis 才能解析。"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
QB = BASE / '_qbank'


def main():
    n_patch = 0
    for n in range(1, 13):
        for b in (0, 1):
            f = QB / f'ch{n:02d}_b{b}.md'
            if not f.exists():
                continue
            txt = f.read_text(encoding='utf-8')

            def fix(m):
                global_n = n
                line = m.group(0)
                body = re.sub(r'（补指）|读本|ch\s*\d+\s*[·\.]\s*|[、，\s]+', ' ', line[len('【依据】'):])
                secs = []
                for s in re.findall(r'(\d+\.\d+)', body):
                    a, bb = s.split('.')
                    if int(a) == global_n and re.fullmatch(r'\d+', bb):
                        if s not in secs:
                            secs.append(s)
                if not secs:
                    return line
                return '【依据】' + '、'.join(f'读本 ch{n}·{s}' for s in secs)

            new = re.sub(r'【依据】[^\n]*', fix, txt)
            if new != txt:
                f.write_text(new, encoding='utf-8')
                n_patch += 1
    print('规整批次文件数', n_patch)


if __name__ == '__main__':
    main()
