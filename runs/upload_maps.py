# -*- coding: utf-8 -*-
"""12 张对照表 v1 上传网盘并回读核验（字节 + SHA256）。"""
import sys, io, json, hashlib, subprocess, os
sys.path.insert(0, r"D:\baidu-sync")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import bdpan

R = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
M = R + r"\runs\_maps"
PY = r"D:\AI-Teaching-Assistant\OpenTutor\apps\api\.venv\Scripts\python.exe"

JOBS = [
    (M + r"\人体工程学_视频课件_章节对照表_v1.md",   "/apps/ss2archive/103/人体工程学/视频课件/人体工程学_视频课件_章节对照表_v1.md"),
    (M + r"\室内构造与材料学_视频课件_章节对照表_v1.md", "/apps/ss2archive/103/室内构造与材料学/视频课件/室内构造与材料学_视频课件_章节对照表_v1.md"),
    (M + r"\商业空间设计_视频课件_章节对照表_v1.md",   "/apps/ss2archive/103/商业空间设计/视频课件/商业空间设计_视频课件_章节对照表_v1.md"),
    (M + r"\室内空间设计_视频课件_章节对照表_v1.md",   "/apps/ss2archive/103/室内空间设计/视频课件/室内空间设计_视频课件_章节对照表_v1.md"),
    (M + r"\室内色彩与图案设计_视频课件_章节对照表_v1.md", "/apps/ss2archive/103/室内色彩与图案设计/视频课件/室内色彩与图案设计_视频课件_章节对照表_v1.md"),
    (M + r"\移动UI交互设计_视频课件_章节对照表_v1.md",  "/apps/ss2archive/103/移动UI交互设计/视频课件/移动UI交互设计_视频课件_章节对照表_v1.md"),
    (M + r"\光与色彩_视频课件_章节对照表_v1.md",      "/apps/ss2archive/103/光与色彩/视频课件/光与色彩_视频课件_章节对照表_v1.md"),
    (M + r"\设计基础_视频课件_章节对照表_v1.md",      "/apps/ss2archive/103/设计基础/视频课件/设计基础_视频课件_章节对照表_v1.md"),
    (M + r"\设计标准与规范_视频课件_章节对照表_v1.md",  "/apps/ss2archive/103/设计标准与规范/视频课件/设计标准与规范_视频课件_章节对照表_v1.md"),
    (M + r"\现代设计史_视频课件_章节对照表_v1.md",     "/apps/ss2archive/103/现代设计史/视频/现代设计史_视频课件_章节对照表_v1.md"),
    (M + r"\环境心理学_视频课件_章节对照表_v1.md",     "/apps/ss2archive/103/环境心理学/环境心理学_视频课件_章节对照表_v1.md"),
    (M + r"\设计制图_视频课件_章节对照表_v1.md",      "/apps/ss2archive/103/设计制图/设计制图_视频课件_章节对照表_v1.md"),
]


def sha(p):
    h = hashlib.sha256()
    h.update(io.open(p, "rb").read())
    return h.hexdigest()


report = []
for local, remote in JOBS:
    lp = sha(local)
    sz = os.path.getsize(local)
    r = subprocess.run([PY, r"D:\baidu-sync\bdpan.py", "upload", local, remote],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok_up = "path" in (r.stdout or "") or "done" in (r.stdout or "") or r.returncode == 0
    # 远端核验：list 字节
    parent, name = remote.rsplit("/", 1)
    out = bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file",
                    params={"method": "list", "access_token": bdpan.get_token(), "dir": parent, "limit": 100})
    e = next((x for x in out.get("list", []) if x["server_filename"] == name), None)
    rsz = e["size"] if e else None
    # 回读 SHA256
    rh = None
    tmp = R + r"\runs\_verify_tmp.md"
    d = subprocess.run([PY, r"D:\baidu-sync\_bd_dl.py", remote, tmp],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if os.path.exists(tmp):
        rh = sha(tmp)
        os.remove(tmp)
    row = (os.path.basename(local), sz, rsz, lp[:16], rh[:16] if rh else None,
           "OK" if (rsz == sz and rh == lp) else "FAIL")
    report.append(row)
    print("%-44s 本地%7d 远端%7s sha %s/%s %s" % row)
print("—— 汇总 ——")
bad = [r for r in report if r[5] != "OK"]
print("12 件上传，成功核验 %d / 12；失败：%s" % (12 - len(bad), [r[0] for r in bad] or "无"))
