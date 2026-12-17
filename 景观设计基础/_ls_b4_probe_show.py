# -*- coding: utf-8 -*-
"""_ls_b4_probe_show.py — 打印指定段探针报错明细。"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
PROBE = ROOT / "景观设计基础" / "_ls_b1_textprobe.mjs"
for sid in sys.argv[1:]:
    dur = float(json.loads((ROOT / "audio" / f"timing_{sid}.json").read_text(encoding="utf-8"))["total"])
    r = subprocess.run(["node", str(PROBE), f"--html=runs/{sid}/code/index.html",
                        f"--duration={dur:.2f}", "--step=1.5"],
                       cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("=== ", sid, "rc=", r.returncode)
    print((r.stdout or "")[-1500:])
    if r.stderr:
        print("STDERR:", r.stderr[-500:])
