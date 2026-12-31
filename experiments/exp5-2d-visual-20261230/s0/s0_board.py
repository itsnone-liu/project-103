# -*- coding: utf-8 -*-
"""S0 参考板拼图 — 把种子基准帧 + 3 风格方向帧拼成对比大图
用法: python s0_board.py
产物: s0_ref/board.png (场景对比) + board_char.png (角色对比)
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8')
OUT = Path(__file__).resolve().parent / 's0_ref'
SEED = Path(r'D:\AI-Teaching-Assistant\groups\g1\astra63-run01-doc\studio\doc_tmp\frame0240.jpg')

LABELS = {
    'seed': '0 基准：现有种子（astra63 6.1 长椅帧）',
    'A_modern_flat': 'A 现代高级扁平插画（升级版）',
    'B_watercolor': 'B 柔和水彩绘本',
    'C_papercut': 'C 色纸拼贴剪纸风',
}

def load_font(size):
    for p in (r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simhei.ttf'):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()

def fit(img, w, h):
    r = img.width / img.height
    tr = w / h
    if r > tr:
        nh = int(img.height * w / img.width)
        return img.resize((w, nh))
    nw = int(img.width * h / img.height)
    return img.resize((nw, h))

def board(items, out_name, tile_w=960, tile_h=640, cols=2):
    font = load_font(30)
    rows = (len(items) + cols - 1) // cols
    label_h = 48
    W = cols * tile_w + (cols + 1) * 16
    H = rows * (tile_h + label_h) + (rows + 1) * 16
    canvas = Image.new('RGB', (W, H), (245, 244, 240))
    d = ImageDraw.Draw(canvas)
    for i, (key, path) in enumerate(items):
        img = Image.open(path).convert('RGB')
        img = fit(img, tile_w, tile_h)
        col, row = i % cols, i // cols
        x = 16 + col * (tile_w + 16)
        y = 16 + row * (tile_h + label_h + 16)
        d.rectangle([x, y, x + tile_w, y + tile_h], fill=(220, 219, 215))
        canvas.paste(img, (x + (tile_w - img.width) // 2, y + (tile_h - img.height) // 2))
        d.text((x + 8, y + tile_h + 8), LABELS.get(key, key), fill=(40, 40, 40), font=font)
    dest = OUT / out_name
    canvas.save(dest, quality=92)
    print('saved', dest, canvas.size)

def main():
    items = [('seed', SEED)]
    for k in ('A_modern_flat', 'B_watercolor', 'C_papercut'):
        p = OUT / f'{k}_sceneL.png'
        if not p.exists():
            p = OUT / f'{k}_scene.png'
        if p.exists():
            items.append((k, p))
    board(items, 'board_scene.png')

    items2 = []
    for k in ('A_modern_flat', 'B_watercolor', 'C_papercut'):
        p = OUT / f'{k}_char.png'
        if p.exists():
            items2.append((k, p))
    if items2:
        board(items2, 'board_char.png', tile_w=960, tile_h=960 * 1280 // 1920)

if __name__ == '__main__':
    main()
