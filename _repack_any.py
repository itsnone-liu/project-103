# -*- coding: utf-8 -*-
"""通用重打包：抽六帧（第 4 帧＝对证位/中点）→ qa_sheet → poster/manifest。
用法: python _repack_any.py <seg> "<title>" <posterN> [figtime]
"""
import json
import os
import subprocess
import sys

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
FF = os.path.join(BASE, "tools", "ffmpeg", "bin", "ffmpeg.exe")
PY = r"D:\AI-Teaching-Assistant\OpenTutor\apps\api\.venv\Scripts\python.exe"

seg, title, poster_n = sys.argv[1], sys.argv[2], sys.argv[3]
fig_t = float(sys.argv[4]) if len(sys.argv) > 4 else None
O = os.path.join(BASE, "runs", seg, "out")
T = json.load(open(os.path.join(BASE, "audio", "timing_%s.json" % seg), encoding="utf-8"))
dur = T["total"]
mid = fig_t if fig_t is not None else round(dur * 0.50, 1)
times = [round(dur * 0.05, 1), round(dur * 0.17, 1), round(dur * 0.30, 1),
         round(mid, 1), round(dur * 0.80, 1), round(dur * 0.94, 1)]
mp4 = os.path.join(O, "final_%s.mp4" % seg)
for i, t in enumerate(times, 1):
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-ss", str(t), "-i", mp4,
                    "-frames:v", "1", "-q:v", "2", "-y",
                    os.path.join(O, "frame-%02d.jpg" % i)], check=True)
cmd = [FF, "-hide_banner", "-loglevel", "error"] + \
      sum([["-i", os.path.join(O, "frame-%02d.jpg" % i)] for i in range(1, 7)], []) + \
      ["-filter_complex",
       "xstack=inputs=6:layout=0_0|w0_0|w0+w1_0|0_h0|w0_h0|w0+w1_h0,scale=1920:-1",
       "-q:v", "3", "-y", os.path.join(O, "qa_sheet.jpg")]
subprocess.run(cmd, check=True)
r = subprocess.run([PY, "-X", "utf8", os.path.join(BASE, "_b2_pack.py"), seg, title, poster_n],
                   capture_output=True, text=True, encoding="utf-8")
print(r.stdout.strip() or r.stderr.strip())