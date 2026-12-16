# -*- coding: utf-8 -*-
"""_ine_upload_serial.py — 顺序续传剩余 B1 mp4（单并发，避开 504），逐段重试并核验远端。"""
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


def has_mp4(sid):
    out = bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file",
                    params={"method": "list", "access_token": bdpan.get_token(),
                            "dir": f"{REMOTE}/{sid}", "web": 1})
    for it in out.get("list", []):
        if not it.get("isdir") and it["server_filename"] == f"final_{sid}.mp4":
            return it.get("size") == (STAGE / sid / f"final_{sid}.mp4").stat().st_size
    return False


for sid in SIDS:
    if has_mp4(sid):
        print(f"== {sid} already present", flush=True)
        continue
    local = STAGE / sid / f"final_{sid}.mp4"
    remote = f"{REMOTE}/{sid}/final_{sid}.mp4"
    for attempt in range(1, 5):
        print(f"== {sid} attempt {attempt}", flush=True)
        ok = bdpan.upload_file(str(local), remote, ensure=False)
        if ok and has_mp4(sid):
            print(f"== {sid} OK", flush=True)
            break
        print(f"== {sid} retry after fail", flush=True)
        time.sleep(8)
    else:
        print(f"== {sid} FAILED", flush=True)
print("DONE", flush=True)
