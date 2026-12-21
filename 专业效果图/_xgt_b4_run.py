# -*- coding: utf-8 -*-
"""_xgt_b4_run.py — 专业效果图 B4 批产（收官）分阶段并行跑（gpt 直连 sol gpt-6.2-sol 高推理 + GPU NVENC）。

用法：
  python -X utf8 专业效果图/_xgt_b4_run.py --stage tts    --workers 4 [segs…]
  python -X utf8 专业效果图/_xgt_b4_run.py --stage codegen --workers 4 [segs…]
  python -X utf8 专业效果图/_xgt_b4_run.py --stage final  --workers 2 [segs…]
阶段语义同 pipeline.produce --stage（与 _zt_b1_run.py 同款，断点续跑）：
  tts     = 复用 storyboard.md → CosyVoice TTS → timing → narration → audit
  codegen = decide 两步 + codegen + 字幕带静态门禁（含就地重生成 ≤3 轮）
  final   = render（Chrome 抓帧 + h264_nvenc）→ QA → mux（NVENC 烧字幕）
断点：tts 看 audio/timing_<seg>.json；codegen 看 code/.done＋decision.json；final 看 out/final_<seg>.mp4>1MB。

xgt 口径（对 zt 的差异）：
  - profile = profiles/xgt.profile.yaml；model=sol（codex 代理 127.0.0.1:8080 gpt-6.2-sol，gpt 直连，env CODEX_PROXY_API_KEY）
  - xgt-3-03 种子已交付（final mp4 >1MB）→ 全 stage SKIP-DONE；本批实际新产 15 段
  - 龙小淳默认语速（1,440—1,470 字 ≈ 299—305 s，稳在 280—330 门禁）；TTS 3 路/段
  - PYTHONUNBUFFERED=1（502 重试 print 被块缓冲吞掉教训）
"""
from __future__ import annotations
import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
PY = r"D:\ComfyUI_windows_portable\python_embeded\python.exe"
WRAP = str(ROOT / "_run_produce.py")
SPEC = ROOT / "专业效果图" / "_xgt_b4_spec.json"
ALL = [s["seg"] for s in json.loads(SPEC.read_text(encoding="utf-8"))["segments"]]


def done(seg: str, stage: str) -> bool:
    wd = ROOT / "runs" / seg
    if stage == "tts":
        return (ROOT / "audio" / f"timing_{seg}.json").exists()
    if stage == "codegen":
        return (wd / "code" / ".done").exists() and (wd / "decision.json").exists()
    return (wd / "out" / f"final_{seg}.mp4").exists() and (wd / "out" / f"final_{seg}.mp4").stat().st_size > 1_000_000


def run_one(seg: str, stage: str, attempts: int = 2) -> tuple[str, str]:
    if done(seg, stage):
        return seg, "SKIP-DONE"
    wd = ROOT / "runs" / seg
    if not (wd / "storyboard.md").exists():
        return seg, "SKIP-NO-STORYBOARD"
    env = os.environ.copy()
    env.update(PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1", P103_MAX_TOKENS="131072")
    if stage == "tts":
        env["P103_TTS_WORKERS"] = "3"
    if stage in ("codegen", "final"):
        env["P103_FORCE_WEB2D"] = "1"
    if stage == "final":
        env["P103_VENC"] = "nvenc"
        env.setdefault("P103_RENDER_SHARDS", "4")
    log = ROOT / f"_xgtb4_{stage}_{seg}.log"
    err = ROOT / f"_xgtb4_{stage}_{seg}.err"
    cmd = [PY, "-X", "utf8", WRAP, f"runs/{seg}",
           "--topic", f"runs/{seg}/topic-{seg}.md",
           "--profile", "profiles/xgt.profile.yaml",
           "--model", "sol", "--effort", "high",
           "--title", seg, "--stage", stage]
    t0 = time.time()
    for k in range(1, attempts + 1):
        with open(log, "w", encoding="utf-8") as fo, open(err, "w", encoding="utf-8") as fe:
            r = subprocess.run(cmd, cwd=str(ROOT), env=env, stdout=fo, stderr=fe, text=True)
        dt = (time.time() - t0) / 60
        if r.returncode == 0 and done(seg, stage):
            return seg, f"OK {dt:.1f}min"
        tail = ""
        try:
            lines = [l for l in log.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
            tail = " | ".join(lines[-3:])[:400]
        except Exception:
            pass
        if k < attempts:
            time.sleep(30)
        else:
            return seg, f"FAIL rc={r.returncode} {dt:.1f}min :: {tail}"
    return seg, "FAIL"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["tts", "codegen", "final"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("segs", nargs="*")
    a = ap.parse_args()
    segs = a.segs or ALL
    results = []
    with ThreadPoolExecutor(max_workers=max(1, a.workers)) as ex:
        futs = {ex.submit(run_one, s, a.stage): s for s in segs}
        for fut in as_completed(futs):
            seg, msg = fut.result()
            print(f"[{time.strftime('%H:%M:%S')}] {seg}: {msg}", flush=True)
            results.append((seg, msg))
    bad = [s for s, m in results if m.startswith("FAIL")]
    print(f"STAGE={a.stage} DONE ok={sum(1 for _, m in results if m.startswith(('OK', 'SKIP')))}/{len(results)} fail={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())



