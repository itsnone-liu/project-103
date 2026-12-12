# -*- coding: utf-8 -*-
"""_verify_batch_remote.py — 远端逐件字节核对：python _verify_batch_remote.py <manifest.json> <remote_dir>"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
BD = r"D:\baidu-sync\bdpan.py"

man = ROOT / "runs" / sys.argv[1]
remote_dir = sys.argv[2]
d = json.loads(man.read_text(encoding="utf-8-sig"))
out = subprocess.run(["python", "-X", "utf8", BD, "ls", remote_dir],
                     capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
remote = {}
for ln in out.splitlines():
    p = ln.split()
    if len(p) >= 4 and p[0] == "FILE":
        remote[p[-1]] = int(p[1])

bad, miss = [], []
for f in d["files"]:
    hit = [k for k in remote if f["seg"] in k]
    if not hit:
        miss.append(f["seg"])
        continue
    if remote[hit[0]] != f["bytes"]:
        bad.append((f["seg"], f["bytes"], remote[hit[0]]))
print(f"{d['batch']}: 段 {d['count']} / 合计 {sum(x['bytes'] for x in d['files']):,}B / 远端 {len(remote)} 件")
print("缺件:", miss or "无")
print("字节不一致:", bad or "无")
