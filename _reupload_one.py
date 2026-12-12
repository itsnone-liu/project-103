# -*- coding: utf-8 -*-
"""_reupload_one.py — 单段重传＋刷新 manifest（用于 12-01 改稿重渲后）
用法：python -X utf8 _reupload_one.py <batch: b5> <seg>"""
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
BD = r"D:\baidu-sync\bdpan.py"
BATCH = {"b5": ("B5", "/apps/ss2archive/103/计算机辅助设计/视频课件/B5", "cad_b5_manifest.json"),
         "b4": ("B4", "/apps/ss2archive/103/计算机辅助设计/视频课件/B4", "cad_b4_manifest.json"),
         "b3": ("B3", "/apps/ss2archive/103/计算机辅助设计/视频课件/B3", "cad_b3_manifest.json")}


def slug(s: str) -> str:
    s = re.sub(r"[，。：；！？、《》「」『』\"\"''·—\s]", "", s)
    return s[:24]


def bd(*args):
    r = subprocess.run(["python", "-X", "utf8", BD, *args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT))
    return r.stdout + r.stderr


def main():
    key, seg = sys.argv[1], sys.argv[2]
    tag, remote_dir, man_name = BATCH[key]
    f = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
    topic = ROOT / "runs" / seg / f"topic-{seg}.md"
    m = re.search(r"^#\s*topic-\S+\s+(.+)$", topic.read_text(encoding="utf-8-sig"), re.M)
    title = m.group(1).strip() if m else seg
    remote = f"{remote_dir}/计算机辅助设计_{tag}_{seg}_{slug(title)}.mp4"
    out = ""
    for attempt in range(1, 6):
        out = bd("upload", str(f), remote)
        if "create -> OK" in out or "skip" in out.lower():
            break
        print(f"第{attempt}次失败：{out.strip().splitlines()[-1][:120]}")
        time.sleep(8)
    print("上传:", out.strip().splitlines()[-1])

    man = ROOT / "runs" / man_name
    d = json.loads(man.read_text(encoding="utf-8-sig"))
    for rec in d["files"]:
        if rec["seg"] == seg:
            rec["bytes"] = f.stat().st_size
            rec["sha256"] = hashlib.sha256(f.read_bytes()).hexdigest()
            rec["duration_s"] = round(json.loads((ROOT / "audio" / f"timing_{seg}.json").read_text(encoding="utf-8-sig"))["total"], 2)
    man.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    print("manifest 刷新:", bd("upload", str(man), f"{remote_dir}/manifest.json").strip().splitlines()[-1])
    print("合计", sum(x["bytes"] for x in d["files"]), "B /", d["count"], "段")


if __name__ == "__main__":
    main()
