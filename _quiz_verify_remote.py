# -*- coding: utf-8 -*-
"""_quiz_verify_remote.py — 三门课随堂题远端复核：字节＋SHA256（下载比对）"""
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
TMP = ROOT / "_labs"
BD = r"D:\baidu-sync\bdpan.py"
COURSE = {"cad": "计算机辅助设计", "gc": "构成", "dex": "设计表达", "gl": "设计概论", "ine": "室内环境设计初步"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


for code, name in COURSE.items():
    rdir = f"/apps/ss2archive/103/{name}/随堂"
    out = subprocess.run(["python", "-X", "utf8", BD, "ls", rdir], capture_output=True,
                         text=True, encoding="utf-8", errors="replace").stdout
    rows = [ln.split() for ln in out.splitlines() if ln.strip() and ln.split()[0] == "FILE"]
    local = ROOT / name / "随堂测验题_v1.md"
    lb = local.stat().st_size
    ok = None
    for r in rows:
        if r[-1] == "随堂测验题_v1.md":
            ok = int(r[1])
    print(f"== {name}: 远端 {len(rows)} 件；md 字节 远端 {ok} / 本地 {lb} → {'一致' if ok == lb else '不一致'}")
    for item in rows:
        tmp = TMP / f"_vq_{code}_{item[-1]}"
        subprocess.run(["python", "-X", "utf8", r"D:\baidu-sync\_fetch_remote_file.py",
                        f"{rdir}/{item[-1]}", str(tmp)], capture_output=True)
        same = sha(tmp) == sha(ROOT / name / (item[-1] if item[-1].startswith("随堂") else "manifest_suitang.json"))
        print(f"   {item[-1]:22s} {int(item[1]):7d} B  SHA256 {'一致' if same else '不一致'}")
        tmp.unlink(missing_ok=True)
