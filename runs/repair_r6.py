# -*- coding: utf-8 -*-
"""r6 无损修复主脚本：
1) 走查（r5 100% 验证）→ V/A 块序列
2) DP 最优分区 → 音频帧（max 签名强度，平局取更少帧）
3) r5 自验 → 帧命中统计
4) r6：输出 Annex-B .h264 + ADTS .aac + 修复报告 JSON"""
import struct, io, sys, os, json, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

R = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\_plans"
NAL_CAP = 200000
AMAX_SCAN = 6000
LO, HI, KMAX = 6, 900, 5
SIG_TH = 5


def boxes(d, start, end):
    i = start
    out = []
    while i + 8 <= end:
        sz = struct.unpack(">I", d[i:i+4])[0]
        t = d[i+4:i+8].decode("latin1", "replace")
        if sz < 8:
            break
        out.append((t, i, sz))
        i += sz
    return out


def trak_tables(d, kind_want):
    mo = d.find(b"moov") - 4
    mo_sz = struct.unpack(">I", d[mo:mo+4])[0]
    for t, off, sz in boxes(d, mo+8, mo+mo_sz):
        if t != "trak":
            continue
        mdia = next(x for x in boxes(d, off+8, off+sz) if x[0] == "mdia")
        h = next(x for x in boxes(d, mdia[1]+8, mdia[1]+mdia[2]) if x[0] == "hdlr")
        if d[h[1]+16:h[1]+20] != kind_want:
            continue
        minf = next(x for x in boxes(d, mdia[1]+8, mdia[1]+mdia[2]) if x[0] == "minf")
        stbl = next(x for x in boxes(d, minf[1]+8, minf[1]+minf[2]) if x[0] == "stbl")
        st = {x[0]: x for x in boxes(d, stbl[1]+8, stbl[1]+stbl[2])}
        stsz = st["stsz"]
        _, uc = struct.unpack(">II", d[stsz[1]+12:stsz[1]+20])
        sizes = [struct.unpack(">I", d[stsz[1]+20+4*k:stsz[1]+24+4*k])[0] for k in range(uc)]
        stco = st["stco"]
        n = struct.unpack(">I", d[stco[1]+12:stco[1]+16])[0]
        offs = [struct.unpack(">I", d[stco[1]+16+4*k:stco[1]+20+4*k])[0] for k in range(n)]
        stsc = st["stsc"]
        ns = struct.unpack(">I", d[stsc[1]+12:stsc[1]+16])[0]
        scs = [struct.unpack(">III", d[stsc[1]+16+12*k:stsc[1]+28+12*k]) for k in range(ns)]
        return sizes, offs, scs
    return None, None, None


def audio_scs(d):
    mo = d.find(b"moov") - 4
    mo_sz = struct.unpack(">I", d[mo:mo+4])[0]
    for t, off, sz in boxes(d, mo+8, mo+mo_sz):
        if t != "trak":
            continue
        mdia = next(x for x in boxes(d, off+8, off+sz) if x[0] == "mdia")
        h = next(x for x in boxes(d, mdia[1]+8, mdia[1]+mdia[2]) if x[0] == "hdlr")
        if d[h[1]+16:h[1]+20] != b"soun":
            continue
        minf = next(x for x in boxes(d, mdia[1]+8, mdia[1]+mdia[2]) if x[0] == "minf")
        stbl = next(x for x in boxes(d, minf[1]+8, minf[1]+minf[2]) if x[0] == "stbl")
        st = {x[0]: x for x in boxes(d, stbl[1]+8, stbl[1]+stbl[2])}
        stsc = st["stsc"]
        ns = struct.unpack(">I", d[stsc[1]+12:stsc[1]+16])[0]
        return [struct.unpack(">III", d[stsc[1]+16+12*k:stsc[1]+28+12*k]) for k in range(ns)]
    return None


class Walker:
    def __init__(self, d, md_e):
        self.d = d
        self.md_e = md_e

    def nal_ok(self, p):
        d, e = self.d, self.md_e
        if p + 8 > e:
            return False
        L = struct.unpack(">I", d[p:p+4])[0]
        if L < 2 or L > NAL_CAP or p + 4 + L > e:
            return False
        b = d[p+4]
        if b & 0x80:
            return False
        t = b & 0x1F
        return t != 0 and t <= 12

    def chain_end(self, p):
        d, e = self.d, self.md_e
        q, last = p, p
        while q + 8 <= e:
            L = struct.unpack(">I", d[q:q+4])[0]
            if L < 2 or L > NAL_CAP or q + 4 + L > e or d[q+4] & 0x80 or not (1 <= (d[q+4] & 0x1F) <= 12):
                break
            last = q + 4 + L
            q = last
        return last

    def video_start_ok(self, p):
        d, e = self.d, self.md_e
        if d[p] != 0x00 or not self.nal_ok(p):
            return False
        # 允许前导非切片 NAL（SEI/AUD/SPS/PPS，最多 4 个）后跟切片
        q = p
        for _ in range(5):
            L = struct.unpack(">I", d[q:q+4])[0]
            t = d[q+4] & 0x1F
            if d[q+4] & 0x80:
                return False
            if t in (1, 5):
                return bool(d[q+5] & 0x80)
            if t not in (6, 9, 7, 8):
                return False
            q += 4 + L
            if q + 8 > e or not self.nal_ok(q):
                return False
        return False

    def partitions_ok(self, s, q, SIG2):
        d = self.d
        cands = sorted(x for x in range(s + 1, q) if d[x:x+2] in SIG2)
        found = [False]

        def rec(pos, cnt):
            if found[0]:
                return
            if pos == q:
                found[0] = cnt > 0
                return
            if cnt >= KMAX:
                return
            for c in [c for c in cands if c > pos] + [q]:
                ln = c - pos
                if ln < LO or ln > HI:
                    continue
                rec(c, cnt + 1)
                if found[0]:
                    return

        rec(s, 0)
        return found[0]

    def walk(self, md_s, sigs):
        d, e = self.d, self.md_e
        SIG2, SIG3, SIG4, A1 = sigs

        p = md_s
        events = []
        guard = 0
        fallbacks = 0
        while p < e:
            guard += 1
            if guard > 60000:
                raise RuntimeError("walk guard")
            if self.video_start_ok(p):
                ce = self.chain_end(p)
                if ce <= p:
                    p += 1
                    continue
                events.append(("V", p, ce))
                p = ce
            else:
                w = min(p + AMAX_SCAN, e)
                cands = []
                q = p + 8
                while q < w:
                    if self.video_start_ok(q):
                        cands.append(q)
                    q += 1
                chosen = None
                for q in cands:
                    ce = self.chain_end(q)
                    if ce >= e or (d[ce] in A1 and d[ce:ce+2] in SIG2):
                        if self.partitions_ok(p, q, SIG2):
                            chosen = q
                            break
                if chosen is None:
                    fallbacks += 1
                    chosen = cands[0] if cands else e
                events.append(("A", p, chosen))
                p = chosen
        return events, fallbacks


def dp_partition(d, s, e, sigs):
    """两档候选：先 SIG2（r5 实测 26,643/26,656 命中）；无解才用裸 A1。
    逐 k DP 取 max Σ签名强度，按 k 先验 {4:0,3:1,2:2,1:3,5:4} 选档。"""
    SIG2, SIG3, SIG4, A1 = sigs

    def bonus(q):
        if q == e:
            return 0
        if d[q:q+4] in SIG4:
            return 4
        if d[q:q+3] in SIG3:
            return 2
        return 0

    def run(cand_pred):
        cands = sorted(q for q in range(s + 1, e) if cand_pred(q))
        nodes = [s] + cands + [e]
        best_per_k = {}
        for k in range(1, KMAX + 1):
            best = {s: (0, ())}
            for _ in range(k):
                nxt = {}
                for pos, (b0, path) in best.items():
                    for q in nodes:
                        if q <= pos:
                            continue
                        ln = q - pos
                        if ln < LO or ln > HI:
                            continue
                        cand = (b0 + bonus(q), path + (q,))
                        old = nxt.get(q)
                        if old is None or cand[0] > old[0]:
                            nxt[q] = cand
                best = nxt
                if not best:
                    break
            if e in best:
                best_per_k[k] = best[e]
        return best_per_k

    best_per_k = run(lambda q: d[q:q+2] in SIG2)
    if not best_per_k:
        best_per_k = run(lambda q: d[q] in A1)
    if not best_per_k:
        return None
    KPREF = {4: 0, 3: 1, 2: 2, 1: 3, 5: 4}
    k_chosen = sorted(best_per_k, key=lambda k: (KPREF.get(k, 9), -best_per_k[k][0]))[0]
    sigb, bounds = best_per_k[k_chosen]
    starts = [s] + list(bounds[:-1])
    return list(zip(starts, bounds))


def build_sigs(d, true_frames):
    c2 = collections.Counter(d[p:p+2] for p in true_frames)
    c3 = collections.Counter(d[p:p+3] for p in true_frames)
    c4 = collections.Counter(d[p:p+4] for p in true_frames)
    return (
        set(k for k, v in c2.items() if v >= SIG_TH),
        set(k for k, v in c3.items() if v >= SIG_TH),
        set(k for k, v in c4.items() if v >= SIG_TH),
        {0x21, 0xDE},
    )


def full_run(d, md_s, md_e, sigs, label):
    w = Walker(d, md_e)
    events, fb = w.walk(md_s, sigs)
    nv = sum(1 for x in events if x[0] == "V")
    na = sum(1 for x in events if x[0] == "A")
    frames = []
    dp_fail = 0
    for k, s, e in events:
        if k != "A":
            continue
        part = dp_partition(d, s, e, sigs)
        if part is None:
            part = [(s, e)]
            dp_fail += 1
        frames.extend(part)
    vbytes = sum(e - s for k, s, e in events if k == "V")
    print("[%s] V=%d A=%d fallback=%d dp_fail=%d 音频帧=%d 视频字节=%d" % (
        label, nv, na, fb, dp_fail, len(frames), vbytes))
    return events, frames


# —— r5：真值 + 签名 + 自验 ——
d5 = io.open(R + r"\bsd-r5_ref.mp4", "rb").read()
mdat5 = d5.find(b"mdat") - 4
mdat5_sz = struct.unpack(">I", d5[mdat5:mdat5+4])[0]
md5_s, md5_e = mdat5 + 8, mdat5 + mdat5_sz
asizes, aoffs, ascs = trak_tables(d5, b"soun")
if ascs is None:
    ascs = audio_scs(d5)

sci = 0
sample_base = 0
true_frames = []
for ci, o in enumerate(aoffs):
    while sci + 1 < len(ascs) and ascs[sci + 1][0] == ci + 1:
        sci += 1
    cur = ascs[sci][1]
    p = o
    for j in range(cur):
        true_frames.append(p)
        p += asizes[sample_base + j]
    sample_base += cur

SIGS = build_sigs(d5, true_frames)
events5, frames5 = full_run(d5, md5_s, md5_e, SIGS, "r5 自验")
tr = set(true_frames)
hit = sum(1 for a, b in frames5 if a in tr)
print("r5 帧命中 %d/%d；假帧 %d；真值漏检 %d" % (
    hit, len(frames5), len(frames5) - hit, len(tr - set(a for a, b in frames5))))

# —— r5 视频样本数核对（slice 起始 NAL 计数 vs stsz）——
def count_video_samples(d, events):
    n = 0
    for k, s, e in events:
        if k != "V":
            continue
        p = s
        while p + 8 <= e:
            L = struct.unpack(">I", d[p:p+4])[0]
            if L < 2 or p + 4 + L > e:
                break
            t = d[p+4] & 0x1F
            if t in (1, 5) and (d[p+5] & 0x80):
                n += 1
            p += 4 + L
    return n

vs_count = count_video_samples(d5, events5)
print("r5 视频样本核对：NAL 法 %d vs stsz %d" % (vs_count, len(trak_tables(d5, b"vide")[0])))

# —— r5 avcC 参数集 ——
def parse_avcc(d):
    mo = d.find(b"moov") - 4
    mo_sz = struct.unpack(">I", d[mo:mo+4])[0]
    for t, off, sz in boxes(d, mo+8, mo+mo_sz):
        if t != "trak":
            continue
        mdia = next(x for x in boxes(d, off+8, off+sz) if x[0] == "mdia")
        h = next(x for x in boxes(d, mdia[1]+8, mdia[1]+mdia[2]) if x[0] == "hdlr")
        if d[h[1]+16:h[1]+20] != b"vide":
            continue
        minf = next(x for x in boxes(d, mdia[1]+8, mdia[1]+mdia[2]) if x[0] == "minf")
        stbl = next(x for x in boxes(d, minf[1]+8, minf[1]+minf[2]) if x[0] == "stbl")
        stsd = next(x for x in boxes(d, stbl[1]+8, stbl[1]+stbl[2]) if x[0] == "stsd")
        avc1 = next(x for x in boxes(d, stsd[1]+16, stsd[1]+stsd[2]) if x[0] == "avc1")
        avcc = next(x for x in boxes(d, avc1[1]+8+78, avc1[1]+avc1[2]) if x[0] == "avcC")
        av = d[avcc[1]+8:avcc[1]+avcc[2]]
        out = []
        i = 6
        n_sps = av[5] & 0x1F
        for _ in range(n_sps):
            l = struct.unpack(">H", av[i:i+2])[0]
            i += 2
            out.append(av[i:i+l])
            i += l
        n_pps = av[i]
        i += 1
        for _ in range(n_pps):
            l = struct.unpack(">H", av[i:i+2])[0]
            i += 2
            out.append(av[i:i+l])
            i += l
        return out
    return []

PARAMS = parse_avcc(d5)
print("r5 参数集：%d 个（%s）" % (len(PARAMS), [p[0] & 0x1F for p in PARAMS]))

# —— r6 提取 ——
d6 = io.open(R + r"\bsd-r6_check.mp4", "rb").read()
mdat6 = d6.find(b"mdat") - 4
mdat6_sz = struct.unpack(">I", d6[mdat6:mdat6+4])[0]
if mdat6_sz == 0:
    mdat6_sz = len(d6) - mdat6  # size=0 = 延伸至 EOF（ffmpeg 被杀时未回填）
md6_s, md6_e = mdat6 + 8, mdat6 + mdat6_sz
print("r6：文件 %d B，mdat [%d, %d) = %d B" % (len(d6), md6_s, md6_e, mdat6_sz - 8))
events6, frames6 = full_run(d6, md6_s, md6_e, SIGS, "r6 提取")

SC = b"\x00\x00\x00\x01"
h264 = io.open(R + r"\bsd-r6_video.h264", "wb")
for p in PARAMS:
    h264.write(SC + p)
nals = 0
for k, s, e in events6:
    if k != "V":
        continue
    p = s
    while p + 8 <= e:
        L = struct.unpack(">I", d6[p:p+4])[0]
        if L < 2 or p + 4 + L > e:
            break
        h264.write(SC + d6[p+4:p+4+L])
        nals += 1
        p += 4 + L
h264.close()

# ADTS：AAC-LC(2)、sf_index=0(96000)、双声道
def adts(payload):
    fl = 7 + len(payload)
    return bytes([
        0xFF, 0xF1,
        ((2 - 1) << 6) | (0 << 2) | (2 >> 2),
        ((2 & 0x3) << 6) | ((fl >> 11) & 0x3),
        (fl >> 3) & 0xFF,
        ((fl & 0x7) << 5) | 0x1F,
        0xFC,
    ]) + payload

aac = io.open(R + r"\bsd-r6_audio.aac", "wb")
for a, b in frames6:
    aac.write(adts(d6[a:b]))
aac.close()

v_samples6 = count_video_samples(d6, events6)
a_dur6 = len(frames6) * 1024 / 96000
v_dur6 = v_samples6 * 512 / 12288
print("r6 输出：NAL=%d 视频样本≈%d（≈%.2fs）；音频帧=%d（%.2fs）" % (
    nals, v_samples6, v_dur6, len(frames6), a_dur6))
print("产物：bsd-r6_video.h264 / bsd-r6_audio.aac")
json.dump(
    {
        "r5_selfcheck": {"hit": hit, "total": len(frames5), "true": len(tr)},
        "r6": {"v_events": sum(1 for x in events6 if x[0] == "V"),
                "a_events": sum(1 for x in events6 if x[0] == "A"),
                "nals": nals, "v_samples": v_samples6, "a_frames": len(frames6),
                "a_dur_s": round(a_dur6, 2), "v_dur_s": round(v_dur6, 2)},
        "events6": [[k, s, e] for k, s, e in events6],
        "frames6": [[a, b] for a, b in frames6],
        "sigs": {
            "sig2": sorted(x.hex() for x in SIGS[0]),
            "sig3": sorted(x.hex() for x in SIGS[1]),
            "sig4": sorted(x.hex() for x in SIGS[2]),
        },
        "params": [p.hex() for p in PARAMS],
    },
    io.open(R + r"\bsd-r6_frames.json", "w", encoding="utf-8"),
    ensure_ascii=False, indent=1,
)
print("边界与签名已落盘 bsd-r6_frames.json")
