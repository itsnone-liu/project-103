# -*- coding: utf-8 -*-
"""_quiz_inventory.py — 三门课随堂出题的源数据盘点"""
import json
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")


def segs(prefix):
    out = []
    for d in sorted((ROOT / "runs").glob(f"{prefix}-*")):
        seg = d.name
        sb = d / "storyboard.md"
        tj = ROOT / "audio" / f"timing_{seg}.json"
        fin = d / "out" / f"final_{seg}.mp4"
        if sb.exists() and tj.exists():
            out.append((seg, sb.exists(), tj.exists(), fin.exists(),
                        fin.stat().st_size if fin.exists() else 0))
    return out


for p in ("cad", "gc", "dex"):
    rows = segs(p)
    print(f"== {p}: {len(rows)} 段有 storyboard+timing；有 final {sum(1 for r in rows if r[3])}")
    print("   ", ", ".join(r[0] for r in rows))

# timing 结构
tj = json.loads((ROOT / "audio" / "timing_cad-1-01.json").read_text(encoding="utf-8-sig"))
print("timing keys:", list(tj)[:8], "| 句数", len(tj.get("texts", [])), "| total", round(tj.get("total", 0), 2))
print("例：", tj["texts"][0][:40], round(tj["starts"][0], 2), round(tj["ends"][0], 2))
