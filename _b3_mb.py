# -*- coding: utf-8 -*-
"""画廊：按实际 mp4 体积刷新 B3 十五段的 MB 标注。"""
import io
import os
import re

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
P = os.path.join(BASE, "构成", "_gallery_gc.html")
SEGS = ["gc-6-01", "gc-6-02", "gc-6-03", "gc-6-04", "gc-6-05",
        "gc-7-01", "gc-7-02", "gc-7-03", "gc-7-04", "gc-7-05",
        "gc-8-01", "gc-8-02", "gc-8-03", "gc-8-04", "gc-8-05"]

h = io.open(P, encoding="utf-8").read()
for s in SEGS:
    p = os.path.join(BASE, "runs", s, "out", "final_%s.mp4" % s)
    mb = os.path.getsize(p) / 1024 / 1024
    key = 'src="/gcv/%s.mp4"' % s
    i = h.index(key)
    j = h.index("</div>", i)
    seg = h[i:j]
    new = re.sub(r"1080p24 · [\d.]+ MB", "1080p24 · %.1f MB" % mb, seg)
    h = h[:i] + new + h[j:]
    print(s, "%.1f MB" % mb)
io.open(P, "w", encoding="utf-8").write(h)
print("mb refreshed")