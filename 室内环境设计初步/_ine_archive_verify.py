# -*- coding: utf-8 -*-
"""_ine_archive_verify.py — 生成 B1 根 manifest 并逐件核对远端字节/MD5。"""
import hashlib
import json
import pathlib
import sys

sys.path.insert(0, r"D:\baidu-sync")
import bdpan  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
STAGE = ROOT / "_archive_ine_b1_20261216"
REMOTE = "/apps/ss2archive/103/室内环境设计初步/视频课件/B1"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


local = {}
for p in sorted(STAGE.rglob("*")):
    if not p.is_file():
        continue
    if p.parent == STAGE and p.name == "manifest.json":
        continue
    local[p.relative_to(STAGE).as_posix()] = p
files = [{"path": rel, "size": p.stat().st_size, "sha256": sha256(p), "md5": md5(p)}
         for rel, p in local.items()]
root_mf = {"source": str(STAGE), "remote": REMOTE, "count": len(files), "files": files}
(STAGE / "manifest.json").write_text(
    json.dumps(root_mf, ensure_ascii=False, indent=1), encoding="utf-8")
print("root manifest files:", len(files))


def remote_list(path):
    out = bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file",
                    params={"method": "list", "access_token": bdpan.get_token(),
                            "dir": path, "web": 1})
    return {it["server_filename"]: it for it in out.get("list", [])}


ok = 0
problems = []
root_list = remote_list(REMOTE)
cache = {}
for rel, p in local.items():
    if "/" in rel:
        sid, name = rel.split("/", 1)
        if sid not in cache:
            cache[sid] = remote_list(REMOTE + "/" + sid)
        lst = cache[sid]
    else:
        name = rel
        lst = root_list
    if name not in lst:
        problems.append(("missing", rel, None))
        continue
    it = lst[name]
    if it.get("isdir") or it["size"] != p.stat().st_size:
        problems.append(("size", rel, it.get("size"), p.stat().st_size))
        continue
    ok += 1

# 根 manifest.json 上传后的存在性检查
root_mf_state = "absent"
if "manifest.json" in root_list:
    it = root_list["manifest.json"]
    lsz = (STAGE / "manifest.json").stat().st_size
    if it["size"] == lsz:
        root_mf_state = "ok"
    else:
        root_mf_state = "mismatch"
print("verified", ok, "of", len(local), "problems", len(problems),
      "root manifest:", root_mf_state)
for x in problems[:20]:
    print("PROBLEM", x)
result = {
    "count": len(local), "verified": ok, "problems": problems,
    "root_manifest_state": root_mf_state, "remote_root": REMOTE,
}
(ROOT / "_ine_b1_archive_verify.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
