# -*- coding: utf-8 -*-
"""_ls_b4_postfinal.py — B4 十六段成片后置体检链：文字探针复扫 → 逐句墨迹扫描 → 正文/底部墨迹缓存。

用法: python -u 景观设计基础/_ls_b4_postfinal.py
产物: _lsb4_textprobe_final.txt / _lsb4_scan_final.txt / _lsb4_body_ink.txt / _lsb4_bottom_ink.txt
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
LS = ROOT / "景观设计基础"
PY = r"D:\ComfyUI_windows_portable\python_embeded\python.exe"
SPEC = json.loads((LS / "_ls_b4_spec.json").read_text(encoding="utf-8"))
SIDS = [s["seg"] for s in SPEC["segments"]]


def run(cmd, out_name, label):
    print(f"== {label}", flush=True)
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    txt = r.stdout or ""
    if r.returncode != 0:
        print(f"   rc={r.returncode} err={(r.stderr or '')[-300:]}", flush=True)
    lines = [ln for ln in txt.splitlines() if ln.strip()]
    (ROOT / out_name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    for ln in lines:
        print("   " + ln[:220], flush=True)
    return lines


# 1. 文字探针（全时长，step 1.5）
run([PY, "-X", "utf8", "-u", str(LS / "_ls_b4_textprobe_all.py")] + SIDS,
    "_lsb4_textprobe_final.txt", "textprobe_all")

# 2. 逐句墨迹扫描（54 句中点）
run([PY, "-X", "utf8", "-u", str(LS / "_ls_b4_scan.py")] + SIDS,
    "_lsb4_scan_final.txt", "scan 54x16")

# 3. 正文/底部墨迹缓存
run([PY, "-X", "utf8", "-u", str(LS / "_ls_body_ink.py")] + SIDS,
    "_lsb4_body_ink.txt", "body_ink")
run([PY, "-X", "utf8", "-u", str(LS / "_ls_bottom_ink.py")] + SIDS,
    "_lsb4_bottom_ink.txt", "bottom_ink")
print("POSTFINAL DONE", flush=True)
