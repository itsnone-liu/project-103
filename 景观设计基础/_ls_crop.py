# -*- coding: utf-8 -*-
"""看字幕带里的像素块：裁剪区域存图并打印颜色分布。"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

src = Path(sys.argv[1])
out = Path(sys.argv[2])
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
im = Image.open(src).convert("RGB").crop((x0, y0, x1, y1))
im.resize((im.width * 2, im.height * 2)).save(out, quality=92)
c = Counter(im.getdata()).most_common(6)
print(out.name, c)
