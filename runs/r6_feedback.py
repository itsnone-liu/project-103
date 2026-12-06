# -*- coding: utf-8 -*-
"""r6 音频分区反馈修复 v2（两阶段，无就地重建 bug）：
阶段1：分组+二分定位坏块
阶段2：每坏块枚举备选分区（SIG2∪A1 候选），按 k 先验+签名强度排序，序列解码选首个干净解
阶段3：一次性重建 frames，重写 .aac，全量复验
"""
import io, sys, os, json, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

R = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\_plans"
FF = R + r"\_ff\unz\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe"
LO, HI, KMAX = 6, 1000, 5
KPREF = {4: 0, 3: 1, 2: 2, 1: 3, 5: 4}
POOL = ThreadPoolExecutor(max_workers=6)
TID = [0] * 64
TMP = tempfile.mkdtemp(prefix="aacfb2_")

meta = json.load(io.open(R + r"\bsd-r6_frames.json", encoding="utf-8"))
d6 = io.open(R + r"\bsd-r6_check.mp4", "rb").read()
events6 = [(k, s, e) for k, s, e in meta["events6"]]
frames6 = [tuple(x) for x in meta["frames6"]]
SIG2 = set(bytes.fromhex(x) for x in meta["sigs"]["sig2"])
SIG3 = set(bytes.fromhex(x) for x in meta["sigs"]["sig3"])
SIG4 = set(bytes.fromhex(x) for x in meta["sigs"]["sig4"])
A1 = {0x21, 0xDE}

chunks = []
fi = 0
for k, s, e in events6:
    if k != "A":
        continue
    idxs = []
    while fi < len(frames6) and frames6[fi][0] < e:
        idxs.append(fi)
        fi += 1
    chunks.append((s, e, idxs))
print("块 %d，帧 %d" % (len(chunks), len(frames6)))


def adts(a, b):
    payload = d6[a:b]
    fl = 7 + len(payload)
    return bytes([0xFF, 0xF1, 0x40, 0x80 | ((fl >> 11) & 0x3), (fl >> 3) & 0xFF,
                  ((fl & 0x7) << 5) | 0x1F, 0xFC]) + payload


def _errs_impl(spans, slot):
    p = os.path.join(TMP, "t%d.aac" % slot)
    with io.open(p, "wb") as f:
        for a, b in spans:
            f.write(adts(a, b))
    r = subprocess.run([FF, "-hide_banner", "-v", "error", "-i", p, "-f", "null", "-"],
                       capture_output=True, timeout=120)
    out = (r.stderr or b"").decode("utf-8", "replace")
    return sum(out.count(x) for x in ("Error submitting", "Decoding error", "exceeds limit", "band_types", "not allowed"))


def errs(spans):
    import threading
    slot = threading.get_ident() % 64
    return _errs_impl(spans, slot)


def errs_many(list_of_spans):
    """并行测多组，返回错误数列表。"""
    futs = [POOL.submit(_errs_impl, sp, i) for i, sp in enumerate(list_of_spans[:64])]
    return [f.result() for f in futs]


# —— 阶段1：分组+二分定位 ——
bad_chunks = []


def bisect(ci0, ci1):
    if ci1 - ci0 == 1:
        bad_chunks.append(ci0)
        return
    mid = (ci0 + ci1) // 2
    spans = []
    for s, e, idxs in chunks[ci0:mid]:
        spans.extend(frames6[i] for i in idxs)
    if errs(spans) > 0:
        bisect(ci0, mid)
    spans = []
    for s, e, idxs in chunks[mid:ci1]:
        spans.extend(frames6[i] for i in idxs)
    if errs(spans) > 0:
        bisect(mid, ci1)


G = 64
g = 0
while g < len(chunks):
    g1 = min(g + G, len(chunks))
    spans = []
    for s, e, idxs in chunks[g:g1]:
        spans.extend(frames6[i] for i in idxs)
    if errs(spans) > 0:
        bisect(g, g1)
    g = g1
print("坏块 %d 个" % len(bad_chunks))


# —— 阶段2：备选分区（并行测试）——
def all_partitions(s, e):
    seen = set()
    sols = []

    def enum(cand_pred):
        cands = sorted(q for q in range(s + 1, e) if cand_pred(q))

        def rec(pos, acc):
            if pos == e:
                if acc:
                    tp = tuple(acc)
                    if tp not in seen:
                        seen.add(tp)
                        sols.append(list(acc))
                return
            if len(acc) >= KMAX:
                return
            for c in [c for c in cands if c > pos] + [e]:
                ln = c - pos
                if ln < LO or ln > HI:
                    continue
                acc.append((pos, c))
                rec(c, acc)
                acc.pop()

        rec(s, [])

    enum(lambda q: d6[q:q+2] in SIG2)
    enum(lambda q: d6[q] in A1)
    return sols


def sigb(part):
    n = 0
    for a, b in part[1:]:
        if d6[a:a+4] in SIG4:
            n += 4
        elif d6[a:a+3] in SIG3:
            n += 2
    return n


fixes = {}
unfixed = []
for ci in bad_chunks:
    s, e, idxs = chunks[ci]
    cur = [frames6[i] for i in idxs]
    sols = all_partitions(s, e)
    sols = [p for p in sols if p != cur]
    sols.sort(key=lambda p: (KPREF.get(len(p), 9), -sigb(p)))
    if errs(cur) == 0:
        continue  # 误报
    batch = [cur] + sols[:63]
    res = errs_many(batch)
    best = None
    for p, n in zip(batch, res):
        if n == 0:
            best = p
            break
    if best is None and len(sols) > 63:
        res2 = errs_many(sols[63:63+64])
        for p, n in zip(sols[63:63+64], res2):
            if n == 0:
                best = p
                break
    if best is None:
        unfixed.append(ci)
        continue
    fixes[ci] = best
    if best != cur:
        print("  块 %d [%d,%d)：%d 帧 → %d 帧" % (ci, s, e, len(cur), len(best)))
print("换分区 %d 块；无解 %d：%s" % (
    sum(1 for c in fixes if fixes[c] != [frames6[i] for i in chunks[c][2]]),
    len(unfixed), unfixed[:20]))

# —— 阶段3：重建 ——
if fixes:
    for ci, p in fixes.items():
        s, e, idxs = chunks[ci]
        for i in idxs:
            frames6[i] = None
    frames6 = [f for f in frames6 if f is not None]
    for ci, p in fixes.items():
        s, e, idxs = chunks[ci]
        pos = 0
        while pos < len(frames6) and frames6[pos][0] < s:
            pos += 1
        frames6[pos:pos] = p

out_aac = R + r"\bsd-r6_audio.aac"
with io.open(out_aac, "wb") as f:
    for a, b in frames6:
        f.write(adts(a, b))
total = errs(frames6)
print("重建 bsd-r6_audio.aac：帧 %d，全量解码错误包 %d" % (len(frames6), total))
json.dump({"frames": [[a, b] for a, b in frames6], "decode_errors": total, "unfixed": unfixed},
          io.open(R + r"\bsd-r6_frames_final.json", "w"), indent=1)
