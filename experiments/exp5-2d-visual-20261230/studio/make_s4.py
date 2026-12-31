"""Rebuild S4: render four shots in parallel, mux with PyAV, measure the delivered MP4."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
PY = r'D:\ComfyUI_windows_portable\python_embeded\python.exe'
OUT = ROOT / 's4'
FRAMES = OUT / 'frames'
LOGS = OUT / 'logs'
FPS = 25
BASELINE = 700


def render_all():
    FRAMES.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    jobs = []
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as pool:
        for i in range(4):
            jobs.append(pool.submit(subprocess.run, [PY, '-B', '-X', 'utf8', str(ROOT / 'film.py'),
                                                     '--shot', str(i), '--frames', str(FRAMES),
                                                     '--log', str(LOGS / f'shot{i+1}.json')],
                                    cwd=str(ROOT), check=False, capture_output=True, text=True))
        for job in as_completed(jobs):
            r = job.result()
            print(f'shot {r.returncode}, {r.stderr[-450:]}', flush=True)
            if r.returncode: raise SystemExit(r.returncode)
    print(f'rendered all shots in {time.time() - t0:.1f}s', flush=True)


def encode():
    import av
    order = [FRAMES / f'{i:04d}.png' for i in range(BASELINE)]
    missing = [p.name for p in order if not p.is_file()]
    if missing: raise FileNotFoundError(missing)
    dest = OUT / 'final.mp4'
    container = av.open(str(dest), 'w', format='mp4', options={'movflags': 'faststart'})
    stream = container.add_stream('libx264', rate=FPS)
    stream.width = 1920; stream.height = 1080
    stream.pix_fmt = 'yuv420p'; stream.codec_tag = 'avc1'
    stream.options = {'crf': '17', 'preset': 'slow', 'profile': 'high', 'level': '4.1',
                      'g': '50', 'keyint_min': '25', 'sc_threshold': '40', 'bf': '2',
                      'x264-params': 'colorprim=bt709:transfer=bt709:colormatrix=bt709'}
    from PIL import Image
    t0 = time.time()
    for i, path in enumerate(order):
        with Image.open(path) as src:
            frame = av.VideoFrame.from_image(src.convert('RGB'))
            frame.pts = i
        for packet in stream.encode(frame): container.mux(packet)
    for packet in stream.encode(): container.mux(packet)
    container.close()
    print(f'encoded {dest.name} in {time.time() - t0:.1f}s', flush=True)
    return dest


def probe():
    import av
    import numpy as np
    from PIL import Image, ImageChops
    result = {}
    dest = OUT / 'final.mp4'
    with av.open(str(dest)) as f:
        v = f.streams.video[0]
        fmt = getattr(v, 'format', None)
        result['container'] = {'format': f.format.name, 'duration_s': f.duration / 1e6,
                               'audio_streams': len(f.streams.audio),
                               'size_bytes': dest.stat().st_size, 'bit_rate_bps': f.bit_rate,
                               'video_tb_s': float(v.time_base)}
        result['video'] = {'codec': v.codec_context.name, 'width': v.width, 'height': v.height,
                           'fps': round(float(v.average_rate), 3), 'pix_fmt': v.codec_context.pix_fmt,
                           'frames_reported': v.frames, 'profile': v.codec_context.profile}
    previous = None; decoded = 0; pts = []; scene_scores = []
    estimates = {}
    with av.open(str(dest)) as f:
        for frame in f.decode(video=0):
            pts.append(float(frame.time))
            arr = frame.reformat(width=320, height=180, format='rgb24').to_ndarray().astype('f')
            if previous is not None:
                d = abs(arr - previous).mean(); scene_scores.append((decoded - 1, decoded, round(float(d), 4)))
            previous = arr; decoded += 1
    cuts = list(range(175, BASELINE, 175))
    # Both the colour jump and a genuine time-base jump must appear at each hard cut.
    reported = []
    for c in cuts:
        around = [s for s in scene_scores if c - 3 <= s[0] <= c + 2]
        strongest = max(around, key=lambda s: s[2])
        reported.append(dict(at_expected_frame=c, second=c / FPS, strongest_step=strongest,
                             at_cut=next(s[2] for s in around if s[1] == c),
                             detected=strongest[0] == c - 1 and strongest[2] > 0.4))
    result['cuts'] = reported
    result['video'].update(frames_decoded=decoded, seconds_first_last=round(pts[-1] - pts[0] + 1 / FPS, 4),
                           pts_start=pts[0], pts_end=pts[-1])
    # Sampling: all cuts + interiors; exact source->decode PSNR on eight representative frames.
    picks = [0, 55, 92, 146, 174, 175, 235, 310, 350, 400, 455, 524, 525, 600, 672, 699]
    def psnr(a, b):
        import math
        mse = ((a.astype('f') - b.astype('f')) ** 2).mean()
        return round(10 * math.log10(255 * 255 / mse), 2) if mse else 99.
    with av.open(str(dest)) as f:
        for i, frame in enumerate(f.decode(video=0)):
            if i in picks:
                arr = frame.to_ndarray(format='rgb24')
                with Image.open(FRAMES / f'{i:04d}.png') as im:
                    estimates[i] = psnr(arr, __import__('numpy').asarray(im.convert('RGB')))
    result['sample_psnr_db_rgb'] = estimates
    result['color_range'] = fmt.name if fmt else 'yuv420p'
    result['passed'] = (decoded == BASELINE and result['video']['width'] == 1920 and result['video']['height'] == 1080
                        and result['video']['codec'] == 'h264' and result['video']['fps'] == 25.0
                        and abs(result['container']['duration_s'] - BASELINE / FPS) <= .04
                        and result['video']['pix_fmt'] == 'yuv420p' and all(x['detected'] for x in reported)
                        and result['container']['audio_streams'] == 0 and min(estimates.values()) >= 30.)
    return result


REVIEW = (0, 50, 70, 174, 215, 265, 295, 345,
          350, 400, 455, 524, 525, 600, 672, 699)
SHOT2 = range(175, 350, 10)
GAIT = tuple(sorted(set(range(40, 81, 5)).union((42, 44, 57, 59, 62, 63, 64, 77, 79))))
GAIT_COLS = 6
GAIT_SIZE = (20 + GAIT_COLS*596, 112 + (len(GAIT)//GAIT_COLS)*1164)


def _gait_sheet(frames):
    """Decode is upstream. Only the contact board gets projected rig guides, never the film."""
    from PIL import Image, ImageDraw, ImageFont
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))  # embedded interpreter omits the script directory
    import gait
    feet = {n: gait.pose(n)['feet'] for n in GAIT}
    # Each foot has its own ground depth. Keep the two mid-stance references fixed,
    # even after toe-off; at heel strike the lifted toe need not equal the flat toe.
    sides = ((-1, 'L  /  NEAR', 70, '#FFBC74'), (1, 'R  /  FAR', 50, '#66ECED'))
    full_box = (64, 100, 904, 1080)
    shoe_box = (288, 810, 768, 1080)
    ink, paper = '#14272D', '#FFF1D3'
    board = Image.new('RGB', GAIT_SIZE, ink)
    draw = ImageDraw.Draw(board)
    title, big, label, small = [ImageFont.load_default(size=s) for s in (34, 26, 21, 18)]
    draw.text((20, 14), '01   /   FOOT CONTACT     +     FIXED CAMERA     /     25 FPS', font=title, fill=paper)
    draw.text((20, 62), 'MP4   /   FULL BODY  +  SAME-FRAME DETAIL      |      RIG OVERLAY:  ring = toe now,  cross = flat toe,  dashed = ground      |      dX = offset from cross in 1080p px,  +pitch = heel up', font=label, fill='#DBEAED')
    for j, n in enumerate(GAIT):
        x, y = 20 + (j % GAIT_COLS)*596, 112 + (j // GAIT_COLS)*1164
        draw.rectangle((x, y, x+575, y+1139), fill='#253F45')
        draw.text((x+12, y+5), f'F {n:03d}    /    {n/FPS:.2f} s', font=big, fill=paper)
        draw.text((x+561, y+20), 'KEY' if n % 5 else '0.20 s', font=small, fill='#FFDB8F', anchor='rm')
        im = frames[n]
        board.paste(im.resize((576, 672), Image.Resampling.LANCZOS, box=full_box), (x, y+40))
        detail = im.resize((576, 324), Image.Resampling.LANCZOS, box=shoe_box)
        guide = ImageDraw.Draw(detail)

        def project(toe):
            u, v = toe
            return (round((960 + 1.18*(u-960) - shoe_box[0])*1.2),
                    round((540 + 1.18*(v-560) - shoe_box[1])*1.2))

        for col, (side, name, anchor, color) in enumerate(sides):
            ref = feet[anchor][side]['toe']
            ax, ay = project(ref)
            for u in range(col*8, 576, 16):
                guide.line((u, ay, u+6, ay), fill=ink, width=3)
                guide.line((u, ay, u+6, ay), fill=color)
            for v in range(ay-96, ay+47, 12):
                guide.line((ax, v, ax, v+4), fill=ink, width=3)
                guide.line((ax, v, ax, v+4), fill=color)
            for stroke, width in ((ink, 5), (color, 2)):
                guide.line((ax-6, ay, ax+6, ay), fill=stroke, width=width)
                guide.line((ax, ay-6, ax, ay+6), fill=stroke, width=width)
            foot = feet[n][side]
            dx = (foot['toe'][0]-ref[0])*1.18
            tx = x + 12 + col*288
            draw.text((tx, y+1044), name, fill=color, font=label)
            draw.text((tx+132, y+1044), foot['stage'].upper(), fill=paper, font=label)
            draw.text((tx, y+1076), f"Pitch {foot['pitch']:+.1f} deg", fill='#E5F1EA', font=small)
            draw.text((tx, y+1104), f'dX {dx:+.1f} px   /   ref F{anchor}', fill='#E5F1EA', font=small)
        for side, name, _, color in sides:
            u, v = project(feet[n][side]['toe'])
            radius = 11 if side == 1 else 16
            for r, width, stroke in ((radius+1, 5, ink), (radius, 3, color)):
                guide.ellipse((u-r, v-r, u+r, v+r), outline=stroke, width=width)
            guide.text((u+side*23, v-22), name[0], anchor='mm', fill=color,
                       stroke_fill=ink, stroke_width=2, font=label)
        board.paste(detail, (x, y+712))
    return board


def dense_sheet(frames, *, gait=False):
    """Static 1080p coordinates throughout: no recentering or tracking."""
    from PIL import Image, ImageDraw, ImageFont
    if gait:
        return _gait_sheet(frames)
    picks, cols, w, h = SHOT2, 6, 616, 540
    title = '02   /   ACTING                               0.4 s     /     POSE   +   DETAIL   +   FULL FRAME'
    panels = [((200, 0, 776, 1080), (288, 540), (0, 0)),
              ((264, 32, 744, 560), (320, 352), (296, 0)),
              (None, (320, 180), (296, 360))]
    gap, top, label = 24, 80, 44
    board = Image.new('RGB', (gap + cols * (w + gap), top + 3 * (h + label + gap)), '#14272D')
    draw = ImageDraw.Draw(board)
    big, small = ImageFont.load_default(size=29), ImageFont.load_default(size=21)
    draw.text((gap, 21), title, fill='#FFF1D3', font=big)
    for j, n in enumerate(picks):
        x = gap + (j % cols) * (w + gap)
        y = top + (j // cols) * (h + label + gap)
        draw.rectangle((x, y, x+w-1, y+label-1), fill='#253F45')
        draw.rectangle((x, y, x+5, y+label-1), fill='#F4B84A')
        draw.text((x+17, y+5), f'{n/FPS:.1f} s', font=big, fill='#FFDB8F')
        draw.text((x+w-14, y+22), f'F {n:03d}', anchor='rm', font=small, fill='#E5F1EA')
        for box, size, (dx, dy) in panels:
            panel = frames[n].resize(size, Image.Resampling.LANCZOS, box=box)
            board.paste(panel, (x+dx, y+label+dy))
    return board


def review_grid():
    """Decode all three review boards from the same final MP4 pass."""
    import av
    from PIL import Image
    wanted = set(REVIEW).union(SHOT2, GAIT)
    got = {}
    with av.open(str(OUT / 'final.mp4')) as f:
        for i, frame in enumerate(f.decode(video=0)):
            if i in wanted:
                if (frame.width, frame.height) != (1920, 1080) or abs(frame.time - i/FPS) > .001:
                    raise ValueError(f'Unexpected format or timestamp at frame {i}')
                got[i] = frame.to_image().convert('RGB')
    if wanted - got.keys():
        raise RuntimeError(f'Missing review frames: {sorted(wanted - got.keys())}')
    sheet = Image.new('RGB', (1920, 1080))
    for j, n in enumerate(REVIEW):
        sheet.paste(got[n].resize((480, 270), Image.Resampling.LANCZOS), (j % 4 * 480, j // 4 * 270))
    sheet.save(OUT / 'review.png')
    dense_sheet(got).save(OUT / 'dense_shot2.png')
    dense_sheet(got, gait=True).save(OUT / 'dense_gait.png')


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if mode in ('all', 'render'): render_all()
    if mode in ('all', 'encode'): encode()
    if mode in ('all', 'probe', 'review'):
        report = probe()
        (OUT / 'video_qc.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
        review_grid()
        print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
        return 0 if report['passed'] else 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
