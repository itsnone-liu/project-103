# -*- coding: utf-8 -*-
"""_gl_patch_timing2.py — 修正 index.html：narr_starts 需含尾部终点（55 项）＋ duration 全量替换"""
import json
import pathlib
import re

BASE = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
tim = json.loads((BASE / "audio/timing_gl-1-01.json").read_text(encoding="utf-8"))
starts = list(tim["starts"]) + [tim["total"]]
dur = tim["total"]

p = BASE / "runs/gl-1-01/code/index.html"
t = p.read_text(encoding="utf-8")

m = re.search(r"const narr_starts=Object\.freeze\(\[(.*?)\]\);", t, flags=re.S)
assert m
body = ",\n".join("%.3f" % s for s in starts)
t = t[:m.start()] + "const narr_starts=Object.freeze([\n" + body + "\n]);" + t[m.end():]

t = re.sub(r"309\.144", "%.3f" % dur, t)

p.write_text(t, encoding="utf-8")
# 自检
n = re.search(r"const narr_starts=Object\.freeze\(\[(.*?)\]\);", t, flags=re.S).group(1)
vals = [float(x) for x in re.findall(r"[\d.]+", n)]
print("narr_starts 项数", len(vals), "末值", vals[-1], "duration", dur,
      "单调", all(vals[i] > vals[i - 1] for i in range(1, len(vals))))
