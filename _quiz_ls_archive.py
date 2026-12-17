# -*- coding: utf-8 -*-
"""_quiz_ls_archive.py — 景观设计基础随堂题归档＋下载回比对。

1. 写 manifest_suitang.json（md 字节＋SHA256）
2. bdpan mkdir/upload 到 /apps/ss2archive/103/景观设计基础/随堂/
3. 远端 ls 复核 ＋ 下载回比对 SHA256，写 _quiz_ls_archive_verify.json
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
NAME = "景观设计基础"
RDIR = f"/apps/ss2archive/103/{NAME}/随堂"
TMP = ROOT / "_labs"
BD = r"D:\baidu-sync\bdpan.py"
FETCH = r"D:\baidu-sync\_fetch_remote_file.py"
PY = sys.executable


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def run(*args):
    r = subprocess.run([PY, "-X", "utf8", BD, *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise SystemExit(f"bdpan {args[0]} 失败: {r.stdout[-400:]} {r.stderr[-400:]}")
    return r.stdout


md = ROOT / NAME / "随堂测验题_v1.md"
mf = ROOT / NAME / "manifest_suitang.json"
man = {"course": NAME, "files": [{"name": md.name, "bytes": md.stat().st_size, "sha256": sha(md)}]}
mf.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
print("manifest:", mf.stat().st_size, "B")

print(run("mkdir", RDIR).strip()[-120:])
for f in (md, mf):
    print(run("upload", str(f), f"{RDIR}/{f.name}").strip()[-140:])

out = run("ls", RDIR)
rows = [ln.split() for ln in out.splitlines() if ln.strip() and ln.split()[0] == "FILE"]
print("remote files:", [(r[-1], int(r[1])) for r in rows])

files = []
for name, local in ((md.name, md), (mf.name, mf)):
    tmp = TMP / f"_vq_ls_{name}"
    r = subprocess.run([PY, "-X", "utf8", FETCH, f"{RDIR}/{name}", str(tmp)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 or not tmp.exists():
        raise SystemExit(f"fetch failed {name}: {r.stdout[-300:]} {r.stderr[-300:]}")
    ok = sha(tmp) == sha(local) and tmp.stat().st_size == local.stat().st_size
    files.append({"name": name, "bytes": local.stat().st_size, "sha256": sha(local), "verified": ok})
    tmp.unlink(missing_ok=True)

res = {
    "remote": RDIR,
    "remote_files": len(rows),
    "files": [{"name": x["name"], "bytes": x["bytes"], "sha256": x["sha256"]} for x in files],
    "verified_files": sum(1 for x in files if x["verified"]),
    "expected_files": len(files),
    "verified_bytes": sum(x["bytes"] for x in files if x["verified"]),
    "expected_bytes": sum(x["bytes"] for x in files),
    "sha_match": all(x["verified"] for x in files),
    "pass": all(x["verified"] for x in files) and len(rows) == 2,
}
(ROOT / "_quiz_ls_archive_verify.json").write_text(json.dumps(res, ensure_ascii=False, indent=2),
                                                   encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
sys.exit(0 if res["pass"] else 1)
