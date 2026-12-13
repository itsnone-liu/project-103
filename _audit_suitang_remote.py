# -*- coding: utf-8 -*-
"""_audit_suitang_remote.py — 远端逐课核点随堂件"""
import subprocess

BD = r"D:\baidu-sync\bdpan.py"
BASE = "/apps/ss2archive/103/"
COURSES = ["人体工程学", "商业空间设计", "设计制图", "室内空间设计", "设计表达",
           "构成", "计算机辅助设计", "室内构造与材料学"]

for c in COURSES:
    out = subprocess.run(["python", "-X", "utf8", BD, "ls", BASE + c],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    lines = [ln for ln in out.splitlines() if ln.strip()]
    st = [ln for ln in lines if "随堂" in ln]
    print(f"== {c}  ({len(lines)} 项)")
    for ln in st[:6]:
        print("   随堂>", ln[:150])
    if not st:
        # 打印一二级目录名，便于定位考务包
        dirs = [ln.split()[-1] for ln in lines if ln.startswith(("DIR", "FOLDER"))]
        print("   无随堂字样；顶层目录:", "、".join(dirs[:12]))
