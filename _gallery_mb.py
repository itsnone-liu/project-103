# -*- coding: utf-8 -*-
"""画廊：按实际 mp4 体积刷新指定段的 MB 标注（默认全部 40 段）。"""
import io
import os
import re
import sys

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
P = os.path.join(BASE, "构成", "_gallery_gc.html")
segs = sys.argv[1:] or [d for d in os.listdir(os.path.join(BASE, "runs")) if d.startswith("gc-")]

h = io.open(P, encoding="utf-8").read()
n = 0
for s in segs:
    p = os.path.join(BASE, "runs", s, "out", "final_%s.mp4" % s)
    if not os.path.exists(p):
        continue
    mb = os.path.getsize(p) / 1024 / 1024
    key = 'src="/gcv/%s.mp4"' % s
    if key not in h:
        print(s, "no player")
        continue
    i = h.index(key)
    j = h.index("</div>", i)
    block = h[i:j]
    new = re.sub(r"1080p24 · [\d.]+ MB", "1080p24 · %.1f MB" % mb, block)
    if new != block:
        n += 1
    h = h[:i] + new + h[j:]
io.open(P, "w", encoding="utf-8").write(h)
print("mb refreshed:", n)