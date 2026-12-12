# -*- coding: utf-8 -*-
"""_cad_b3_sb.py — B3 前 10 段（ch6/ch7）storyboard 预生成：produce --stage storyboard
用法：python -X utf8 _cad_b3_sb.py [seg...]
日志：_labs/logs/cad_b3_sb.log（追加）
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
PY = sys.executable
SEGS = ["cad-6-01", "cad-6-02", "cad-6-03", "cad-6-04", "cad-6-05",
        "cad-7-01", "cad-7-02", "cad-7-03", "cad-7-04", "cad-7-05"]


def main():
    segs = sys.argv[1:] or SEGS
    for seg in segs:
        wd = ROOT / "runs" / seg
        sb = wd / "storyboard.md"
        if sb.exists() and sb.stat().st_size > 500:
            print(f"[{seg}] storyboard 已存在，跳过", flush=True)
            continue
        t0 = time.time()
        print(f"[{seg}] storyboard 生成中…", flush=True)
        cmd = [PY, "-X", "utf8", str(ROOT / "_run_produce.py"), str(wd),
               "--topic", str(wd / f"topic-{seg}.md"),
               "--model", "sol", "--effort", "high",
               "--profile", str(ROOT / "profiles" / "cad.profile.yaml"),
               "--title", seg, "--stage", "storyboard"]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", cwd=str(ROOT))
        ok = sb.exists() and sb.stat().st_size > 500
        print(f"[{seg}] {'OK' if ok else 'FAIL'} rc={r.returncode} "
              f"{int(time.time()-t0)}s {sb.stat().st_size if ok else 0}B", flush=True)
        if not ok:
            tail = (r.stdout or "")[-1200:] + (r.stderr or "")[-600:]
            print(tail, flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()