# -*- coding: utf-8 -*-
"""_xgt_visual_audit.py — 专业效果图线上实践：12 卡 qa_initial.png 亮度与禁用色审计。
用法：python -X utf8 _labs/_xgt_visual_audit.py
"""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
QUEUE = json.loads((ROOT / "_labs" / "queue.json").read_text(encoding="utf-8-sig"))
SPECS = [s for s in QUEUE if s.get("course") == "专业效果图"]
FORBIDDEN = (0x10, 0x15, 0x1c)

rows = []
for s in SPECS:
    p = ROOT / s["dir"] / "qa_initial.png"
    if not p.exists():
        print(f"{s['id']} MISSING")
        continue
    im = Image.open(p).convert("RGB")
    px = list(im.getdata())
    n = len(px)
    lum = sum(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in px) / n
    exact = sum(1 for r, g, b in px if abs(r - FORBIDDEN[0]) <= 4 and abs(g - FORBIDDEN[1]) <= 4 and abs(b - FORBIDDEN[2]) <= 4)
    rows.append((s["id"], im.size, round(lum, 1), round(exact / n * 100, 2)))
    print(f"{s['id']:8s} {im.size[0]}x{im.size[1]} lum={lum:.1f} forbidden={exact/n*100:.2f}%", flush=True)

print("---- summary ----")
if rows:
    ok = all(r[2] >= 196 and r[3] < 0.5 for r in rows)
    print(f"{len(rows)} 卡；lum 范围 {min(r[2] for r in rows)}—{max(r[2] for r in rows)}；"
          f"禁用底色 #10151c 最大占比 {max(r[3] for r in rows)}% → {'PASS' if ok else 'CHECK'}")
