# -*- coding: utf-8 -*-
"""一次性修码 2：ls-4-05 structure 快淡入、ls-5-01 sceneFour/sceneFive 提前显露、ls-6-01 sceneSix 提前显露。"""
from pathlib import Path

R = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs")


def patch(seg, pairs):
    p = R / seg / "code" / "index.html"
    s = p.read_text(encoding="utf-8")
    for a, b in pairs:
        n = s.count(a)
        print(f"  {seg}: {a[:60]!r} ×{n}")
        assert n == 1, (seg, a, n)
        s = s.replace(a, b)
    p.write_text(s, encoding="utf-8")


# ls-4-05：structure 原用 between(=smoothstep 跨整块 16 s) → 句 20 时 alpha 只有 0.05（画面几乎空白）
patch("ls-4-05", [
    ("const structure = between(t, narr_starts[19], narr_starts[24]);",
     "const structure = smoothstep(narr_starts[19], narr_starts[19] + 0.9, t);"),
])

# ls-5-01：sceneFour 显现在 180.0（场景 170.76 开始 → 句 32 空白）；sceneFive 显现在 236.8（场景 227.87 开始 → 句 43 空白）
patch("ls-5-01", [
    ("const reveal = smooth(180.0, 182.0, t);",
     "const reveal = smooth(170.9, 172.3, t);"),
    ("const wrongA = smooth(236.821, 238.0, t) * (1 - smooth(252.5, 254.0, t));",
     "const wrongA = smooth(228.0, 229.4, t) * (1 - smooth(252.5, 254.0, t));"),
])

# ls-6-01：sceneSix 卡片显现在 283.384，但场景 269.21 就开始 → 句 51（279.75）整屏空白
patch("ls-6-01", [
    ("      const a = smooth(283.384, 285, t);",
     "      const a = smooth(269.4, 271.4, t);"),
])
print("done")
