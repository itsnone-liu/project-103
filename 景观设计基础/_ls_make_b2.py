# -*- coding: utf-8 -*-
"""_ls_make_b2.py — 由 B1 脚本机械派生 B2 脚本（只改批次标识，不改逻辑）。

替换：ls_b1→ls_b2、lsb1→lsb2、B1→B2、lsv→lsv2（审片页路由）、
      _archive_ls_b2_20261218 → _archive_ls_b2_20261218（沿用同日归档名）。
生成后仍需人工改：审计时长下限 290→280、run 的 rate_base -4→0、探针前置。
"""
from pathlib import Path

LS = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\景观设计基础")
SKIP = {"_ls_b1_fix_rate.py", "_ls_b1_fix_topic_rate.py", "_ls_b1_csvpatch.py",
        "_ls_b1_csvpeek.py", "_ls_b1_fsnote.py", "_ls_b1_botbox.py"}
done = []
for src in sorted(LS.glob("_ls_b1_*.py")):
    if src.name in SKIP:
        continue
    t = src.read_text(encoding="utf-8")
    t = t.replace("ls_b1", "ls_b2").replace("lsb1", "lsb2").replace("B1", "B2")
    t = t.replace("_ls_b2_20261218", "_ls_b2_20261218")
    if "lsv" in t:
        t = t.replace("lsv", "lsv2")
    dst = LS / src.name.replace("_ls_b1_", "_ls_b2_")
    dst.write_text(t, encoding="utf-8")
    done.append(dst.name)
print("派生", len(done), "个：", ", ".join(done))
