# -*- coding: utf-8 -*-
"""_audit_suitang.py — 盘点：各课程是否有随堂题文件 / 视频是否全量（读台账）"""
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
print("== 目录扫描：*随堂* 文件 ==")
for d in sorted(p for p in ROOT.iterdir() if p.is_dir()):
    if d.name.startswith(("_", "runs", "audio", "pipeline", "profiles", "docs", "output", ".")):
        continue
    hits = [p for p in d.rglob("*随堂*") if p.is_file()]
    print(f"{d.name:24s} {'、'.join(h.name for h in hits[:3]) if hits else '—'}")
