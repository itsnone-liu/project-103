# -*- coding: utf-8 -*-
import json, re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SPEC = json.loads((ROOT / "景观设计基础" / "_ls_b1_spec.json").read_text(encoding="utf-8"))
for s in SPEC["segments"]:
    sid = s["seg"]
    txt = (ROOT / "runs" / sid / f"topic-{sid}.md").read_text(encoding="utf-8-sig")
    m = re.search(r"段号：([^｜]+)｜所属：(.+)", txt)
    t = re.search(r"^#\s*topic-\S+\s+(.+)$", txt, re.M)
    print(sid, "title", bool(t), "where", bool(m))
    if not m:
        for ln in txt.splitlines():
            if "段号" in ln:
                print("   LINE:", repr(ln[:120]))
