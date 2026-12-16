# -*- coding: utf-8 -*-
"""_ine_tts_batch.py — B1 指定段：assets 预置 + storyboard 生成 + TTS/audit（rate −8）。

用法: python _ine_tts_batch.py ine-00 ine-1-01 ...
日志: _ine_tts_<sid>.log；摘要打到 stdout。
"""
from __future__ import annotations
import os
import pathlib
import re
import subprocess
import sys
import time

ROOT = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
PY = r"D:\AI-Teaching-Assistant\OpenTutor\apps\api\.venv\Scripts\python.exe"
IMG = ROOT / "室内环境设计初步" / "_figures" / "png"


def prep_assets(sid: str, t: str) -> list[str]:
    figs = sorted(set(re.findall(r"fig-(\d{2})-(\d{2})", t)))
    assets = ROOT / "runs" / sid / "code" / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for ch, num in figs:
        src = IMG / f"fig-{ch}-{num}.png"
        if not src.exists():
            print(f"[{sid}] MISSING FIG {src}")
            continue
        names = {f"fig-{ch}-{num}"}
        n = int(num)
        for nm in (f"fig-{int(ch)}-{n}", f"fig{ch}{num}", f"fig{int(ch)}{n}",
                   f"{int(ch)}-{n}", f"{ch}-{num}", f"figure-{int(ch)}-{n}",
                   f"figure-{ch}-{num}", f"fig-{ch}-{num}_fig",
                   f"图{int(ch)}-{n}", f"图 {int(ch)}-{n}"):
            names.add(nm)
        for nm in names:
            for ext in (".png", ".jpg"):
                (assets / (nm + ext)).write_bytes(src.read_bytes())
    return [f"fig-{a}-{b}" for a, b in figs]


def main():
    sids = sys.argv[1:]
    if not sids:
        raise SystemExit("usage: _ine_tts_batch.py <sid> [...]")
    env = os.environ.copy()
    env.update(P103_FORCE_WEB2D="1", P103_RATE_BASE="-8", P103_TTS_WORKERS="6",
               P103_MAX_TOKENS="131072", PYTHONIOENCODING="utf-8")
    for sid in sids:
        t0 = time.time()
        wd = ROOT / "runs" / sid
        topic = (wd / f"topic-{sid}.md").read_text(encoding="utf-8")
        figs = prep_assets(sid, topic)
        r = subprocess.run([PY, "-X", "utf8", str(ROOT / "室内环境设计初步" / "_ine_build_sb.py"), sid],
                           cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
        print(f"[{sid}] sb: {r.stdout.strip()} {r.stderr[-200:]}", flush=True)
        for name in (f"timing_{sid}.json",):
            p = ROOT / "audio" / name
            if p.exists():
                p.unlink()
        for name in (f"narration_{sid}.wav", f"scene_{sid}.json"):
            p = ROOT / "audio" / name
            if p.exists():
                p.unlink()
        logp = ROOT / f"_ine_tts_{sid}.log"
        with open(logp, "w", encoding="utf-8") as fo:
            rr = subprocess.run(
                [PY, "-X", "utf8", "-m", "pipeline.produce", f"runs/{sid}",
                 "--topic", f"runs/{sid}/topic-{sid}.md", "--model", "solapi",
                 "--effort", "high", "--profile", "profiles/ine.profile.yaml", "--stage", "tts"],
                cwd=str(ROOT), env=env, stdout=fo, stderr=subprocess.STDOUT, text=True)
        txt = logp.read_text(encoding="utf-8", errors="replace")
        tail = [ln for ln in txt.splitlines() if "timing: total=" in ln or "tts:" in ln or "AUDIT" in ln]
        print(f"[{sid}] rc={rr.returncode} {time.time()-t0:.0f}s figs={figs}", flush=True)
        print("   " + " | ".join(tail[-3:]), flush=True)
        if rr.returncode != 0:
            print(txt[-1200:], flush=True)


if __name__ == "__main__":
    main()
