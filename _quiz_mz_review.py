# -*- coding: utf-8 -*-
"""_quiz_mz_review.py — 逐题打印（含被引口播句），供人工/自查复核。"""
import sys

sys.path.insert(0, r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
from _quiz_lib import seg_list, timing, title  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
start = int(sys.argv[1]) if len(sys.argv) > 1 else 1
end = int(sys.argv[2]) if len(sys.argv) > 2 else 62
segs = seg_list("mz")
for i, seg in enumerate(segs, 1):
    if not (start <= i <= end):
        continue
    d = json.loads((ROOT / "runs" / "_quiz_mz" / f"{seg}.json").read_text(encoding="utf-8-sig"))
    texts = timing(seg)["texts"]
    sn = d["sent_no"]
    print(f"## {i:02d} {seg} | {d['qtype']} | 句 {sn}/{len(texts)} | {title(seg)}")
    print(f"   引句: {texts[sn - 1]}")
    print(f"   题干: {d['stem']}")
    if d["qtype"] == "单选":
        for k, o in enumerate(d["options"]):
            print(f"     {'*' if k == d['answer_index'] else ' '} {'ABCD'[k]}. {o}")
    else:
        for k, p in enumerate(d["answer_points"], 1):
            print(f"     {k}. {p}")
    print(f"   解析: {d['analysis']}")
