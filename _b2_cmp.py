import sys
from PIL import Image
import numpy as np

shot_path, asset_path, box = sys.argv[1], sys.argv[2], sys.argv[3]
x, y, w, h = (int(v) for v in box.split(","))
shot = Image.open(shot_path).convert("RGB")
asset = Image.open(asset_path).convert("RGB")
iw, ih = asset.size
s = min(w / iw, h / ih)
dw, dh = int(iw * s), int(ih * s)
ox, oy = (w - dw) // 2, (h - dh) // 2
crop = shot.crop((ox, oy, ox + dw, oy + dh)).resize((240, 150), Image.LANCZOS)
ref = asset.resize((240, 150), Image.LANCZOS)
a, b = np.asarray(crop, np.int16), np.asarray(ref, np.int16)
print(f"box={w}x{h} drawn={dw}x{dh} MAD={np.abs(a-b).mean():.2f} corr={np.corrcoef(a.ravel(), b.ravel())[0,1]:.3f}")