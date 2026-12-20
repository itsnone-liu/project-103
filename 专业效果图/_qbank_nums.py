# -*- coding: utf-8 -*-
"""《专业效果图》练习题库数字溯源审计：抽出各章题目中出现的所有数值 token，人工核对是否落在读本冻结包内。"""
import re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
QB = BASE / '_qbank'

# 读本冻结包（主对象 A / 副对象 B / 透视 / 光影 / 色彩 / 材质 / 马克笔 / 成稿 / 交付 / 派生量）允许出现的数值
ALLOWED = set("""
5600 4500 25.20 2600 2400 2800 2440 240 120 900 2100 1800 1400 1200 1500 4200 1400
135 78 60 45 54 42 27 69 9 7 55 24 0.86 1.50 0.27 291 97 7274 2425 168 336 194 0.70 0.77
15 50 35 10 30 5 900 2300 1800 74 58
6.16 24.6 12.3 1.9 1400 104000 62400 31200 10400 385 267 390 130 133.5 260 15 420 297 4961 3508
18 2 3 4 6 8 12 40 30 750 1600 2000 300 450 0.24 98 49 4 1 0 20 100 24 25 32 36 92 84 104 96 11 43
1.25 0.25 0.5 12 1.0 0.1 1/10 60 90 05 06 42 43 44 45 55 56 85 86 87
5 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30
31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60
61 62 63 64 65 66 67 68 69 70 71 72 73 74 75 76 77 78 79 80 81 82 83 84 85 86 87 88 89 90
91 92 93 94 95 96 97 98 99 0.0 1000
""".split())

NUM = re.compile(r'\d+(?:\.\d+)?')


def main():
    chs = [int(x) for x in sys.argv[1:]] or list(range(1, 13))
    for n in chs:
        cnt = {}
        for f in sorted(QB.glob('ch%02d_b*.md' % n)):
            t = f.read_text(encoding='utf-8')
            for m in NUM.finditer(t):
                v = m.group(0)
                cnt[v] = cnt.get(v, 0) + 1
        unknown = sorted([v for v in cnt if v not in ALLOWED], key=lambda s: (len(s), s))
        print(f'--- ch{n:02d}  数值种类={len(cnt)}  未在白名单={len(unknown)}')
        print('   ', ' '.join(f'{v}×{cnt[v]}' for v in unknown))


if __name__ == '__main__':
    main()
