# -*- coding: utf-8 -*-
"""_mz_manual_archive.py — 模型制作教师手册归档网盘（断点续传版）。
上传：/apps/ss2archive/103/模型制作/装配/{模型制作_教师手册_v1.0.docx, 模型制作_教师手册_v1.0.md, manifest_教师手册.json}
完成后远端逐件字节核对（ls 精确文件名＋字节数）。
"""
from __future__ import annotations
import hashlib, json, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, r"D:\baidu-sync")
import bdpan

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
LOCAL = ROOT / "模型制作" / "装配"
REMOTE = "/apps/ss2archive/103/模型制作/装配"
PY = sys.executable


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ls_dir(rdir: str) -> dict:
    out = subprocess.run([PY, "-X", "utf8", r"D:\baidu-sync\bdpan.py", "ls", rdir],
                         capture_output=True, text=True, encoding="utf-8").stdout
    rows = {}
    for ln in out.splitlines():
        t = ln.split()
        if len(t) >= 4 and t[0] in ("FILE", "DIR"):
            rows[t[-1]] = t[1]
    return rows


NAMES = ["模型制作_教师手册_v1.0.docx", "模型制作_教师手册_v1.0.md"]
jobs = [(LOCAL / n, f"{REMOTE}/{n}") for n in NAMES if (LOCAL / n).exists()]
print("jobs:", len(jobs), flush=True)

try:
    remote_now = {REMOTE: ls_dir(REMOTE)}
except Exception as e:  # noqa
    remote_now = {REMOTE: {}}
    print("ls fail", e, flush=True)

files = []
ensured = False
n_new = n_skip = n_fail = 0
for local, remote in jobs:
    size = local.stat().st_size
    name = remote.rsplit("/", 1)[1]
    if remote_now.get(REMOTE, {}).get(name) == str(size):
        n_skip += 1
    else:
        if not ensured:
            bdpan.ensure_parents(REMOTE)
            ensured = True
        ok = bdpan.upload_file(str(local), remote, ensure=False)
        if ok:
            n_new += 1
        else:
            n_fail += 1
            print("FAIL", remote, flush=True)
    files.append({"name": name, "bytes": size, "sha256": sha(local)})

print(f"done: new={n_new} skip={n_skip} fail={n_fail}", flush=True)

manifest = {"batch": "模型制作教师手册 v1.0（总纲 12 节＋12 章六栏条目）",
            "uploaded_at": time.strftime("%Y-%m-%d"),
            "course": "模型制作", "files": files}
mf = LOCAL / "manifest_教师手册.json"
mf.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
if remote_now.get(REMOTE, {}).get("manifest_教师手册.json") != str(mf.stat().st_size):
    bdpan.upload_file(str(mf), f"{REMOTE}/manifest_教师手册.json", ensure=False)
print(f"manifest {len(files)} 件 → {REMOTE}/manifest_教师手册.json", flush=True)

rows = ls_dir(REMOTE)
bad = [n for n, _ in [(f["name"], 0) for f in files] if rows.get(n) != str((LOCAL / n).stat().st_size)]
if rows.get("manifest_教师手册.json") != str(mf.stat().st_size):
    bad.append("manifest_教师手册.json")
print("REMOTE_CHECK", "PASS" if not bad else "FAIL", len(files) + 1, "files",
      "" if not bad else bad[:8], flush=True)
