# -*- coding: utf-8 -*-
"""_ine_audit.py — 批量跑底部字幕带与正文墨量审计，输出汇总。"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable
SIDS = sys.argv[1:] or ["ine-00"] + [f"ine-{c}-{i:02d}" for c, n in [(1, 5), (2, 5), (3, 5)] for i in range(1, n + 1)]

for sid in SIDS:
    out = []
    for script in ("_ine_bottom_ink.py", "_ine_body_ink.py"):
        r = subprocess.run([PY, "-X", "utf8", str(ROOT / script), sid], capture_output=True, text=True)
        out.append((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "NO OUTPUT")
    print(sid, "|", " | ".join(out))
