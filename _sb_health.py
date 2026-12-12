# -*- coding: utf-8 -*-
"""_sb_health.py — 已修剪 storyboard 体检：句号 1..52 唯一连号；NEW 句不重复出现；句长分布"""
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SEGS = ["cad-3-01", "cad-3-03", "cad-3-05", "cad-3-06", "cad-4-01", "cad-4-02", "cad-4-03"]

for seg in SEGS:
    p = ROOT / "runs" / seg / "storyboard.md"
    t = p.read_text(encoding="utf-8-sig")
    narr = t.split("## Narration")[1].split("## Parameters")[0]
    pairs = re.findall(r"^(\d+)\.\s*(.+)$", narr, re.M)
    nums = [int(n) for n, _ in pairs]
    probs = []
    if sorted(nums) != list(range(1, 53)):
        dup = sorted({n for n in nums if nums.count(n) > 1})
        miss = sorted(set(range(1, 53)) - set(nums))
        probs.append(f"句号异常：缺{miss[:6]} 重复{dup[:6]} n={len(nums)}")
    # 重复内容句（剪枝错位换句的指纹：同一句出现两次）
    seen = {}
    for n, s in pairs:
        key = s[:18]
        if key in seen:
            probs.append(f"疑似重复句: {seen[key]} 与 {n} 同头「{key}」")
        seen[key] = n
    # 断句指纹：句子内容与句号跳跃（NEW 句前后文不接）难自动判——输出句长分布极值供人工
    lens = [len(s) for _, s in pairs]
    total = sum(lens)
    print(f"{seg}: 句 {len(nums)} / 字 {total} / 最长 {max(lens)}" + ("；" + "；".join(probs) if probs else " ✓"))
sys.exit(0)
