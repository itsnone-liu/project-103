# -*- coding: utf-8 -*-
"""_ls_b3_inkprobe.py — 改码后快速验：对指定段/时刻抓单帧并算正文墨迹(0,120,1920,840)与底部墨迹(0,930,1920,150)。

用法: python 景观设计基础/_ls_b3_inkprobe.py ls-9-02 8.7 19.2 168.9 182.1 222.1
"""
import subprocess
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SHOT = ROOT / "景观设计基础" / "_ls_shot.mjs"
seg = sys.argv[1]
times = [float(x) for x in sys.argv[2:]]
out = ROOT / "runs" / seg / "out" / "review"
out.mkdir(parents=True, exist_ok=True)
for t in times:
    p = out / f"ink_{t:.1f}.jpg"
    r = subprocess.run(["node", str(SHOT), f"--html=runs/{seg}/code/index.html",
                        f"--t={t:.2f}", f"--out={p}"], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not p.exists():
        print(f"{seg} t={t:.1f} SHOT-FAIL {(r.stdout or '')[-120:]} {(r.stderr or '')[-120:]}")
        continue
    im = Image.open(p).convert("RGB")
    # 正文墨迹
    b = im.crop((0, 120, 1920, 840)).resize((480, 180))
    px = list(b.getdata())
    bg = Counter(px).most_common(1)[0][0]
    bi = sum(1 for r, g, bl in px if abs(r - bg[0]) + abs(g - bg[1]) + abs(bl - bg[2]) > 40) / len(px) * 100
    # 底部墨迹
    d = im.crop((0, 930, 1920, 1080)).resize((480, 38))
    px2 = list(d.getdata())
    bg2 = Counter(px2).most_common(1)[0][0]
    di = sum(1 for r, g, bl in px2 if abs(r - bg2[0]) + abs(g - bg2[1]) + abs(bl - bg2[2]) > 45) / len(px2) * 100
    flag = "EMPTY" if bi < 1.2 else ("BOTTOM-BAD" if di > 0.8 else "ok")
    print(f"{seg} t={t:6.1f} body={bi:5.2f}% bottom={di:5.2f}% {flag}")
