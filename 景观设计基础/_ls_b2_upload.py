# -*- coding: utf-8 -*-
"""_ls_b2_upload.py — 上传 B2 归档包到网盘（mp4 串行，小文件 3 线程，逐件重试）。"""
import json
import pathlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, r"D:\baidu-sync")
import bdpan  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
STAGE = ROOT / "_archive_ls_b2_20261218"
REMOTE = "/apps/ss2archive/103/景观设计基础/视频课件/B2"
SPEC = json.loads((ROOT / "景观设计基础" / "_ls_b2_spec.json").read_text(encoding="utf-8"))
SIDS = [s["seg"] for s in SPEC["segments"]]


def up(local, remote, tries=4):
    for attempt in range(1, tries + 1):
        try:
            ok = bdpan.upload_file(str(local), remote, ensure=False)
        except Exception as e:
            print("EXC", remote, type(e).__name__, e, flush=True)
            ok = False
        if ok:
            print("OK", remote, flush=True)
            return True
        print("RETRY", remote, attempt, flush=True)
        time.sleep(5 * attempt)
    print("FAILED", remote, flush=True)
    return False


bdpan.mkdir(REMOTE)
for sid in SIDS:
    bdpan.mkdir(f"{REMOTE}/{sid}")

fail = 0
for sid in SIDS:
    local = STAGE / sid / f"final_{sid}.mp4"
    if not up(local, f"{REMOTE}/{sid}/final_{sid}.mp4"):
        fail += 1

small = []
for sid in SIDS:
    for name in [f"final_{sid}.ass", "poster.jpg", "qa_sheet.jpg",
                 f"{sid}-frame-01.jpg", f"{sid}-frame-02.jpg",
                 f"{sid}-frame-03.jpg", f"{sid}-frame-04.jpg",
                 "meta.json", "manifest.json"]:
        small.append((STAGE / sid / name, f"{REMOTE}/{sid}/{name}"))
for name in ["batch_meta.json", "manifest_B2_十五段.json"]:
    small.append((STAGE / name, f"{REMOTE}/{name}"))


def job(pair):
    return up(pair[0], pair[1])


with ThreadPoolExecutor(max_workers=3) as ex:
    results = list(ex.map(job, small))
fail += sum(1 for r in results if not r)
print("DONE fail", fail, "small", len(small), flush=True)
