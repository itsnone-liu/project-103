# -*- coding: utf-8 -*-
"""_mz_archive.py — 模型制作线上实践 归档网盘（照 XGT 先例；断点续传版）。
上传：
  /apps/ss2archive/103/模型制作/线上实践/labs/MZ-Lxx/{page}.html|设计任务书.md|qa_result.json|labgen_result.json|qa_initial.png
  /apps/ss2archive/103/模型制作/线上实践/{实验方案_v0.1.md, mz_labs_index.html, mz_3test_result.json, manifest.json}
已存在且字节一致的文件跳过；父目录每个目录只 ensure 一次；完成后远端逐件字节核对。
"""
from __future__ import annotations
import hashlib, json, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, r"D:\baidu-sync")
import bdpan

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
QUEUE = json.loads((ROOT / "_labs" / "queue.json").read_text(encoding="utf-8-sig"))
SPECS = [s for s in QUEUE if s.get("course") == "模型制作"]
OUT_LOCAL = ROOT / "模型制作" / "线上实践"
REMOTE = "/apps/ss2archive/103/模型制作/线上实践"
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


jobs = []  # (local, remote)
for s in SPECS:
    d = ROOT / s["dir"]
    for name in (s["page"], "设计任务书.md", "qa_result.json", "labgen_result.json", "qa_initial.png"):
        p = d / name
        if p.exists():
            jobs.append((p, f"{REMOTE}/labs/{s['id']}/{name}"))
for name in ("实验方案_v0.1.md", "实验方案_v0.2.md", "线上实践_token台账.md"):
    p = OUT_LOCAL / name
    if p.exists():
        jobs.append((p, f"{REMOTE}/{name}"))
for name in ("mz_labs_index.html", "mz_3test_result.json"):
    p = ROOT / "_labs" / name
    if p.exists():
        jobs.append((p, f"{REMOTE}/{name}"))

print("jobs:", len(jobs), flush=True)

# 1) 先看远端现状（断点续传）
remote_now = {}
dirs = sorted({r.rsplit("/", 1)[0] for _, r in jobs})
for d in dirs:
    try:
        remote_now[d] = ls_dir(d)
    except Exception as e:  # noqa
        remote_now[d] = {}
        print("ls fail", d, e, flush=True)

files = []
ensured = set()
n_new = n_skip = n_fail = 0
for local, remote in jobs:
    size = local.stat().st_size
    rdir, name = remote.rsplit("/", 1)
    done = remote_now.get(rdir, {}).get(name) == str(size)
    if done:
        n_skip += 1
    else:
        if rdir not in ensured:
            bdpan.ensure_parents(rdir)  # 每个目录只 ensure 一次
            ensured.add(rdir)
        ok = bdpan.upload_file(str(local), remote, ensure=False)
        if ok:
            n_new += 1
        else:
            n_fail += 1
            print("FAIL", remote, flush=True)
    files.append({"name": remote.replace(REMOTE + "/", ""), "bytes": size, "sha256": sha(local)})

print(f"done: new={n_new} skip={n_skip} fail={n_fail}", flush=True)

manifest = {"batch": f"模型制作线上实践 v1（L01—L{len(SPECS):02d}，labgen 产线＋三场景实测）",
            "uploaded_at": time.strftime("%Y-%m-%d"),
            "course": "模型制作", "cards": len(SPECS),
            "files": files}
mf = ROOT / "_labs" / "_mz_manifest.json"
mf.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
bdpan.upload_file(str(mf), f"{REMOTE}/manifest.json", ensure=False)
print(f"manifest {len(files)} 件 → {REMOTE}/manifest.json", flush=True)

# 2) 远端逐件核对（按 ls 精确文件名＋字节数）
bad = []
for local, remote in jobs:
    rdir, name = remote.rsplit("/", 1)
    if rdir not in remote_now or name not in remote_now.get(rdir, {}):
        remote_now[rdir] = ls_dir(rdir)
    if remote_now.get(rdir, {}).get(name) != str(local.stat().st_size):
        bad.append(remote)
mrows = ls_dir(REMOTE)
if mrows.get("manifest.json") != str(mf.stat().st_size):
    bad.append(f"{REMOTE}/manifest.json")
print("REMOTE_CHECK", "PASS" if not bad else "FAIL", len(jobs) + 1, "files",
      "" if not bad else bad[:8], flush=True)
