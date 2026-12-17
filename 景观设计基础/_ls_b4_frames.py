# -*- coding: utf-8 -*-
"""_ls_b4_frames.py — 按句中点采 16 帧并拼 2 张 2×4 联系表（供 VLM 复核）。

用法: python 景观设计基础/_ls_b4_frames.py [seg …]
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
sys.path.insert(0, str(ROOT))
from pipeline.qa import FFMPEG  # noqa: E402
from PIL import Image  # noqa: E402

SPEC = json.loads((ROOT / "景观设计基础" / "_ls_b4_spec.json").read_text(encoding="utf-8"))
SIDS = sys.argv[1:] or [s["seg"] for s in SPEC["segments"]]
PICK = [1, 4, 7, 11, 15, 19, 23, 27, 31, 35, 39, 43, 46, 49, 51, 54]

for sid in SIDS:
    wd = ROOT / "runs" / sid
    video = wd / "out" / f"final_{sid}.mp4"
    if not video.exists():
        print(sid, "MISSING", flush=True)
        continue
    timing = json.loads((ROOT / "audio" / f"timing_{sid}.json").read_text(encoding="utf-8"))
    s, e = timing["starts"], timing["ends"]
    out = wd / "out" / "review"
    out.mkdir(exist_ok=True)
    tiles = []
    for n in PICK:
        t = (s[n - 1] + e[n - 1]) / 2
        png = out / f"f{n:02d}.jpg"
        subprocess.run([str(FFMPEG), "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(video),
                        "-frames:v", "1", "-q:v", "2", str(png)], capture_output=True)
        if png.exists():
            tiles.append((n, t, png))
    for k in range(0, len(tiles), 8):
        chunk = tiles[k:k + 8]
        sheet = Image.new("RGB", (2 * 800, 4 * 450), "white")
        for i, (n, t, png) in enumerate(chunk):
            im = Image.open(png).resize((800, 450))
            sheet.paste(im, ((i % 2) * 800, (i // 2) * 450))
        p = out / f"sheet_{k // 8 + 1}.jpg"
        sheet.save(p, quality=88)
    print(sid, "sheets ok", len(tiles), flush=True)
