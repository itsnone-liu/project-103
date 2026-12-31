"""Experiment 6 r3 (v3) builder: render shot1 (250) + shot2 (200), encode, splice old tail.

Output frames: s4/frames_v3/0000.png .. 0449.png  (global frames 0..449 of the new film)
Then:  _v3_shot1.mp4 (250) + _v3_shot2.mp4 (200) + old tail (final.mp4 frames 350..699, stream
copy at its own IDR) -> s4/final_v3.mp4 via concat demuxer with -auto_convert 0.
The tail access units are asserted byte-identical to s4/final.mp4[350:700].
"""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import argparse
import hashlib
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
PY = r'D:\ComfyUI_windows_portable\python_embeded\python.exe'
OUT = ROOT / 's4'
FRAMES = OUT / 'frames_v3'
SRC = OUT / 'final.mp4'
DEST = OUT / 'final_v3.mp4'
N1, N2 = 250, 200
TAIL_START = 350
TAIL_N = 350


def render_chunk(args):
    shot, a, b = args
    sys.path.insert(0, str(ROOT))
    import film_v3 as fv
    for f in range(a, b):
        if shot == 1:
            _, _, comp = fv.render_shot1(f)
            comp.convert('RGB').save(FRAMES / f'{f:04d}.png', compress_level=1)
        else:
            _, _, comp = fv.render_shot2(f)
            comp.convert('RGB').save(FRAMES / f'{N1 + f:04d}.png', compress_level=1)
    return shot, a, b


def render(workers=5, chunk=25, shots=(1, 2)):
    FRAMES.mkdir(parents=True, exist_ok=True)
    jobs = []
    for shot, n in ((1, N1), (2, N2)):
        if shot not in shots:
            continue
        for a in range(0, n, chunk):
            jobs.append((shot, a, min(n, a + chunk)))
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for shot, a, b in pool.map(render_chunk, jobs):
            print(f'shot {shot} frames {a}-{b - 1} done  ({time.time() - t0:.0f}s)', flush=True)
    print(f'rendered {len(jobs)} chunks in {time.time() - t0:.0f}s', flush=True)


def encode_segment(first, count, dest):
    import av
    from PIL import Image
    with av.open(str(dest), 'w', format='mp4', options={'movflags': 'faststart'}) as c:
        out = c.add_stream('libx264', rate=25)
        out.width = 1920; out.height = 1080; out.pix_fmt = 'yuv420p'; out.codec_tag = 'avc1'
        out.options = {'crf': '17', 'preset': 'slow', 'profile': 'high', 'level': '4.1', 'g': '50',
                       'keyint_min': '25', 'sc_threshold': '40', 'bf': '2',
                       'x264-params': 'colorprim=bt709:transfer=bt709:colormatrix=bt709'}
        for i in range(count):
            with Image.open(FRAMES / f'{first + i:04d}.png') as src:
                im = src.convert('RGB')
            fr = av.VideoFrame.from_image(im); fr.pts = i
            for p in out.encode(fr): c.mux(p)
        for p in out.encode(): c.mux(p)
    return dest


def splice_checked():
    import imageio_ffmpeg
    import av
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    tail = OUT / '_v3_tail.mp4'
    cmd = [ff, '-hide_banner', '-loglevel', 'warning', '-y', '-ss', str(TAIL_START / 25), '-i', str(SRC),
           '-map', '0:v:0', '-c:v', 'copy', '-frames:v', str(TAIL_N), '-an',
           '-avoid_negative_ts', 'disabled', '-movflags', '+faststart', '-video_track_timescale', '12800',
           str(tail)]
    subprocess.run(cmd, check=True)
    lst = OUT / '_v3_concat.txt'
    lst.write_text("ffconcat version 1.0\nfile '%s'\nfile '%s'\nfile '%s'\n" % (
        (OUT / '_v3_shot1.mp4').as_posix(), (OUT / '_v3_shot2.mp4').as_posix(), tail.as_posix()), encoding='utf8')
    tmp = OUT / '_v3_joined.mp4'
    cmd = [ff, '-hide_banner', '-loglevel', 'warning', '-y', '-f', 'concat', '-safe', '0', '-auto_convert', '0',
           '-i', str(lst), '-map', '0:v:0', '-c:v', 'copy', '-movflags', '+faststart',
           '-video_track_timescale', '12800', str(tmp)]
    subprocess.run(cmd, check=True)
    with av.open(str(SRC)) as old, av.open(str(tmp)) as new:
        ap = [bytes(p) for p in old.demux(video=0) if p.pts is not None and p.size]
        bp = [bytes(p) for p in new.demux(video=0) if p.pts is not None and p.size]
        assert len(ap) == 700, len(ap)
        assert len(bp) == N1 + N2 + TAIL_N, len(bp)
        assert all(ap[k] == bp[N1 + N2 + (k - TAIL_START)] for k in range(TAIL_START, 700)), 'tail bytes changed'
    DEST.write_bytes(tmp.read_bytes())
    return DEST


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('step', choices=('render1', 'render2', 'render', 'encode', 'all'))
    ap.add_argument('--workers', type=int, default=5)
    a = ap.parse_args()
    if a.step == 'render1': render(a.workers, shots=(1,))
    if a.step == 'render2': render(a.workers, shots=(2,))
    if a.step == 'render': render(a.workers)
    if a.step in ('encode', 'all'):
        encode_segment(0, N1, OUT / '_v3_shot1.mp4')
        encode_segment(N1, N2, OUT / '_v3_shot2.mp4')
        print(splice_checked(), flush=True)


if __name__ == '__main__':
    main()
