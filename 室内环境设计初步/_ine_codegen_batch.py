# -*- coding: utf-8 -*-
"""_ine_codegen_batch.py — ine 段并行 codegen（decide + index.html），带断点与 1 次重试。

用法: python _ine_codegen_batch.py --workers 3 ine-00 ine-1-01 ...
只处理已有 timing 的段；code/.done＋decision.json 已存在的段跳过。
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
    timing = ROOT / "audio" / f"timing_{sid}.json"
    if not timing.exists():
        return sid, "SKIP-NO-TIMING"
    if (wd / "code" / ".done").exists() and (wd / "decision.json").exists():
        return sid, "SKIP-DONE"
    env = os.environ.copy()
    env.update(P103_FORCE_WEB2D="1", P103_RATE_BASE="-8",
               P103_MAX_TOKENS="131072", PYTHONIOENCODING="utf-8")
    log = ROOT / f"_ine_codegen_{sid}.out.log"
    err = ROOT / f"_ine_codegen_{sid}.err.log"
    for attempt in range(1, 3):
        t0 = time.time()
        with open(log, "w", encoding="utf-8") as fo, open(err, "w", encoding="utf-8") as fe:
            r = subprocess.run(
                [PY, "-X", "utf8", "-m", "pipeline.produce", f"runs/{sid}",
                 "--topic", f"runs/{sid}/topic-{sid}.md", "--model", "solapi",
                 "--effort", "high", "--profile", "profiles/ine.profile.yaml",
                 "--stage", "codegen"],
                cwd=str(ROOT), env=env, stdout=fo, stderr=fe, text=True)
        dt = (time.time() - t0) / 60
        if r.returncode == 0 and (wd / "code" / ".done").exists():
            return sid, f"OK {dt:.1f}min"
        tail = ""
        try:
            tail = "\n".join(log.read_text(encoding="utf-8", errors="replace").splitlines()[-3:])
        except Exception:
            pass
        if attempt < 2:
            time.sleep(20)
        else:
            return sid, f"FAIL rc={r.returncode} {dt:.1f}min :: {tail[-300:]}"
    return sid, "FAIL"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("sids", nargs="+")
    a = ap.parse_args()
    results = []
    with ThreadPoolExecutor(max_workers=max(1, a.workers)) as ex:
        futs = {ex.submit(run_one, s): s for s in a.sids}
        for fut in as_completed(futs):
            sid, msg = fut.result()
            print(f"[{time.strftime('%H:%M:%S')}] {sid}: {msg}", flush=True)
            results.append((sid, msg))
    bad = [r for r in results if r[1].startswith("FAIL")]
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
