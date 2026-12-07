import sys
from PIL import Image
import numpy as np

p, y0, y1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
im = Image.open(p).convert("RGB").crop((0, y0, 1920, y1))
a = np.asarray(im, np.int16)
yv = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
print(f"region y{y0}-{y1}: Ymean={yv.mean():.1f} light>200={100*(yv>200).mean():.2f}% "
      f"dark<60={100*(yv<60).mean():.1f}% std={yv.std():.1f}")
# column profile of dark pixels (20 buckets)
h, w = yv.shape
for i in range(10):
    seg = (yv < 60)[:, i * w // 10:(i + 1) * w // 10]
    print(f"  x{i*10:>2}-{(i+1)*10:>3}% dark {100*seg.mean():5.1f}%")