# -*- coding: utf-8 -*-
"""dhzb-c2-05 音频轨 + 成片合成。"""
import subprocess, sys, os
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent.parent
AUDIO = ROOT / "audio.py"
PY = sys.executable


def sh(*args):
    print("$", " ".join(map(str, args)), flush=True)
    r = subprocess.run([PY, "-X", "utf8", str(AUDIO), *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**os.environ, "PYTHONUTF8": "1"})
    print((r.stdout or "").strip()[-600:], flush=True)
    if r.returncode != 0:
        print("STDERR:", (r.stderr or "")[-400:], flush=True)
    return r


tm = ROOT / "audio" / "timing_dhzb-c2-05.json"
nar = ROOT / "audio" / "narration_dhzb-c2-05.wav"

r = sh("narration", tm)
if r.returncode != 0:
    sys.exit(1)
r = sh("audit", nar, tm)
if "AUDIT PASS" not in (r.stdout or ""):
    print("AUDIT FAIL —— 禁止 mux"); sys.exit(1)
final = BASE / "out" / "final_dhzb-c2-05.mp4"
r = sh("mux", BASE / "out" / "video.mp4", tm, final)
if r.returncode != 0:
    sys.exit(1)
print("DONE:", final, final.stat().st_size, "bytes")
