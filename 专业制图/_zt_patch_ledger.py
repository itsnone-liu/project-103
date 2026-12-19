# -*- coding: utf-8 -*-
"""_zt_patch_ledger.py — 台账变更行补网盘归档（一次小补丁）。"""
import io

p = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\课程课件完成情况台账_v1.md"
t = io.open(p, encoding="utf-8").read()
old = "⑤ 记录 `视频课件_种子v1记录-zt-7-04.md` 终稿 | 待 push（hash 回填） |"
new = ("⑤ 记录 `视频课件_种子v1记录-zt-7-04.md` 终稿；"
       "⑥ 网盘归档 `/apps/ss2archive/103/专业制图/视频/`（tar.gz＋manifest＋sha256，3 件，28,472,924 B）"
       " | 待 push（hash 回填） |")
if old in t:
    io.open(p, "w", encoding="utf-8", newline="").write(t.replace(old, new))
    print("已补网盘归档")
else:
    print("未命中；尾部片段:", t[-160:])
