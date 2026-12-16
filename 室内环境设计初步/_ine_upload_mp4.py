# -*- coding: utf-8 -*-
"""_ine_upload_mp4.py — 续传 15 段 B1 mp4（每进程顺序上传，失败重试）。"""
import pathlib
import sys
import time

sys.path.insert(0, r"D:\baidu-sync")
import bdpan  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
STAGE = ROOT / "_archive_ine_b1_20261216"
REMOTE = "/apps/ss2archive/103/室内环境设计初步/视频课件/B1"
SIDS = (["ine-00"] + [f"ine-1-{i:02d}" for i in range(1, 6)]
        + [f"ine-2-{i:02d}" for i in range(1, 6)]
        + [f"ine-3-{i:02d}" for i in range(1, 6)])

group = int(sys.argv[1])
n = int(sys.argv[2])
for sid in SIDS[group::n]:
    if sid in ("ine-00", "ine-3-02"):
        continue
    local = STAGE / sid / f"final_{sid}.mp4"
    remote = f"{REMOTE}/{sid}/final_{sid}.mp4"
    for attempt in range(1, 4):
        print(f"== {sid} attempt {attempt}", flush=True)
        ok = bdpan.upload_file(str(local), remote, ensure=False)
        if ok:
            print(f"== {sid} OK", flush=True)
            break
        time.sleep(5)
    else:
        print(f"== {sid} FAILED", flush=True)
