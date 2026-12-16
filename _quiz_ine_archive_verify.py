# -*- coding: utf-8 -*-
"""下载回比对室内环境设计初步随堂题两件，写 _quiz_ine_archive_verify.json。"""
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
REMOTE = "/apps/ss2archive/103/室内环境设计初步/随堂"
TMP = ROOT / "_labs"
BD = r"D:\baidu-sync\bdpan.py"
FETCH = r"D:\baidu-sync\_fetch_remote_file.py"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


files = []
for name, local in (
    ("随堂测验题_v1.md", ROOT / "室内环境设计初步" / "随堂测验题_v1.md"),
    ("manifest_suitang.json", ROOT / "室内环境设计初步" / "manifest_suitang.json"),
):
    tmp = TMP / f"_vq_ine_{name}"
    r = subprocess.run(["python", "-X", "utf8", FETCH, f"{REMOTE}/{name}", str(tmp)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 or not tmp.exists():
        raise SystemExit(f"fetch failed {name}: {r.stdout[-300:]} {r.stderr[-300:]}")
    ok = sha(tmp) == sha(local) and tmp.stat().st_size == local.stat().st_size
    files.append({"name": name, "bytes": local.stat().st_size,
                  "sha256": sha(local), "verified": ok})
    tmp.unlink(missing_ok=True)

res = {
    "remote": REMOTE,
    "files": [{"name": x["name"], "bytes": x["bytes"], "sha256": x["sha256"]} for x in files],
    "verified_files": sum(1 for x in files if x["verified"]),
    "expected_files": len(files),
    "verified_bytes": sum(x["bytes"] for x in files if x["verified"]),
    "expected_bytes": sum(x["bytes"] for x in files),
    "sha_match": all(x["verified"] for x in files),
    "pass": all(x["verified"] for x in files),
}
(ROOT / "_quiz_ine_archive_verify.json").write_text(
    json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
