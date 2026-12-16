# -*- coding: utf-8 -*-
"""种子 ls-7-03 归档：写 manifest（SHA256）＋上传 bdpan → /apps/ss2archive/103/景观设计基础/视频课件/种子/
用法: python _archive_seed_ls-7-03.py [--upload]
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
OUT = Path(r"D:\AI-Teaching-Assistant\output\景观设计基础")
ARC = OUT / "_archive"
ARC.mkdir(parents=True, exist_ok=True)
PY = r"D:\ComfyUI_windows_portable\python_embeded\python.exe"
BDPAN = r"D:\baidu-sync\bdpan.py"
REMOTE = "/apps/ss2archive/103/景观设计基础/视频课件/种子"

RUN = ROOT / "runs" / "ls-7-03"
FILES = [
    RUN / "out" / "final_ls-7-03.mp4",
    RUN / "out" / "qa_sheet.jpg",
    RUN / "out" / "final_ls-7-03.ass",
    RUN / "topic-ls-7-03.md",
    ROOT / "景观设计基础" / "视频课件_种子v1记录-ls-7-03.md",
]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


man = {
    "course": "景观设计基础",
    "code": "13898",
    "pack": "视频课件 种子 1 · ls-7-03（80 平方米接 1200 平方米：雨水花园的三笔账）",
    "packed": "2026-12-17",
    "model": "astra 6.3 high",
    "tts": "CosyVoice v2 龙小淳 rate -8%",
    "video_encoder": "h264_nvenc (GPU, GTX 1660 SUPER) — 无回退",
    "duration_s": 290.50,
    "sentences": 54,
    "files": [],
}
for p in FILES:
    assert p.exists(), p
    man["files"].append({"name": p.name, "bytes": p.stat().st_size, "sha256": sha256(p)})

mp = ARC / "manifest_种子_ls-7-03.json"
mp.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
for x in man["files"]:
    print(f"{x['name']:44s} {x['bytes']:>12,d}  {x['sha256'][:16]}")

if "--upload" in sys.argv:
    for p in FILES + [mp]:
        r = subprocess.run([PY, BDPAN, "upload", str(p), f"{REMOTE}/{p.name}"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        out = (r.stdout or "").strip().splitlines()[-1:] or ["(no out)"]
        print("UP", p.name, r.returncode, out[0][:200], flush=True)
