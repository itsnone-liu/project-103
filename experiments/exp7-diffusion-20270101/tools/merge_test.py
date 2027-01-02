# -*- coding: utf-8 -*-
"""合并成片风格统一测试：域A片段(A1) + AI域片段(E2) → 统一色板/纸纹/转场 → 一条样片。
目的：验证"后期确定性拉齐"能否把两个渲染域的片段统一成同一剪纸世界。"""
import sys
from fractions import Fraction
from pathlib import Path
import numpy as np
import av
from PIL import Image, ImageFilter

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'
ASSETS = HERE / 'assets'
CUT = 2            # BL-108：剪掉首尾弱帧
CUT_B_HEAD = 8     # E2 入画跳变：B 段再跳过前 8 帧（等主角完整入画）
FPS = 24
CW, CH = 1344, 756
FLASH = 6          # 纸闪转场帧数（每侧）
PAPER = (245, 239, 226)   # 米纸色


def frames_of(p):
    c = av.open(str(p))
    frs = [f.to_image() for f in c.decode(video=0)]
    c.close()
    return frs


def norm(im):
    return im.resize((CW, CH), Image.LANCZOS).convert('RGB')


# 1) 共享色板：域 A 场景板量化出 32 色（剪纸平涂世界锚）
anchor = Image.open(ASSETS / 'ref_scene_plate.png').convert('RGB')
pal_img = anchor.quantize(colors=32, method=Image.MEDIANCUT).convert('P')
pal_img.save(HERE / 'qc' / 'shared_palette.png')
print('共享色板：32 色（锚＝域A场景板）')


def to_palette(im):
    return im.quantize(palette=pal_img, dither=Image.Dither.NONE).convert('RGB')


# 2) 纸纹（程序化：细噪点+轻模糊，低强度叠加）
rng = np.random.default_rng(7)
tile = rng.normal(0, 1, (512, 512)).astype(np.float32)
tile = np.stack([tile] * 3, axis=2)
tile = (tile - tile.min()) / (tile.max() - tile.min()) * 255
grain = Image.fromarray(tile.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
grain_np = np.asarray(grain).astype(np.float32) / 255.0


def add_grain(im, alpha=0.07):
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    g = np.tile(grain_np[:h % 512 or 512, :w % 512 or 512], (1, 1)) if False else None
    # 简单平铺
    gh, gw = a.shape[:2]
    gn = np.zeros_like(a)
    for y in range(0, gh, 512):
        for x in range(0, gw, 512):
            hh, ww = min(512, gh - y), min(512, gw - x)
            gn[y:y+hh, x:x+ww] = grain_np[:hh, :ww]
    out = a * (1 - alpha) + (a * 0.5 + gn * 255 * 0.5 + 127.0 * 0.0) * alpha
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def unify(im):
    return add_grain(to_palette(im))


# 3) 两段：各剪首尾弱帧、归一画布
a_raw = [norm(f) for f in frames_of(OUT / 'probeA_i2v_s594155322431194_0.mp4')[CUT:-CUT]]
b_raw = [norm(f) for f in frames_of(OUT / 'probeE_ref2va_ai_s746515038013047_0.mp4')[CUT:-CUT]]

# 3a) Reinhard 色彩迁移：把 B 段 RGB 统计量（均值/方差）对齐到 A 段
anp = np.stack([np.asarray(f).astype(np.float32) for f in a_raw[::12]])   # A 段抽样
bnp = np.stack([np.asarray(f).astype(np.float32) for f in b_raw[::12]])   # B 段抽样
am, av_ = anp.mean(axis=(0, 1, 2)), anp.std(axis=(0, 1, 2))
bm, bv = bnp.mean(axis=(0, 1, 2)), bnp.std(axis=(0, 1, 2))
print(f'Reinhard: B均值{bm.round(1)} -> A均值{am.round(1)}；B标准差{bv.round(1)} -> A标准差{av_.round(1)}')


def reinhard(im, strength=0.5):
    """50% 强度：全强度会压扁 B 段蓝通道方差（发白/偏粉），半强度够用。"""
    x = np.asarray(im).astype(np.float32)
    y = (x - bm) * (av_ / np.maximum(bv, 1e-6)) + am
    z = x * (1 - strength) + y * strength
    return Image.fromarray(np.clip(z, 0, 255).astype(np.uint8))


a = [unify(f) for f in a_raw]
b = [unify(reinhard(f)) for f in b_raw[CUT_B_HEAD:]]
print('段A帧数', len(a), '段B帧数', len(b))

# 4) 纸闪转场：向米纸色淡入淡出
flash_im = Image.new('RGB', (CW, CH), PAPER)


def blend(im, k):
    return Image.blend(im, flash_im, k)


seq = []
for i, f in enumerate(a):
    if i >= len(a) - FLASH:
        seq.append(blend(f, (i - (len(a) - FLASH) + 1) / (FLASH + 1)))
    else:
        seq.append(f)
for i, f in enumerate(b):
    if i < FLASH:
        seq.append(blend(f, 1 - i / FLASH))
    else:
        seq.append(f)
print('总帧数', len(seq), '≈', round(len(seq) / FPS, 2), 's')

# 5) 编码
dst = OUT / 'merge_test_A1E2.mp4'
with av.open(str(dst), 'w', format='mp4') as c:
    vs = c.add_stream('libx264')
    vs.width, vs.height, vs.pix_fmt = CW, CH, 'yuv420p'
    vs.time_base = Fraction(1, FPS)
    vs.codec_context.options = {'crf': '18', 'preset': 'slow'}
    for i, f in enumerate(seq):
        vf = av.VideoFrame.from_image(f)
        vf.pts = i
        for pkt in vs.encode(vf):
            c.mux(pkt)
    for pkt in vs.encode():
        c.mux(pkt)
print('已输出：', dst, dst.stat().st_size, 'bytes')

# 6) 质检帧：两段纯帧＋转场附近
sheet = Image.new('RGB', (CW // 2 * 4, CH // 2), 'white')
picks = [a[0], a[len(a) // 2], a[-FLASH - 2], seq[len(a)], b[FLASH + 2], b[len(b) // 2], b[-1], flash_im]
for i, im in enumerate(picks):
    sheet.paste(im.resize((CW // 2, CH // 2)), (i * CW // 2, 0))
sheet.save(HERE / 'qc' / 'merge_test_frames.jpg', quality=90)
print('质检帧：qc/merge_test_frames.jpg（1-3=A段纯帧，4=转场谷，5-7=B段纯帧，8=纸色）')
