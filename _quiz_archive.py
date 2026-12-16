# -*- coding: utf-8 -*-
"""_quiz_archive.py — 三门课随堂题归档：上传 随堂/ 目录＋manifest（SHA256），远端字节复核

用法: python -X utf8 _quiz_archive.py [cad|gc|dex]
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

BD = r"D:\baidu-sync\bdpan.py"
ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
COURSE = {"cad": "计算机辅助设计", "gc": "构成", "dex": "设计表达", "gl": "设计概论", "ine": "室内环境设计初步"}
REMOTE = "/apps/ss2archive/103/"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(*args):
    r = subprocess.run(["python", "-X", "utf8", BD, *args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise SystemExit(f"bdpan {args[0]} 失败: {r.stdout[-400:]} {r.stderr[-400:]}")
    return r.stdout


for code in (sys.argv[1:] or list(COURSE)):
    name = COURSE[code]
    src = ROOT / name / "随堂测验题_v1.md"
    rdir = f"{REMOTE}{name}/随堂"
    man = {"course": name, "files": [{"name": src.name, "bytes": src.stat().st_size, "sha256": sha256(src)}]}
    mf = ROOT / name / "manifest_suitang.json"
    mf.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    run("mkdir", rdir)
    print(run("upload", str(src), rdir + "/" + src.name).strip()[-120:])
    print(run("upload", str(mf), rdir + "/" + mf.name).strip()[-120:])
    print(f"== {name} 上传完成：{src.stat().st_size} B → {rdir}/")
