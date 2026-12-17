# -*- coding: utf-8 -*-
"""_ls_b3_scan.py — 逐句抓帧验墨迹：对指定段把 54 句中点各抓一帧，算正文墨迹(<1.2 空)与底部墨迹(>0.8 压字幕带)。

用法: python 景观设计基础/_ls_b3_scan.py ls-7-01 [ls-7-02 …]
输出: 每段一行 OK/BAD＋明细；截图落 runs/<seg>/out/scan/sNN.jpg
"""
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SCAN = ROOT / "景观设计基础" / "_ls_b3_scan.mjs"

for seg in sys.argv[1:]:
    tj = json.loads((ROOT / "audio" / f"timing_{seg}.json").read_text(encoding="utf-8"))
    starts, ends = tj["starts"], tj["ends"]
    total = float(tj["total"])
    times = [round((s + e) / 2, 2) for s, e in zip(starts, ends)]
    times = [t for t in times if t <= total - 0.5]
    outdir = ROOT / "runs" / seg / "out" / "scan"
    outdir.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["node", str(SCAN), f"--html=runs/{seg}/code/index.html",
                        f"--outdir={outdir}", "--times=" + ",".join(f"{t:.2f}" for t in times)],
                       cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if "scan ok" not in (r.stdout or ""):
        print(f"{seg}: SCAN-FAIL {(r.stdout or '')[-200:]} {(r.stderr or '')[-300:]}")
        continue
    empt, bot = [], []
    for i, t in enumerate(times):
        p = outdir / f"s{i + 1:02d}.jpg"
        if not p.exists():
            continue
        im = Image.open(p).convert("RGB")
        b = im.crop((0, 120, 1920, 840)).resize((480, 180))
        px = list(b.getdata())
        bg = Counter(px).most_common(1)[0][0]
        bi = sum(1 for r_, g, bl in px if abs(r_ - bg[0]) + abs(g - bg[1]) + abs(bl - bg[2]) > 40) / len(px) * 100
        d = im.crop((0, 930, 1920, 1080)).resize((480, 38))
        px2 = list(d.getdata())
        bg2 = Counter(px2).most_common(1)[0][0]
        di = sum(1 for r_, g, bl in px2 if abs(r_ - bg2[0]) + abs(g - bg2[1]) + abs(bl - bg2[2]) > 45) / len(px2) * 100
        if bi < 1.2:
            empt.append((i + 1, t, round(bi, 2)))
        if di > 0.8:
            bot.append((i + 1, t, round(di, 2)))
    flag = "OK" if not empt and not bot else "BAD"
    print(f"{seg}: {flag} n={len(times)} empty={empt} bottom={bot}", flush=True)
