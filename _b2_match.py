import sys
from PIL import Image
import numpy as np

shot_p, asset_p = sys.argv[1], sys.argv[2]
x, y, w, h = (int(v) for v in sys.argv[3].split(","))
shot = Image.open(shot_p).convert("RGB")
asset = Image.open(asset_p).convert("RGB")
iw, ih = asset.size
s = min(w / iw, h / ih)
dw, dh = int(iw * s), int(ih * s)
best = None
for dx in range(0, w - dw + 1, 4):
    for dy in range(0, h - dh + 1, 4):
        c = shot.crop((x + dx, y + dy, x + dx + dw, y + dy + dh)).resize((240, 150), Image.LANCZOS)
        a = np.asarray(c, np.int16)
        b = np.asarray(asset.resize((240, 150), Image.LANCZOS), np.int16)
        mad = float(np.abs(a - b).mean())
        if best is None or mad < best[0]:
            best = (mad, dx, dy)
mad, dx, dy = best
print(f"best MAD={mad:.2f} at offset ({dx},{dy}) size {dw}x{dh}")