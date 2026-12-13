# -*- coding: utf-8 -*-
"""_audit_suitang_remote2.py — 远端两扫随堂件"""
import subprocess

BD = r"D:\baidu-sync\bdpan.py"
BASE = "/apps/ss2archive/103/"


def ls(p):
    o = subprocess.run(["python", "-X", "utf8", BD, "ls", p],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    return [ln for ln in o.splitlines() if ln.strip()]


COURSES = ["光与色彩", "室内色彩与图案设计", "移动UI交互设计", "设计标准与规范",
           "设计表达", "构成", "计算机辅助设计", "室内空间设计"]
for c in COURSES:
    top = ls(BASE + c)
    found, dirs = [], []
    for ln in top:
        p = ln.split()
        if len(p) >= 4 and p[0] == "DIR":
            dirs.append(p[-1])
            if "随堂" in p[-1]:
                found.append(f"{p[-1]}/")
        elif len(p) >= 4 and p[0] == "FILE" and "随堂" in p[-1]:
            found.append(p[-1])
    for d in dirs:
        for ln in ls(f"{BASE}{c}/{d}"):
            p = ln.split()
            if len(p) >= 4 and "随堂" in p[-1]:
                found.append(f"{d}/{p[-1]} ({p[1]}B)")
    print(f"== {c}: {('、'.join(found[:4]) if found else '❌ 无随堂件')}   [顶层 {len(top)} 项]")
