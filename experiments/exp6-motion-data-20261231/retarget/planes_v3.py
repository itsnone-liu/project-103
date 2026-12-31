"""Experiment 6 r3: wide far/lake planes for the shot-1 follow camera.

Same renderer (scene.Stock / scene.curve / same palette & lamp). The original stock
drawing commands are kept verbatim for the world span the stock camera could see;
the extension continues the same hill/tree/wave/sail grammar so the layer never
runs out of canvas while the camera pans right (cam x up to ~2350 world px, depth 1.0).
"""
from math import sin, cos, pi
import random
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scene as st
from scene import Stock, sail

# Wide canvas at film resolution (1 film px = 1/1.18 world px). 5280 film px = 4475 world px.
W, H = 5280, 2970
ZOOM = 1.18 * 1920 / W               # big[0]=2W -> scale = zoom*2W/1920 = 2.36 = stock * aa
WORLD_W = W / 1.18
CX = 1660.0                          # plane camera centre x (world)
X0 = CX - WORLD_W / 2                # world x of the plane's left edge
CY = 560.0


def wide_camera():
    return st.Camera('wide', 'ul', (W, H), 2, camera=(ZOOM, CX, CY))


def render_far(cam):
    p = Stock(cam, 'far', base='#F5D89A')
    p.dot('#FFF0BF', 797, 185, 101, 101, .9)
    for x, y, k in [(320, 184, 1), (1030, 136, .81), (1343, 223, .56), (628, 246, .31)]:
        p.cut('#FFF4D6', [(x + k * u, y + k * v) for u, v in st.curve((0, 0), (18, -41, 64, -33), (111, -131, 192, -50), (255, -64, 267, -26), (307, -27, 331, 0))], 1.18)
        p.cut('#F3E6C7', [(x + k * u, y + k * v) for u, v in st.curve((135, 0), (151, -19, 179, -17), (211, -57, 245, -21), (270, -23, 285, 0))], .42)
    for x, y, k in [(934, 168, 1), (988, 192, .6), (918, 212, .45)]:
        p.cut('#815946', [(x + u * k, y + v * k) for u, v in st.curve((-25, -8), (-11, -10, 0, -1), (12, -15, 27, -14), (9, -9, 1, 6), (-10, -4, -25, -8))], .32)
    hills = [('#B38378', [(0, 378), (226, 283, 359, 264), (480, 251, 988, 449)]),
             ('#8D9AA1', [(443, 439), (817, 254, 937, 251), (1020, 240, 1433, 439)]),
             ('#C47B55', [(841, 439), (1167, 234, 1298, 227), (1407, 223, 1822, 444)]),
             ('#718E86', [(1150, 445), (1423, 285, 1691, 224), (1770, 211, 1960, 270)]),
             ('#A6AB6B', [(-60, 266), (284, 299, 718, 454)]),
             ('#D7AE63', [(53, 450), (510, 300, 677, 311), (808, 315, 1119, 449)]),
             ('#568676', [(550, 448), (938, 298, 1055, 306), (1162, 308, 1468, 445)]),
             ('#95A462', [(1087, 453), (1531, 272, 1960, 301)])]
    for j, (color, path) in enumerate(hills):
        p.path(color, *path, (path[-1][-2], 500), (path[0][0], 500), z=1.02 + .1 * j)
        p.line('#EACD97', 2.3, *path)
    # --- extension (world x >= 1774, i.e. strictly right of what the stock camera saw) ---
    # 1) continuous back ridge that also hides the stock hills' right closure drops (x 1822 / 1960)
    def mound(color, top, z):
        p.path(color, *top, (top[-1][0], 500), (top[0][0], 500), z=z)
        p.line('#EACD97', 2.3, *top)
    back = [(1766, 500), (1840, 360, 1930, 318), (2030, 276, 2130, 300), (2260, 330, 2330, 286),
            (2420, 250, 2520, 290), (2640, 336, 2720, 300), (2820, 268, 2920, 310), (3040, 350, 3120, 318),
            (3240, 290, 3330, 318), (3460, 350, 3550, 316), (3660, 284, 3760, 320), (3900, 356, 3990, 322), (4100, 292, 4200, 500)]
    mound('#8D9AA1', back, 1.9)
    # 2) foreground mounds in front of the back ridge, each closed on the baseline
    mounds = [('#95A462', [(1774, 500), (1830, 420, 1900, 392), (1970, 364, 2040, 392), (2110, 424, 2150, 500)]),
              ('#568676', [(2020, 500), (2090, 430, 2160, 404), (2240, 378, 2320, 410), (2380, 440, 2420, 500)]),
              ('#D7AE63', [(2300, 500), (2380, 434, 2450, 408), (2530, 382, 2610, 414), (2680, 444, 2710, 500)]),
              ('#B38378', [(2600, 500), (2680, 432, 2750, 406), (2830, 380, 2910, 414), (2980, 444, 3010, 500)]),
              ('#C47B55', [(2900, 500), (2980, 430, 3050, 404), (3130, 378, 3210, 414), (3280, 444, 3310, 500)]),
              ('#718E86', [(3200, 500), (3280, 436, 3350, 410), (3430, 384, 3510, 418), (3580, 448, 3610, 500)]),
              ('#A6AB6B', [(3500, 500), (3580, 438, 3650, 412), (3730, 386, 3810, 420), (3880, 450, 3910, 500)]),
              ('#95A462', [(3800, 500), (3880, 440, 3950, 414), (4030, 388, 4110, 422), (4180, 452, 4210, 500)]),
              ('#568676', [(2400, 500), (2480, 440, 2550, 414), (2630, 390, 2710, 424), (2780, 452, 2810, 500)]),
              ('#C47B55', [(3400, 500), (3480, 440, 3550, 414), (3630, 390, 3710, 424), (3780, 452, 3810, 500)])]
    for k, (color, top) in enumerate(mounds):
        mound(color, top, 2.0 + .02 * k)
    # trees: stock loop i in range(42) continued with the same generator (same rng order)
    rng = random.Random(9)
    for i in range(92):
        x = i * 48; h = rng.uniform(20, 69) * (1 if i % 9 < 6 else .5)
        if i % 7 in [2, 3]:
            p.path('#355D53', (x - 17, 425), (x - 10, 401, x, 401 - h), (x + 17, 396, x + 18, 425), z=.68)
        else:
            p.crown(x, 423, 40, h * .66, rng.choice(['#456E58', '#648356', '#365F56']), i, .55)
    return p.plate()


def render_lake(cam):
    p = Stock(cam, 'lake')
    p.path('#74A8AE', (-800, 418), (4700, 418), (4700, 870), (-800, 870), z=.85)
    p.path('#6199A3', (-100, 507), (470, 540, 958, 498), (1510, 467, 2040, 500),
           (2300, 470, 2600, 492), (2900, 505, 3400, 482), (3900, 470, 4700, 500), (4700, 881), (-100, 881), z=.4)
    p.path('#4B8996', (-100, 604), (566, 544, 1183, 614), (1740, 662, 2050, 569),
           (2300, 590, 2550, 622), (2750, 612, 3400, 572), (3900, 560, 4700, 590), (4700, 887), (-100, 887), z=.55)
    rng = random.Random(77)
    for j in range(7):
        for i in range(9):
            x = i * 230 + rng.randrange(-96, 30); y = 445 + j * 36 + rng.randrange(-9, 10); w = rng.randrange(38, 166)
            p.path(rng.choice(['#A4C9C0', '#41808C', '#CEE2CC']), (x, y), (x + w * .28, y - 4, x + w * .54, y), (x + w * .76, y + 2, x + w, y - 1), (x + w * .6, y + 6, x, y), z=.33)
    for j in range(7):
        for i in range(9, 20):
            x = i * 230 + rng.randrange(-96, 30); y = 445 + j * 36 + rng.randrange(-9, 10); w = rng.randrange(38, 166)
            p.path(rng.choice(['#A4C9C0', '#41808C', '#CEE2CC']), (x, y), (x + w * .28, y - 4, x + w * .54, y), (x + w * .76, y + 2, x + w, y - 1), (x + w * .6, y + 6, x, y), z=.33)
    for x, y, k, c in [(320, 508, .87, '#B34435'), (971, 504, 1.14, '#BE4735'), (1556, 469, .58, '#E5AB42')]:
        sail(p, x, y, k, c)
    for x, y, k, c in [(2110, 505, .80, '#BE4735'), (2560, 500, 1.02, '#E5AB42'), (2980, 506, .62, '#B34435'),
                       (3450, 500, .9, '#BE4735'), (3900, 502, .7, '#E5AB42'), (4250, 500, .8, '#B34435')]:
        sail(p, x, y, k, c)
    return p.plate()


def build():
    cam = wide_camera()
    return cam, dict(far=render_far(cam), lake=render_lake(cam))


def crop(plane, cam_x, depth):
    """Sub-pixel crop of a wide plane for the follow camera at world x (stock cam x = 960)."""
    base = W / 2 - 960 + (960 - CX) * 1.18
    i0 = base + (cam_x - 960) * 1.18 * depth
    i0 = min(max(0., i0), float(W - 1920))
    j0 = (H - 1080) / 2
    return plane.resize((1920, 1080), Image.Resampling.LANCZOS, box=(i0, j0, i0 + 1920, j0 + 1080))


def coverage():
    """How far the camera may travel before either plane is clamped."""
    base = W / 2 - 960 + (960 - CX) * 1.18
    return dict(right_px_far=(W - 1920 - base) / 1.18, right_px_lake=(W - 1920 - base) / (1.18 * .42),
                left_px_far=base / 1.18)


if __name__ == '__main__':
    import time
    t0 = time.time()
    cam, pl = build()
    print('planes', round(time.time() - t0, 1), 's', pl['far'].size, pl['lake'].size)
    Path('_v3').mkdir(exist_ok=True)
    pl['far'].save('_v3/far_wide.png'); pl['lake'].save('_v3/lake_wide.png')
    print('coverage', coverage())
