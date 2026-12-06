# -*- coding: utf-8 -*-
"""r6 终装配 v2：前缀二分迭代定位 + 静音替换，以磁盘 .aac 解码结果为准。
收敛条件：全量解码 0 错误或达最大轮数。
"""
import io, sys, os, json, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

R = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\_plans"
FF = R + r"\_ff\unz\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe"
d6 = io.open(R + r"\bsd-r6_check.mp4", "rb").read()
meta = json.load(io.open(R + r"\bsd-r6_frames_final.json", encoding="utf-8"))
frames = [tuple(x) for x in meta["frames"]]
OUT = R + r"\bsd-r6_audio.aac"
POOL = ThreadPoolExecutor(max_workers=6)
TMP = tempfile.mkdtemp(prefix="r6fin2_")
SIL = bytes.fromhex("de02004c61766336332e32302e31303000422007910438")
sub = {}  # 帧下标 -> True（静音）
print("输入帧 %d" % len(frames))


def frame_bytes(i):
    f = frames[i]
    return SIL if sub.get(i) else d6[f[0]:f[1]]


def write_out():
    with io.open(OUT, "wb") as fh:
        for i in range(len(frames)):
            p = frame_bytes(i)
            fl = 7 + len(p)
            fh.write(bytes([0xFF, 0xF1, 0x40, 0x80 | ((fl >> 11) & 0x3), (fl >> 3) & 0xFF,
                            ((fl & 0x7) << 5) | 0x1F, 0xFC]) + p)


def decode_file():
    r = subprocess.run([FF, "-hide_banner", "-v", "error", "-i", OUT, "-f", "null", "-"],
                       capture_output=True, timeout=120)
    out = (r.stderr or b"").decode("utf-8", "replace")
    return sum(out.count(x) for x in ("Error submitting", "Decoding error", "exceeds limit", "band_types", "not allowed"))


def _errs_idx_impl(idxs, slot):
    p = os.path.join(TMP, "t%d.aac" % slot)
    with io.open(p, "wb") as fh:
        for i in idxs:
            q = frame_bytes(i)
            fl = 7 + len(q)
            fh.write(bytes([0xFF, 0xF1, 0x40, 0x80 | ((fl >> 11) & 0x3), (fl >> 3) & 0xFF,
                            ((fl & 0x7) << 5) | 0x1F, 0xFC]) + q)
    r = subprocess.run([FF, "-hide_banner", "-v", "error", "-i", p, "-f", "null", "-"],
                       capture_output=True, timeout=120)
    out = (r.stderr or b"").decode("utf-8", "replace")
    return sum(out.count(x) for x in ("Error submitting", "Decoding error", "exceeds limit", "band_types", "not allowed"))


def errs_idx(idxs):
    return _errs_idx_impl(idxs, 0)


write_out()
n_err = decode_file()
print("初始错误包：%d" % n_err)

for rnd in range(8):
    if n_err == 0:
        break
    # 分组找坏组
    G = 48
    groups = []
    g = 0
    while g < len(frames):
        g1 = min(g + G, len(frames))
        if errs_idx(list(range(g, g1))) > 0:
            groups.append((g, g1))
        g = g1
    print("第 %d 轮：坏组 %d 个 %s" % (rnd, len(groups), [x for x, _ in groups][:6]))
    new_sub = 0
    for g, g1 in groups:
        # 前缀二分：最小 j 使 [g..g+j) 有错
        lo, hi = 1, g1 - g
        if errs_idx(list(range(g, g + 1))) > 0:
            j = 1
        else:
            found = None
            while lo < hi:
                mid = (lo + hi) // 2
                if errs_idx(list(range(g, g + mid))) > 0:
                    hi = mid
                else:
                    lo = mid + 1
            j = lo
        # j 帧可能是受害者，前一并静音（污染源）
        for cand in (g + j - 1, g + j):
            if 0 <= cand < len(frames) and cand not in sub:
                sub[cand] = True
                new_sub += 1
    write_out()
    n_err = decode_file()
    print("  新静音 %d 帧 → 错误包 %d" % (new_sub, n_err))

write_out()
n_err = decode_file()
print("收敛：静音帧 %d，全量解码错误包 %d" % (len(sub), n_err))
json.dump({"frames": [[a, b] for a, b in frames],
           "silenced_idx": sorted(sub.keys()),
           "silenced_spans": [[frames[i][0], frames[i][1]] for i in sorted(sub)],
           "decode_errors": n_err},
          io.open(R + r"\bsd-r6_frames_final2.json", "w"), indent=1)
