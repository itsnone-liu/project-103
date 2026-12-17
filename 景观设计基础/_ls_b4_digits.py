# -*- coding: utf-8 -*-
"""_ls_b4_digits.py — 按段打印 ch07—09 相关行里的关键数字句，供定 anchors。"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CH = ROOT / "景观设计基础" / "_chapters"

RANGES = {
    "ls-7-01": ("ch07_水体：理水与亲水.md", [(5, 20), (32, 55)]),
    "ls-7-02": ("ch07_水体：理水与亲水.md", [(56, 77)]),
    "ls-7-04": ("ch07_水体：理水与亲水.md", [(100, 117), (171, 199)]),
    "ls-7-05": ("ch07_水体：理水与亲水.md", [(118, 151)]),
    "ls-8-01": ("ch08_道路：园路与游线.md", [(5, 20), (32, 52), (152, 173)]),
    "ls-8-02": ("ch08_道路：园路与游线.md", [(53, 68)]),
    "ls-8-03": ("ch08_道路：园路与游线.md", [(69, 84)]),
    "ls-8-04": ("ch08_道路：园路与游线.md", [(85, 100)]),
    "ls-8-05": ("ch08_道路：园路与游线.md", [(101, 130)]),
    "ls-9-01": ("ch09_环境设施：坐憩与小品.md", [(5, 22), (34, 57)]),
    "ls-9-02": ("ch09_环境设施：坐憩与小品.md", [(58, 75), (160, 181)]),
    "ls-9-03": ("ch09_环境设施：坐憩与小品.md", [(76, 91)]),
    "ls-9-04": ("ch09_环境设施：坐憩与小品.md", [(92, 107)]),
    "ls-9-05": ("ch09_环境设施：坐憩与小品.md", [(108, 139)]),
}

for seg, (fn, rngs) in RANGES.items():
    lines = (CH / fn).read_text(encoding="utf-8").splitlines()
    print(f"======== {seg}  ({fn})")
    for a, b in rngs:
        for i in range(a, min(b, len(lines)) + 1):
            l = lines[i - 1].strip()
            if not l or l.startswith("#"):
                continue
            if re.search(r"\d", l):
                print(f"  L{i}: {l[:230]}")
