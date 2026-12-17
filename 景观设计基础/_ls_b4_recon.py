# -*- coding: utf-8 -*-
"""_ls_b4_recon.py — B4 侦察：ch07—09 标题行号＋图清单内容。"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CH = ROOT / "景观设计基础" / "_chapters"
for name in ("ch07_水体：理水与亲水.md", "ch08_道路：园路与游线.md", "ch09_环境设施：坐憩与小品.md"):
    lines = (CH / name).read_text(encoding="utf-8").splitlines()
    print("====", name, len(lines), "lines")
    for i, l in enumerate(lines, 1):
        if re.match(r"^#{1,3}\s", l):
            print(f"  L{i}: {l[:90]}")

m = json.loads((ROOT / "景观设计基础" / "_figures" / "_manifest_figs_v1.0.json").read_text(encoding="utf-8"))
print("==== figures")
for it in m["files"]:
    if it["fig"][4:6] in ("07", "08", "09"):
        print(f"  {it['fig']} [{it['cls']}] {it['content']}")
