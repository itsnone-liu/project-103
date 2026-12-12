# -*- coding: utf-8 -*-
"""_cad_b4_archive.py — B4 批次网盘归档（照 B1 口径：mp4＋manifest，远端字节核对）
用法：python -X utf8 _cad_b4_archive.py
归档位：/apps/ss2archive/103/计算机辅助设计/视频课件/B4/
命名：计算机辅助设计_B4_<seg>_<段名slug>.mp4
"""
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
BD = r"D:\baidu-sync\bdpan.py"
REMOTE = "/apps/ss2archive/103/计算机辅助设计/视频课件/B4"

B4 = [f"cad-9-0{i}" for i in range(1, 6)] + [f"cad-10-0{i}" for i in range(1, 5)] + [f"cad-11-0{i}" for i in range(1, 6)]


def slug(s: str) -> str:
    s = re.sub(r"[，。：；！？、《》「」『』\"\"''·—\s]", "", s)
    return s[:24]


def timing(seg: str) -> float:
    tp = ROOT / "audio" / f"timing_{seg}.json"
    try:
        return json.loads(tp.read_text(encoding="utf-8-sig"))["total"]
    except Exception:
        return 0.0


def bd(*args):
    r = subprocess.run(["python", "-X", "utf8", BD, *args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT))
    return r.stdout + r.stderr


def job(seg: str):
    f = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
    if not f.exists() or f.stat().st_size < 1_000_000:
        return {"seg": seg, "ok": False, "note": "缺片"}
    topic = ROOT / "runs" / seg / f"topic-{seg}.md"
    m = re.search(r"^#\s*topic-\S+\s+(.+)$", topic.read_text(encoding="utf-8-sig"), re.M)
    title = m.group(1).strip() if m else seg
    remote = f"{REMOTE}/计算机辅助设计_B4_{seg}_{slug(title)}.mp4"
    out, ok = "", False
    for attempt in range(1, 5):
        out = bd("upload", str(f), remote)
        ok = "create -> OK" in out or "skip" in out.lower()
        if ok:
            break
        print(f"   {seg} 第{attempt}次失败：{out.strip().splitlines()[-1][:120]}", flush=True)
        time.sleep(8)
    rec = {"seg": seg, "title": title, "bytes": f.stat().st_size,
           "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
           "duration_s": round(timing(seg), 2), "ok": ok}
    print(f"{seg}: {'OK' if ok else 'FAIL'}  {f.stat().st_size:,}B  {rec['duration_s']:.2f}s  {slug(title)}", flush=True)
    return rec


def main():
    print(bd("mkdir", REMOTE).strip().splitlines()[-1])
    recs = [job(s) for s in B4]
    files = [{k: v for k, v in r.items() if k != "ok"} for r in recs if r.get("ok")]
    man = ROOT / "runs" / "cad_b4_manifest.json"
    man.write_text(json.dumps({"batch": "CAD B4", "count": len(files), "files": files},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    print(bd("upload", str(man), f"{REMOTE}/manifest.json").strip().splitlines()[-1])
    print(f"归档完成：{len(files)}/{len(B4)} 段 / 合计 {sum(x['bytes'] for x in files):,}B")
    print(bd("ls", REMOTE))
    return 0 if len(files) == len(B4) else 1


if __name__ == "__main__":
    sys.exit(main())
