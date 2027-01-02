# -*- coding: utf-8 -*-
"""final_v2 边界/合成抽帧检查表。"""
import sys
import av
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
FV = r'D:\AI-Teaching-Assistant\groups\g1\sol-high-run02\studio\final_v2.mp4'
QC = r'D:\AI-Teaching-Assistant\groups\g1\exp7-diffusion\qc'

picks = [31, 32, 100, 181, 320, 420, 520, 559, 560,
         3183, 3184, 3260, 3450, 3600, 3800, 3883, 3884,
         7194, 7195, 7280, 7420, 7550, 7620, 7700, 7820, 7871, 7872, 7930]
want = set(picks)
c = av.open(FV)
imgs = {}
for i, f in enumerate(c.decode(video=0)):
    if i in want:
        imgs[i] = f.to_image()
    if i >= max(want):
        break
c.close()

cols = 4
cw, ch = 480, 270
rows = (len(picks) + cols - 1) // cols
sheet = Image.new('RGB', (cols * cw, rows * ch + rows * 22), 'black')
from PIL import ImageDraw, ImageFont
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype(r'C:\Windows\Fonts\consola.ttf', 16)
except Exception:
    font = None
for k, fi in enumerate(picks):
    im = imgs.get(fi)
    r, col = divmod(k, cols)
    x, y = col * cw, r * (ch + 22)
    if im is not None:
        sheet.paste(im.resize((cw, ch), Image.LANCZOS), (x, y))
    d.rectangle([x, y + ch, x + cw, y + ch + 22], fill=(0, 0, 0))
    d.text((x + 6, y + ch + 3), f'f{fi}', fill=(255, 255, 100), font=font)
sheet.save(QC + r'\final_v2_boundaries.png')
print('ok', sheet.size)
