# -*- coding: utf-8 -*-
"""_ine_upload_seg_manifest.py — 用本地原始 manifest 覆盖远端 16 段 manifest（统一口径）。"""
import pathlib
import sys

sys.path.insert(0, r"D:\baidu-sync")
import bdpan  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
STAGE = ROOT / "_archive_ine_b1_20261216"
REMOTE = "/apps/ss2archive/103/室内环境设计初步/视频课件/B1"
SIDS = (["ine-00"] + [f"ine-1-{i:02d}" for i in range(1, 6)]
        + [f"ine-2-{i:02d}" for i in range(1, 6)]
        + [f"ine-3-{i:02d}" for i in range(1, 6)])
for sid in SIDS:
    ok = bdpan.upload_file(str(STAGE / sid / "manifest.json"),
                           f"{REMOTE}/{sid}/manifest.json", ensure=False)
    print("manifest", sid, ok, flush=True)
