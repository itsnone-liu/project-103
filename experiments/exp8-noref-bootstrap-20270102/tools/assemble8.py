# -*- coding: utf-8 -*-
"""exp8 总装器：12 镜扩散（无原片参考、状态锚自举）替换 → final_v3.mp4。
结构与 exp7 assemble_final.py 完全同构（同窗口/同字幕重烧/同光度对齐/同去抖/同原声合流），
唯一差别：run 产物来自 exp8-boot/out（且 S20 同 exp7 保留原片）。"""
import sys, json, glob
from fractions import Fraction
from pathlib import Path
import numpy as np
import av
from PIL import Image, ImageFilter, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8')
G1 = Path(r'D:\AI-Teaching-Assistant\groups\g1')
ST = G1 / 'sol-high-run02' / 'studio'
E7 = G1 / 'exp7-diffusion'
E8 = G1 / 'exp8-boot'
OUT, QC = E8 / 'out', E8 / 'qc'
FINAL = ST / 'final.mp4'
FFMPEG = r'D:\qjcNetDiskDownload\deepseek-harness\project\103\tools\ffmpeg\bin\ffmpeg.exe'
RH = 1.0

SHOTS = [
    ('S01', 32, 182),
    ('S02', 182, 330), ('S03', 330, 484), ('S04', 484, 560),
    ('S21', 3184, 3355), ('S22', 3355, 3543),
    ('S23', 3543, 3707), ('S24', 3707, 3884),
    ('S45', 7195, 7357), ('S46', 7357, 7497), ('S47', 7497, 7676), ('S48', 7676, 7872),
]
BLOCKS = {'A': (32, 560), 'B': (3184, 3884), 'C': (7195, 7872)}

def find_run(sid):
    hits = sorted(glob.glob(str(OUT / f'{sid}_s*_0.mp4')), key=lambda p: Path(p).stat().st_mtime)
    return Path(hits[-1]) if hits else None

ready = {}
for sid, a, b in SHOTS:
    p = find_run(sid)
    ready[sid] = p if p and p.exists() else None
    print(sid, p.name if p else '缺')

for blk, (ba, bb) in BLOCKS.items():
    ids = [s for s, a, b in SHOTS if ba <= a < bb]
    ok = all(ready[s] for s in ids)
    print(f'块{blk} {"就绪" if ok else "降级保留原片"}: {[s for s in ids if not ready[s]]}')

tl = json.loads((ST / 'timeline.json').read_text(encoding='utf-8'))
SHOTI = {s['i']: s for s in tl}

rng = np.random.default_rng(11)
tile = rng.normal(0, 1, (512, 512)).astype(np.float32)
tile = np.stack([tile] * 3, 2)
tile = (tile - tile.min()) / (tile.max() - tile.min()) * 255
grain = np.asarray(Image.fromarray(tile.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255.0

def add_grain(im, alpha=0.045):
    a = np.asarray(im).astype(np.float32)
    gh, gw = a.shape[:2]
    gn = np.zeros_like(a)
    for y in range(0, gh, 512):
        for x in range(0, gw, 512):
            hh, ww = min(512, gh - y), min(512, gw - x)
            gn[y:y+hh, x:x+ww] = grain[:hh, :ww]
    return Image.fromarray(np.clip(a * (1 - alpha) + (a * 0.5 + gn * 127.5) * alpha, 0, 255).astype(np.uint8))

def draw_cap(base, txt):
    W, H = base.size
    layer = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0))
    f2 = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 46 * 2)
    bbox = f2.getbbox(txt)
    tw, th_ = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (layer.width - tw) // 2 - bbox[0]
    ty = (980 * 2) - bbox[1] - th_ // 2
    px, py = 45 * 2, 20 * 2
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([tx - px, ty - py, tx + tw + px, ty + th_ + py], radius=16 * 2, fill=(35, 55, 58, 255))
    d.text((tx, ty), txt, font=f2, fill=(255, 255, 255, 255))
    layer = layer.resize((W, H), Image.LANCZOS)
    return Image.alpha_composite(base.convert('RGBA'), layer).convert('RGB')

def draw_sign(base, bbox=(1221, 202, 1654, 304)):
    W, H = base.size
    layer = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = [v * 2 for v in bbox]
    d.rounded_rectangle([x0, y0, x1, y1], radius=14 * 2, fill=(233, 227, 198, 255),
                        outline=(29, 89, 97, 255), width=6)
    fm = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 46)
    fs_ = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 23)
    m1 = d.textlength('校园印务室', font=fm)
    d.text(((x0 + x1 - m1) / 2, y0 + 28 - 10), '校园印务室', font=fm, fill=(29, 89, 97, 255))
    m2 = d.textlength('文印 / 装订', font=fs_)
    d.text(((x0 + x1 - m2) / 2, y1 - 50), '文印 / 装订', font=fs_, fill=(29, 89, 97, 255))
    layer = layer.resize((W, H), Image.LANCZOS)
    return Image.alpha_composite(base.convert('RGBA'), layer).convert('RGB')

def draw_banner(base, alpha=1.0):
    W, H = base.size
    layer = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = 1010 * 2, 118 * 2, 1714 * 2, 184 * 2
    op = int(255 * alpha)
    d.rounded_rectangle([x0, y0, x1, y1], radius=13 * 2, fill=(47, 87, 84, op))
    d.rectangle([x0 + 14 * 2, y0 + 8 * 2, x0 + 17 * 2, y1 - 8 * 2], fill=(203, 191, 142, op))
    f2 = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 36 * 2)
    d.text((1072 * 2, 118 * 2 + 16 * 2), '同样的房间，把选择还给人', font=f2, fill=(242, 225, 183, op))
    layer = layer.resize((W, H), Image.LANCZOS)
    return Image.alpha_composite(base.convert('RGBA'), layer).convert('RGB')

def shot_stats(a, b):
    c = av.open(str(FINAL))
    ms, sds = [], []
    for i, f in enumerate(c.decode(video=0)):
        if a <= i < b and (i - a) % 4 == 0:
            m = f.to_ndarray(format='rgb24').astype(np.float64)
            ms.append([m[..., j].mean() for j in range(3)])
            sds.append([m[..., j].std() for j in range(3)])
        if i >= b:
            break
    c.close()
    return np.array(ms).mean(0), np.array(sds).mean(0)

sys.path.insert(0, str(E7))
from stab import estimate_cum_offsets, plan_zoom, affine_for

def process_shot(sid, a, b, run_path):
    c = av.open(str(run_path))
    src = [f.to_ndarray(format='rgb24') for f in c.decode(video=0)]
    c.close()
    n = b - a
    clip = [src[min(round(i * 24 / 25), len(src) - 1)] for i in range(n)]
    cml = [x.astype(np.float64) for x in clip]
    cm_ = np.array([[x[..., j].mean() for j in range(3)] for x in cml]).mean(0)
    cs = np.array([[x[..., j].std() for j in range(3)] for x in cml]).mean(0)
    sm, ss = shot_stats(a, b)
    ratio = np.clip(ss / np.maximum(cs, 1e-4), 0.75, 1.3)

    def rh(x):
        y = (x.astype(np.float32) - cm_) * ratio + sm
        return np.clip((1 - RH) * x + RH * y, 0, 255).astype(np.uint8)

    cum = estimate_cum_offsets(clip)
    cum = cum - (cum.min() + cum.max()) / 2.0
    zoom, rng_px = plan_zoom(cum)
    use_stab = rng_px > 48
    if use_stab and rng_px > 400:
        # 大漂移：全稳需过深裁切 → 部分稳定（封顶偏移+固定 zoom），保边缘无黑带，残余缓慢滑移
        cap = 115.0
        scale = cap / max(1e-6, np.abs(cum).max())
        cum = cum * scale
        zoom = 1.2
        print(f'{sid} 大漂移 {rng_px:.0f}px → 部分稳定 scale={scale:.2f} zoom=1.2')
    elif use_stab:
        print(f'{sid} 去抖: 漂移 {rng_px:.0f}px → zoom {zoom:.3f}')

    frames = []
    for i, x in enumerate(clip):
        im0 = Image.fromarray(rh(x))
        if use_stab:
            im = im0.transform((1920, 1080), Image.AFFINE, affine_for(i, cum, zoom),
                               resample=Image.BICUBIC)
        else:
            im = im0.resize((1920, 1101), Image.LANCZOS).crop((0, 10, 1920, 1091))
        frames.append(im)

    for i in range(n):
        if sid == 'S01':
            frames[i] = draw_sign(frames[i])
        if sid == 'S45':
            frames[i] = draw_sign(frames[i], bbox=(1486, 151, 1890, 284))
        if sid == 'S48':
            li = i + (a - 7676)
            if 94 <= li < 196:
                al = min(1.0, max(0.0, (li - 94) / 8.0)) if li < 102 else 1.0
                if li >= 184:
                    al = max(0.35, 1.0 - (li - 184) / 12.0 * 0.65)
                frames[i] = draw_banner(frames[i], al)

    shot_no = {'S01': 1, 'S02': 2, 'S03': 3, 'S04': 4, 'S20': 20, 'S21': 21, 'S22': 22,
               'S23': 23, 'S24': 24, 'S45': 45, 'S46': 46, 'S47': 47, 'S48': 48}[sid]
    for ca, cb, txt in SHOTI[shot_no]['caps']:
        la, lb = max(0, ca - a), min(n, cb - a)
        if lb <= la:
            continue
        for i in range(la, lb):
            frames[i] = draw_cap(frames[i], txt)

    out = [add_grain(im) for im in frames]
    print(f'{sid} 处理完成 {n} 帧 (RH {cm_.round(0)}→{sm.round(0)})')
    return out

block_frames = {}
FORCE = set(sys.argv[1:]) or {'C'}
for blk, (ba, bb) in BLOCKS.items():
    ids = [(s, a, b) for s, a, b in SHOTS if ba <= a < bb]
    if not any(ready[s] for s, _a, _b in ids):
        continue
    bp = OUT / f'block{blk}_v3.mp4'
    if bp.exists() and blk not in FORCE:
        n_have = 0
        c0 = av.open(str(bp))
        for _ in c0.decode(video=0):
            n_have += 1
        c0.close()
        if n_have == bb - ba:
            block_frames[blk] = (ba, bb, n_have)
            print(f'块{blk} 复用 {bp.name}')
            continue
    allf = []

    def orig_frames(a, b):
        c = av.open(str(FINAL))
        fs = []
        for i, f in enumerate(c.decode(video=0)):
            if a <= i < b:
                fs.append(f.to_image())
            if i >= b:
                break
        c.close()
        return fs

    for sid, a, b in ids:
        if ready[sid]:
            allf += process_shot(sid, a, b, ready[sid])
        else:
            allf += orig_frames(a, b)
            print(f'{sid} 缺 → 原片帧 {b - a} 张')
    bp = OUT / f'block{blk}_v3.mp4'
    with av.open(str(bp), 'w', format='mp4') as co:
        vs = co.add_stream('libx264')
        vs.width, vs.height, vs.pix_fmt = 1920, 1080, 'yuv420p'
        vs.time_base = Fraction(1, 25)
        vs.framerate = Fraction(25, 1)
        vs.codec_context.options = {'crf': '18', 'preset': 'slow'}
        for i, f in enumerate(allf):
            vf = av.VideoFrame.from_image(f)
            vf.pts = i
            for pkt in vs.encode(vf):
                co.mux(pkt)
        for pkt in vs.encode():
            co.mux(pkt)
    block_frames[blk] = (ba, bb, len(allf))
    print(f'块{blk} → {bp.name} {len(allf)} 帧')

TOTAL = 7938
vp = OUT / 'final_v3_video.mp4'
dec = {}
for blk, (ba, bb, n) in block_frames.items():
    co = av.open(str(OUT / f'block{blk}_v3.mp4'))
    dec[blk] = (ba, bb, iter(co.decode(video=0)), co)
cf = av.open(str(FINAL))
with av.open(str(vp), 'w', format='mp4') as co:
    vs = co.add_stream('libx264')
    vs.width, vs.height, vs.pix_fmt = 1920, 1080, 'yuv420p'
    vs.time_base = Fraction(1, 25)
    vs.framerate = Fraction(25, 1)
    vs.codec_context.options = {'crf': '18', 'preset': 'slow'}
    for i, f in enumerate(cf.decode(video=0)):
        src_blk = None
        for blk, (ba, bb, n) in block_frames.items():
            if ba <= i < bb:
                src_blk = blk
                break
        if src_blk:
            img = next(dec[src_blk][2]).to_image()
        else:
            img = f.to_image()
        vf = av.VideoFrame.from_image(img)
        vf.pts = i
        for pkt in vs.encode(vf):
            co.mux(pkt)
        if i % 1000 == 0:
            print('总装', i)
    for pkt in vs.encode():
        co.mux(pkt)
cf.close()
for k, v in dec.items():
    v[3].close()
print('视频轨 →', vp.name, vp.stat().st_size)

import subprocess as sp
final_out = ST / 'final_v3.mp4'
r = sp.run([FFMPEG, '-y', '-i', str(vp), '-i', str(FINAL),
            '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy', str(final_out)],
           capture_output=True, text=True)
print('合流', 'ok' if r.returncode == 0 else r.stderr[-300:],
      final_out.stat().st_size if final_out.exists() else '-')
