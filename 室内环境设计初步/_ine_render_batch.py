# -*- coding: utf-8 -*-
"""_ine_render_batch.py — ine 段并行 render/QA/mux（final），带断点。

用法: python _ine_render_batch.py --workers 2 ine-00 ine-1-01 ...
要求 code/.done 与 timing 已存在；final_<sid>.mp4 > 1MB 的段跳过。
"""
from __future__ import annotations
import argparse
import os
import pathlib
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
PY = r"D:\AI-Teaching-Assistant\OpenTutor\apps\api\.venv\Scripts\python.exe"


def run_one(sid: str) -> tuple[str, str]:
    wd = ROOT / "runs" / sid
    final = wd / "out" / f"final_{sid}.mp4"
    if final.exists() and final.stat().st_size > 1_000_000:
        return sid, "SKIP-FINAL"
    if not (wd / "code" / ".done").exists():
        return sid, "SKIP-NO-CODEGEN"
    if not (ROOT / "audio" / f"timing_{sid}.json").exists():
        return sid, "SKIP-NO-TIMING"
    env = os.environ.copy()
    env.update(P103_FORCE_WEB2D="1", P103_RATE_BASE="-8",
               P103_RENDER_SHARDS=os.environ.get("P103_RENDER_SHARDS", "4"),
               PYTHONIOENCODING="utf-8")
    log = ROOT / f"_ine_render_{sid}.out.log"
    err = ROOT / f"_ine_render_{sid}.err.log"
    t0 = time.time()
    with open(log, "w", encoding="utf-8") as fo, open(err, "w", encoding="utf-8") as fe:
        r = subprocess.run(
            [PY, "-X", "utf8", "-m", "pipeline.produce", f"runs/{sid}",
             "--topic", f"runs/{sid}/topic-{sid}.md", "--model", "solapi",
             "--effort", "high", "--profile", "profiles/ine.profile.yaml",
             "--stage", "final"],
            cwd=str(ROOT), env=env, stdout=fo, stderr=fe, text=True, timeout=7200)
    dt = (time.time() - t0) / 60
    if r.returncode == 0 and final.exists() and final.stat().st_size > 1_000_000:
        return sid, f"OK {final.stat().st_size/1e6:.1f}MB {dt:.1f}min"
    tail = ""
    try:
        tail = "\n".join(log.read_text(encoding="utf-8", errors="replace").splitlines()[-5:])
    except Exception:
        pass
    return sid, f"FAIL rc={r.returncode} {dt:.1f}min :: {tail[-500:]}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("sids", nargs="+")
    a = ap.parse_args()
    results = []
    with ThreadPoolExecutor(max_workers=max(1, a.workers)) as ex:
        futs = {ex.submit(run_one, s): s for s in a.sids}
        for fut in as_completed(futs):
            sid, msg = fut.result()
            print(f"[{time.strftime('%H:%M:%S')}] {sid}: {msg}", flush=True)
            results.append((sid, msg))
    return 1 if any(m.startswith("FAIL") for _, m in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
