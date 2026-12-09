# -*- coding: utf-8 -*-
"""B3 重渲后重打包：抽六帧（第 4 帧＝对证位）→ qa_sheet → poster/manifest。"""
import json
import os
import subprocess
import sys

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
FF = os.path.join(BASE, "tools", "ffmpeg", "bin", "ffmpeg.exe")
PY = r"D:\AI-Teaching-Assistant\OpenTutor\apps\api\.venv\Scripts\python.exe"

FIG = {
    "gc-6-01": 123.8, "gc-6-02": 138.2, "gc-6-03": 205.0, "gc-6-04": 117.4,
    "gc-6-05": 113.9, "gc-7-01": 115.6, "gc-7-02": 114.3, "gc-7-03": 124.0,
    "gc-7-04": 109.1, "gc-7-05": 111.7, "gc-8-01": 113.9, "gc-8-02": 114.9,
    "gc-8-03": 113.6, "gc-8-04": 118.7, "gc-8-05": 125.8,
}
TITLE = {
    "gc-6-01": "对比：差别的显示", "gc-6-02": "六对比（上）：明度、色相、纯度",
    "gc-6-03": "色量平衡账：黄九紫三", "gc-6-04": "调和：差别的管理",
    "gc-6-05": "对比的开度管理：谁是主唱", "gc-7-01": "肌理怎么改写你的颜色",
    "gc-7-02": "同色三材质实测：±1 阶", "gc-7-03": "形式美法则的反作用",
    "gc-7-04": "色彩的提炼与采集重构", "gc-7-05": "重构的纪律：作业四收官",
    "gc-8-01": "五类专业现场", "gc-8-02": "室内正课：60-30-10",
    "gc-8-03": "光与色：第四个合伙人", "gc-8-04": "应用效果怎么验收",
    "gc-8-05": "青禾巷提案复盘",
}

segs = sys.argv[1:] or list(FIG)
for seg in segs:
    O = os.path.join(BASE, "runs", seg, "out")
    T = json.load(open(os.path.join(BASE, "audio", "timing_%s.json" % seg), encoding="utf-8"))
    dur = T["total"]
    times = [round(dur * 0.05, 1), round(dur * 0.17, 1), round(dur * 0.30, 1),
             FIG[seg], round(dur * 0.80, 1), round(dur * 0.94, 1)]
    mp4 = os.path.join(O, "final_%s.mp4" % seg)
    for i, t in enumerate(times, 1):
        cmd = [FF, "-hide_banner", "-loglevel", "error", "-ss", str(t), "-i", mp4,
               "-frames:v", "1", "-q:v", "2", "-y", os.path.join(O, "frame-%02d.jpg" % i)]
        subprocess.run(cmd, check=True)
    sheet = os.path.join(O, "qa_sheet.jpg")
    cmd = [FF, "-hide_banner", "-loglevel", "error"] + \
          sum([["-i", os.path.join(O, "frame-%02d.jpg" % i)] for i in range(1, 7)], []) + \
          ["-filter_complex", "xstack=inputs=6:layout=0_0|w0_0|w0+w1_0|0_h0|w0_h0|w0+w1_h0,scale=1920:-1",
           "-q:v", "3", "-y", sheet]
    subprocess.run(cmd, check=True)
    r = subprocess.run([PY, "-X", "utf8", os.path.join(BASE, "_b2_pack.py"), seg, TITLE[seg], "4"],
                       capture_output=True, text=True, encoding="utf-8")
    print(r.stdout.strip() or r.stderr.strip())