import sys
from PIL import Image

p = sys.argv[1]
im = Image.open(p).convert("RGB")
px = im.load()
W, H = im.size
for name, (x, y) in {"corner": (1860, 60), "left": (60, 540), "center": (960, 540),
                     "below": (960, 1020), "card": (500, 300)}.items():
    print(name, (x, y), px[x, y])
print("size", W, H)