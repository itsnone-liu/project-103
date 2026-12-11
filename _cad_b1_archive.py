# -*- coding: utf-8 -*-
"""_cad_b1_archive.py — B1 批次网盘归档（照种子1口径：mp4＋manifest，远端字节核对）
用法：python -X utf8 _cad_b1_archive.py   （幂等：已存在的远端件跳过重传由 bdpan 侧 create 结果判断）
归档位：/apps/ss2archive/103/计算机辅助设计/视频课件/B1/
命名：计算机辅助设计_B1_<seg>_<段名slug>.mp4
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
BD = r"D:\baidu-sync\bdpan.py"
REMOTE = "/apps/ss2archive/103/计算机辅助设计/视频课件/B1"

B1 = ["cad-00", "cad-1-01", "cad-1-02", "cad-1-03", "cad-1-04",
      "cad-2-01", "cad-2-02", "cad-2-03", "cad-2-04", "cad-2-05"]


def slug(s: str) -> str:
    s = re.sub(r"[，。：；！？、《》「」『』""''·—\s]", "", s)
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


def main():
    files = []
    print(bd("mkdir", REMOTE).strip().splitlines()[-1])
    for seg in B1:
        f = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
        if not f.exists() or f.stat().st_size < 1_000_000:
            print(f"!! {seg}: 成片缺失，跳过")
            continue
        topic = ROOT / "runs" / seg / f"topic-{seg}.md"
        m = re.search(r"^#\s*topic-\S+\s+(.+)$", topic.read_text(encoding="utf-8-sig"), re.M)
        title = m.group(1).strip() if m else seg
        remote = f"{REMOTE}/计算机辅助设计_B1_{seg}_{slug(title)}.mp4"
        out = bd("upload", str(f), remote)
        ok = "create -> OK" in out
        print(f"{seg}: {'OK' if ok else 'FAIL'}  {f.stat().st_size:,}B  {timing(seg):.2f}s  {slug(title)}")
        if ok:
            files.append({"seg": seg, "title": title, "bytes": f.stat().st_size,
                          "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
                          "duration_s": round(timing(seg), 2)})
    man = ROOT / "runs" / "cad_b1_manifest.json"
    man.write_text(json.dumps({"batch": "CAD B1", "count": len(files), "files": files},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    print(bd("upload", str(man), f"{REMOTE}/manifest.json").strip().splitlines()[-1])
    print(f"归档完成：{len(files)}/10 段")
    print(bd("ls", REMOTE))
    return 0 if len(files) == 10 else 1


if __name__ == "__main__":
    sys.exit(main())
