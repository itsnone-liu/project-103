# -*- coding: utf-8 -*-
"""霍乱幕空间聚集审计：找朱红圈圆心，测黑墨密度的径向衰减。用法: python audit_cholera.py <秒>"""
import sys
from PIL import Image

BASE = __file__.rsplit("\\", 1)[0]
FPS = 24


def main(t):
    i = int(float(t) * FPS)
    im = Image.open(f"{BASE}/out/frames/f{i:05d}.jpg").convert("RGB")
    W, H = im.size
    px = im.load()
    # 1) 朱红圆心（a63a2b 附近）
    rs = gs = bs = n = 0
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            r, g, b = px[x, y]
            if r > 120 and g < 90 and b < 90 and r - g > 50:
                rs += x; gs += y; bs += 1
    if bs < 10:
        print("红圈像素不足:", bs); return
    cx, cy = rs / bs, gs / bs
    print(f"红像素 {bs}，圆心 ≈ ({cx:.0f},{cy:.0f})")
    # 2) 径向环带墨密度（黑墨: lum<70 且非红）
    import math
    bins = [0] * 10
    area = [0] * 10
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            r, g, b = px[x, y]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum < 70 and not (r > 120 and g < 90):
                d = math.hypot(x - cx, y - cy)
                k = min(9, int(d / 45))
                bins[k] += 1
            # 面积分母：只统计画布内
    for k in range(10):
        area[k] = math.pi * ((k + 1) * 45) ** 2 - math.pi * (k * 45) ** 2
    dens = [bins[k] / (area[k] / 4) for k in range(10)]  # /4: step2 采样
    print("环带(45px) 墨点数:", bins)
    print("环带密度(点/万px²):", [round(d * 10000, 2) for d in dens])
    dec = sum(1 for k in range(9) if dens[k + 1] < dens[k])
    print(f"密度单调递减环数: {dec}/9 -> " + ("PASS 近密远疏成立" if dec >= 6 else "需人工复核"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "95")
