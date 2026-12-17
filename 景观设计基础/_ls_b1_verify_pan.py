# -*- coding: utf-8 -*-
"""_ls_b1_verify_pan.py — 逐件核对网盘 B1 目录与本地区归档暂存的字节数，并写 _lsb1_upload_stats.json。"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"D:\baidu-sync")
import bdpan  # noqa: E402

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
STAGE = ROOT / "_archive_ls_b1_20261218"
REMOTE = "/apps/ss2archive/103/景观设计基础/视频课件/B1"
SPEC = json.loads((ROOT / "景观设计基础" / "_ls_b1_spec.json").read_text(encoding="utf-8"))
SIDS = [s["seg"] for s in SPEC["segments"]]


def listing(d):
    out = bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file",
                    params={"method": "list", "access_token": bdpan.get_token(), "dir": d, "web": 1})
    return {it["server_filename"]: it for it in out.get("list", [])}


local = {}
for p in sorted(STAGE.rglob("*")):
    if p.is_file():
        rel = p.relative_to(STAGE).as_posix()
        local[rel] = p.stat().st_size

remote = {}
for nm, it in listing(REMOTE).items():
    if not it.get("isdir"):
        remote[nm] = it.get("size")
for sid in SIDS:
    for nm, it in listing(f"{REMOTE}/{sid}").items():
        if not it.get("isdir"):
            remote[f"{sid}/{nm}"] = it.get("size")

missing = [k for k in local if k not in remote]
extra = [k for k in remote if k not in local]
diff = [(k, local[k], remote[k]) for k in local if k in remote and int(remote[k]) != local[k]]
tot = sum(local.values())
print(f"local={len(local)} remote={len(remote)} missing={len(missing)} extra={len(extra)} size_diff={len(diff)} bytes={tot}")
for k in missing[:10]:
    print("  MISSING", k)
for k in diff[:10]:
    print("  DIFF", k, diff)
ok = not missing and not extra and not diff
stats = {"files": len(local), "bytes": tot, "verified": bool(ok),
         "missing": len(missing), "extra": len(extra), "size_diff": len(diff)}
(ROOT / "景观设计基础" / "_lsb1_upload_stats.json").write_text(json.dumps(stats, ensure_ascii=False), encoding="utf-8")
print("verified" if ok else "NOT VERIFIED", stats)
sys.exit(0 if ok else 1)
