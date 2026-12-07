"""B2 打包：poster（取对证位帧）＋ 六帧改名 ＋ manifest（SHA256）。

用法: python _b2_pack.py <seg> <seed标题> [posterFrame=2]
"""
import hashlib
import json
import os
import shutil
import sys

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
seg = sys.argv[1]
seed = sys.argv[2]
poster_n = int(sys.argv[3]) if len(sys.argv) > 3 else 2
O = rf"{BASE}\runs\{seg}\out"
T = json.load(open(rf"{BASE}\audio\timing_{seg}.json", encoding="utf-8"))

src = rf"{O}\frame-{poster_n:02d}.jpg"
assert os.path.exists(src), src
shutil.copy(src, rf"{O}\poster.jpg")
for i in range(1, 7):
    shutil.copy(rf"{O}\frame-0{i}.jpg", rf"{O}\{seg}-frame-0{i}.jpg")

man = {
    "course": "构成（平面、色彩、立体）",
    "model": "claude-opus-5-5 high (llmapi.pro)",
    "chars": sum(len(x) for x in T["texts"]),
    "duration_s": round(T["total"], 2),
    "sentences": len(T["starts"]),
    "seed": seed,
    "produced": "2026-12-07",
    "files": {},
}
for fn in [f"final_{seg}.mp4", f"final_{seg}.ass", "poster.jpg", "qa_sheet.jpg"]:
    b = open(rf"{O}\{fn}", "rb").read()
    man["files"][fn] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
json.dump(man, open(rf"{O}\_manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(seg, "ok", man["chars"], "字", man["duration_s"], "s poster=frame-%02d" % poster_n)