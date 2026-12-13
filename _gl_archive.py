# -*- coding: utf-8 -*-
"""_gl_archive.py — 设计概论视频线 v1 归档：建 manifest（SHA256）并逐文件上传网盘"""
import hashlib
import json
import pathlib
import subprocess
import sys

BASE = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
REMOTE = "/apps/ss2archive/103/设计概论/视频课件"
BDPAN = r"D:\baidu-sync\bdpan.py"

files = [
    (BASE / "设计概论/视频课件_分段方案-v1.md", "视频课件_分段方案-v1.md"),
    (BASE / "设计概论/视频课件_参考库-v1.md", "视频课件_参考库-v1.md"),
    (BASE / "设计概论/视频课件_种子v1记录-gl-1-01.md", "视频课件_种子v1记录-gl-1-01.md"),
    (BASE / "runs/gl-1-01/topic-gl-1-01.md", "gl-1-01_topic.md"),
    (BASE / "runs/gl-1-01/storyboard.md", "gl-1-01_storyboard.md"),
    (BASE / "runs/gl-1-01/out/final_gl-1-01.mp4", "final_gl-1-01.mp4"),
]

subprocess.run([sys.executable, BDPAN, "mkdir", REMOTE], check=False)

manifest = {"dir": REMOTE, "built": "2026-12-13", "files": []}
for local, remote_name in files:
    data = local.read_bytes()
    manifest["files"].append({
        "name": remote_name,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest().upper(),
    })

mp = BASE / "设计概论" / "manifest_视频课件_v1.json"
mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(manifest["files"], ensure_ascii=False, indent=1))

for local, remote_name in files + [(mp, "manifest_视频课件_v1.json")]:
    print("upload:", remote_name, flush=True)
    r = subprocess.run([sys.executable, BDPAN, "upload", str(local), REMOTE + "/" + remote_name],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("  rc=", r.returncode, (r.stdout or "").strip()[-200:], (r.stderr or "").strip()[-200:], flush=True)
