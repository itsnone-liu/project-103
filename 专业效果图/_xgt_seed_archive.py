# -*- coding: utf-8 -*-
"""_xgt_seed_archive.py — 种子 xgt-3-03 交付：单文件直传网盘（沿用 14733 口径：不打包 tar.gz）。

直传 5 件：
  final_xgt-3-03.mp4 / final_xgt-3-03.ass / seed_qa.json / qa_sheet.jpg / 视频课件_种子v1记录-xgt-3-03.md
远端：/apps/ss2archive/103/专业效果图/视频/
用法：python -X utf8 专业效果图/_xgt_seed_archive.py [--upload]
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
BASE = ROOT / "专业效果图"
OUT = ROOT / "runs" / "xgt-3-03" / "out"
BDPAN = r"D:\baidu-sync\bdpan.py"
REMOTE = "/apps/ss2archive/103/专业效果图/视频"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def main() -> int:
    items = [
        OUT / "final_xgt-3-03.mp4",
        OUT / "final_xgt-3-03.ass",
        OUT / "seed_qa.json",
        OUT / "qa_sheet.jpg",
        BASE / "视频课件_种子v1记录-xgt-3-03.md",
    ]
    miss = [str(p) for p in items if not p.exists()]
    if miss:
        print("缺件:", miss)
        return 1
    meta = [{"name": p.name, "bytes": p.stat().st_size, "sha256": sha256(p)} for p in items]
    print("单文件直传清单（无压缩包）:")
    for m in meta:
        print(f"  {m['name']}  {m['bytes']:,} B  {m['sha256'][:16]}…")
    if "--upload" not in sys.argv:
        return 0

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    subprocess.run([sys.executable, "-X", "utf8", BDPAN, "mkdir", REMOTE],
                   capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    for p in items:
        r = subprocess.run([sys.executable, "-X", "utf8", BDPAN, "upload", str(p), f"{REMOTE}/{p.name}"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        out = (r.stdout or "") + (r.stderr or "")
        ok = r.returncode == 0 and '"errno"' not in out and "Traceback" not in out
        print(f"{'OK ' if ok else 'FAIL'} {p.name} {p.stat().st_size:,} B")
        if not ok:
            print(out[-400:])
            return 1
    r = subprocess.run([sys.executable, "-X", "utf8", BDPAN, "ls", REMOTE],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    print("远端清单:\n" + (r.stdout or r.stderr or "").strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
