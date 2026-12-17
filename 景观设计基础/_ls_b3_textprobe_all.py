# -*- coding: utf-8 -*-
"""_ls_b3_textprobe_all.py — 对 15 段成片代码跑全时长运行时文字探针，落盘复核记录。

用法: python -u 景观设计基础/_ls_b3_textprobe_all.py [seg …]
输出: 每段一行 `seg bad=N errs=N frames=N`（→ _lsb3_textprobe_final.txt）
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
LS = ROOT / "景观设计基础"
SPEC = json.loads((LS / "_ls_b3_spec.json").read_text(encoding="utf-8"))
SIDS = sys.argv[1:] or [s["seg"] for s in SPEC["segments"]]
PROBE = LS / "_ls_b1_textprobe.mjs"

for sid in SIDS:
    tj = ROOT / "audio" / f"timing_{sid}.json"
    if not tj.exists():
        print(f"{sid} TIMING-MISSING", flush=True)
        continue
    dur = float(json.loads(tj.read_text(encoding="utf-8"))["total"])
    r = subprocess.run(["node", str(PROBE), f"--html=runs/{sid}/code/index.html",
                        f"--duration={dur:.2f}", "--step=1.5"],
                       cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    j = {}
    for ln in reversed((r.stdout or "").strip().splitlines()):
        try:
            j = json.loads(ln)
            break
        except Exception:
            continue
    print(f"{sid} bad={j.get('bad_count', '?')} errs={len(j.get('errors') or [])} frames={j.get('frames', '?')}",
          flush=True)
