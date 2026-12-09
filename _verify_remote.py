# -*- coding: utf-8 -*-
"""核对网盘上各段目录是否 11 件套，并比对 mp4 字节数。"""
import os
import re
import subprocess
import sys

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
PY = r"D:\AI-Teaching-Assistant\OpenTutor\apps\api\.venv\Scripts\python.exe"
BDPAN = r"D:\baidu-sync\bdpan.py"
ROOT = "/apps/ss2archive/103/构成"
BUCKET = {}
for s in ["gc-00", "gc-1-01", "gc-1-02", "gc-1-03", "gc-1-04", "gc-2-01",
          "gc-2-02", "gc-2-03", "gc-2-04", "gc-2-05"]:
    BUCKET[s] = "B1"
for s in ["gc-3-01", "gc-3-02", "gc-3-03", "gc-3-04", "gc-3-05",
          "gc-4-01", "gc-4-02", "gc-4-03", "gc-4-04", "gc-4-05",
          "gc-5-01", "gc-5-02", "gc-5-03", "gc-5-04", "gc-5-05"]:
    BUCKET[s] = "B2"
for s in ["gc-6-01", "gc-6-02", "gc-6-03", "gc-6-04", "gc-6-05",
          "gc-7-01", "gc-7-02", "gc-7-03", "gc-7-04", "gc-7-05",
          "gc-8-01", "gc-8-02", "gc-8-03", "gc-8-04", "gc-8-05"]:
    BUCKET[s] = "B3"
for s in ["gc-9-01", "gc-9-02", "gc-9-03", "gc-9-04", "gc-9-05",
          "gc-10-01", "gc-10-02", "gc-10-03", "gc-10-04", "gc-10-05"]:
    BUCKET[s] = "B4"
for s in ["gc-11-01", "gc-11-02", "gc-11-03", "gc-11-04", "gc-11-05",
"gc-12-01", "gc-12-02", "gc-12-03", "gc-12-04", "gc-12-05",
"gc-ca1", "gc-ca2"]:
    BUCKET[s] = "B5"

for seg in sys.argv[1:]:
    remote = "%s/%s/%s" % (ROOT, BUCKET[seg], seg)
    r = subprocess.run([PY, "-X", "utf8", BDPAN, "ls", remote],
                       capture_output=True, text=True, encoding="utf-8")
    out = r.stdout
    if '"errno"' in out:
        print("%s ERROR %s" % (seg, out.strip()[:60]))
        continue
    files = re.findall(r"FILE\s+(\d+)\s+\d+\s+(\S+)", out)
    local = os.path.getsize(os.path.join(BASE, "runs", seg, "out", "final_%s.mp4" % seg))
    remote_mp4 = [int(b) for b, n in files if n == "final_%s.mp4" % seg]
    ok = len(files) == 11 and remote_mp4 and remote_mp4[0] == local
    print("%s files=%d mp4=%s local=%d %s" % (
        seg, len(files), remote_mp4[0] if remote_mp4 else "-", local,
        "OK" if ok else "MISMATCH"))