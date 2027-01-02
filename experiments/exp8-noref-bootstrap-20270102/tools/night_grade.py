# -*- coding: utf-8 -*-
"""夜态粗分级 v2：只求"给扩散当夜底"——窗/门玻璃深蓝渐变+羽化，吊灯暖晕，整体强压暗偏蓝。
扩散 i2i(denoise≈0.6) 会把粗底渲染成自然夜景。坐标针对 M1e 骨架（1344×768）。"""
import sys
import random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

WIN = [(0, 81, 114, 478), (240, 157, 315, 421)]
DOOR_GLASS = (1075, 293, 1144, 395)
LAMPS = [(294, 169, 338, 221), (371, 187, 411, 232)]


def night_grade(src: str, dst: str, tv=None):
    im = Image.open(src).convert('RGB')
    # 1) 整体：压暗到 ~0.5 + 去饱和 25% + 偏蓝
    im = ImageEnhance.Brightness(im).enhance(0.52)
    im = ImageEnhance.Color(im).enhance(0.72)
    b, g, r = im.split()
    b = b.point(lambda v: min(255, int(v * 1.12)))
    r = r.point(lambda v: int(v * 0.92))
    im = Image.merge('RGB', (r, g, b))
    # 2) 窗/门玻璃：深蓝竖渐变（上稍亮=夜空，下深）+ 细噪点
    W, H = im.size
    for (x1, y1, x2, y2) in WIN:
        w, h = x2 - x1, y2 - y1
        grad = Image.new('RGB', (w, h))
        gp = grad.load()
        for yy in range(h):
            t = yy / max(h - 1, 1)
            cr = int(40 - 16 * t)
            cg = int(56 - 22 * t)
            cb = int(84 - 30 * t)
            for xx in range(w):
                n = random.randint(-6, 6)
                gp[xx, yy] = (max(0, cr + n), max(0, cg + n), max(0, cb + n))
        mask = Image.new('L', (w, h), 255)
        mask = mask.filter(ImageFilter.GaussianBlur(6))
        im.paste(grad, (x1, y1), mask)
    x1, y1, x2, y2 = DOOR_GLASS
    w, h = x2 - x1, y2 - y1
    dg = Image.new('RGB', (w, h), (34, 46, 66))
    dm = Image.new('L', (w, h), 255).filter(ImageFilter.GaussianBlur(4))
    im.paste(dg, (x1, y1), dm)
    # 3) 吊灯暖晕（大模糊径向）
    glow = Image.new('RGB', im.size, (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for (lx1, ly1, lx2, ly2) in LAMPS:
        cx, cy = (lx1 + lx2) // 2, (ly1 + ly2) // 2
        rx, ry = int((lx2 - lx1) * 3.6), int((ly2 - ly1) * 3.6)
        for i in range(7):
            f = 1 - i / 7
            gd.ellipse([cx - rx * f, cy - ry * f, cx + rx * f, cy + ry * f],
                       fill=(int(88 * f), int(58 * f), int(18 * f)))
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    from PIL import ImageChops
    im = ImageChops.screen(im, glow)
    # 4) 可选电视蓝光晕
    if tv:
        x1, y1, x2, y2 = [int(v) for v in tv.split(',')]
        tg = Image.new('RGB', im.size, (0, 0, 0))
        td = ImageDraw.Draw(tg)
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        rx, ry = int((x2 - x1) * 2.4), int((y2 - y1) * 2.6)
        for i in range(7):
            f = 1 - i / 7
            td.ellipse([cx - rx * f, cy - ry * f, cx + rx * f, cy + ry * f],
                       fill=(int(22 * f), int(52 * f), int(74 * f)))
        tg = tg.filter(ImageFilter.GaussianBlur(16))
        im = ImageChops.screen(im, tg)
    im.save(dst)
    print('夜底完成 →', dst)


if __name__ == '__main__':
    night_grade(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
