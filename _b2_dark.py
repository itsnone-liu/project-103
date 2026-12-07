import sys
from PIL import Image

p = sys.argv[1]
im = Image.open(p).convert("RGB")
W, H = im.size
px = im.load()
band = 60
print(p)
for y0 in range(0, H, band):
    tot = dark = 0
    for y in range(y0, min(y0 + band, H), 6):
        for x in range(0, W, 6):
            r, g, b = px[x, y]
            if 0.299 * r + 0.587 * g + 0.114 * b < 60:
                dark += 1
            tot += 1
    if dark / tot > 0.01:
        print(f"  y {y0:>4}-{y0+band-1:<4} dark {100*dark/tot:5.1f}%")