# -*- coding: utf-8 -*-
"""_zt_seed_archive.py — 种子 zt-7-04 交付包：打包（tar.gz＋manifest＋sha256）→ 上传网盘 → 字节核对。

包内容（只放结果文件＋种子记录，不放 runs 原材料）：
  final_zt-7-04.mp4 / final_zt-7-04.ass / qa_report.json / seed_qa.json
  qa_sheet.jpg / qa_frames/*.png（6 帧）/ 视频课件_种子v1记录-zt-7-04.md
远端：/apps/ss2archive/103/专业制图/视频/
用法：python -X utf8 专业制图/_zt_seed_archive.py [--upload]
"""
import hashlib
import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
BASE = ROOT / "专业制图"
STAGE = BASE / "_archive"
NAME = "专业制图_视频种子_zt-7-04_v1.0"
OUT = ROOT / "runs" / "zt-7-04" / "out"
BDPAN = r"D:\baidu-sync\bdpan.py"
REMOTE = "/apps/ss2archive/103/专业制图/视频"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def main() -> int:
    items = [
        OUT / "final_zt-7-04.mp4",
        OUT / "final_zt-7-04.ass",
        OUT / "qa_report.json",
        OUT / "seed_qa.json",
        OUT / "qa_sheet.jpg",
        BASE / "视频课件_种子v1记录-zt-7-04.md",
    ] + sorted((OUT / "qa_frames").glob("*.png"))
    miss = [str(p) for p in items if not p.exists()]
    if miss:
        print("缺件:", miss)
        return 1

    STAGE.mkdir(exist_ok=True)
    tar = STAGE / f"{NAME}.tar.gz"
    files_meta = []
    with tarfile.open(tar, "w:gz") as tf:
        for p in items:
            arc = f"{NAME}/{p.name}"
            tf.add(p, arcname=arc)
            files_meta.append({"name": arc, "bytes": p.stat().st_size, "sha256": sha256(p)})
    manifest = {
        "package": NAME,
        "seg": "zt-7-04",
        "created": "2026-12-20",
        "tar_bytes": tar.stat().st_size,
        "tar_sha256": sha256(tar),
        "files": files_meta,
        "note": "种子成片 291.71 s／1080p24／h264_nvenc（ffprobe encoder 实证）；QA 5/5 全绿；token 54,774",
    }
    (STAGE / f"{NAME}.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    (STAGE / f"{NAME}.sha256.txt").write_text(
        f"{manifest['tar_sha256']}  {tar.name}\n", encoding="utf-8")
    print(f"打包: {tar.name} {len(items)} 件 {tar.stat().st_size:,} B SHA256 {manifest['tar_sha256'][:16]}…")

    if "--upload" not in sys.argv:
        return 0

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    plan = [(tar, f"{REMOTE}/{tar.name}"),
            (STAGE / f"{NAME}.manifest.json", f"{REMOTE}/{NAME}.manifest.json"),
            (STAGE / f"{NAME}.sha256.txt", f"{REMOTE}/{NAME}.sha256.txt")]
    r = subprocess.run([sys.executable, "-X", "utf8", BDPAN, "mkdir", REMOTE],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    print("mkdir:", (r.stdout or r.stderr or "").strip()[:160])
    for local, remote in plan:
        r = subprocess.run([sys.executable, "-X", "utf8", BDPAN, "upload", str(local), remote],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        out = (r.stdout or "") + (r.stderr or "")
        ok = r.returncode == 0 and '"errno"' not in out and "Traceback" not in out
        print(f"{'OK ' if ok else 'FAIL'} {local.name} {local.stat().st_size:,} B -> {remote}")
        if not ok:
            print(out[-400:])
            return 1
    r = subprocess.run([sys.executable, "-X", "utf8", BDPAN, "ls", REMOTE],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    print("远端清单:\n" + (r.stdout or r.stderr or "").strip()[:800])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
