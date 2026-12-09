# -*- coding: utf-8 -*-
"""把重渲段的 11 件套上传到网盘 /apps/ss2archive/103/构成/<桶>/<seg>/（3 线程）。"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
PY = r"D:\AI-Teaching-Assistant\OpenTutor\apps\api\.venv\Scripts\python.exe"
BDPAN = r"D:\baidu-sync\bdpan.py"
ROOT = "/apps/ss2archive/103/构成"

BUCKET = {}
for s in ["gc-1-01", "gc-1-02", "gc-1-03", "gc-1-04", "gc-2-01", "gc-2-02",
          "gc-2-03", "gc-2-04", "gc-2-05", "gc-00"]:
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

segs = sys.argv[1:]
tasks = []
for seg in segs:
    O = os.path.join(BASE, "runs", seg, "out")
    names = ["final_%s.mp4" % seg, "final_%s.ass" % seg, "poster.jpg", "qa_sheet.jpg",
             "_manifest.json"] + ["%s-frame-%02d.jpg" % (seg, i) for i in range(1, 7)]
    for n in names:
        tasks.append((seg, os.path.join(O, n), "%s/%s/%s/%s" % (ROOT, BUCKET[seg], seg, n)))


def put(t):
    seg, local, remote = t
    assert os.path.exists(local), local
    r = subprocess.run([PY, "-X", "utf8", BDPAN, "upload", local, remote],
                       capture_output=True, text=True, encoding="utf-8")
    ok = r.returncode == 0 and '"errno"' not in r.stdout
    return seg, os.path.basename(local), ok, (r.stdout or r.stderr).strip()[:80]


fails = 0
done = 0
with ThreadPoolExecutor(max_workers=3) as ex:
    for seg, name, ok, msg in ex.map(put, tasks):
        done += 1
        if not ok:
            fails += 1
            print("FAIL", seg, name, msg, flush=True)
        elif done % 20 == 0:
            print("progress %d/%d" % (done, len(tasks)), flush=True)
print("uploaded %d files, fails=%d" % (len(tasks), fails))