# -*- coding: utf-8 -*-
"""_ls_b3_inkrefresh.py — 重跑指定段的 body/bottom 墨迹并就地更新 _lsb3_*_ink.txt 缓存行。"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
PY = r"D:\ComfyUI_windows_portable\python_embeded\python.exe"
LS = ROOT / "景观设计基础"
segs = sys.argv[1:]

for script, cache in (("_ls_body_ink.py", "_lsb3_body_ink.txt"), ("_ls_bottom_ink.py", "_lsb3_bottom_ink.txt")):
    r = subprocess.run([PY, "-u", "-X", "utf8", str(LS / script)] + segs,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT))
    print(f"--- {script}")
    print(r.stdout.strip())
    new = {}
    for ln in (r.stdout or "").splitlines():
        if ":" in ln:
            new[ln.split(":", 1)[0].strip()] = ln.rstrip()
    p = ROOT / cache
    lines = p.read_text(encoding="utf-8").splitlines() if p.exists() else []
    out, seen = [], set()
    for ln in lines:
        k = ln.split(":", 1)[0].strip()
        if k in new:
            out.append(new[k])
            seen.add(k)
        else:
            out.append(ln)
    for k, v in new.items():
        if k not in seen:
            out.append(v)
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"updated {len(new)} lines in {cache}")
