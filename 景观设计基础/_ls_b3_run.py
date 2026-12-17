# -*- coding: utf-8 -*-
"""_ls_b3_run.py — 景观设计基础 B3 批产分阶段并行跑（solapi 高推理 + GPU NVENC）。

用法：
  python 景观设计基础/_ls_b3_run.py --stage tts    --workers 4 [segs…]
  python 景观设计基础/_ls_b3_run.py --stage codegen --workers 4 [segs…]
  python 景观设计基础/_ls_b3_run.py --stage final  --workers 2 [segs…]
阶段语义同 pipeline.produce --stage：
  tts     = 复用 storyboard.md → CosyVoice TTS → timing → narration → audit
  codegen = decide 两步 + codegen + 字幕带静态门禁（含就地重生成 ≤3 轮）
  final   = render（Chrome 抓帧 + h264_nvenc）→ QA → mux（NVENC 烧字幕）
断点：tts 看 audio/timing_<seg>.json；codegen 看 code/.done＋decision.json；final 看 out/final_<seg>.mp4>1MB。
"""
from __future__ import annotations
import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
PY = r"D:\ComfyUI_windows_portable\python_embeded\python.exe"
WRAP = str(ROOT / "_run_produce.py")
SPEC = ROOT / "景观设计基础" / "_ls_b3_spec.json"
import json  # noqa: E402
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
    env.update(PYTHONIOENCODING="utf-8", P103_MAX_TOKENS="131072")
    if stage == "tts":
        # 2026-12-18 用户定调：语速用默认（rate_base=0，不再放慢），时长门禁下限放宽到 280 s。
        # B1 实测（rate_base=-4／atempo 0.96）：1,442—1,475 字 → 294—309 s；改默认语速同稿约 282—297 s。
        env["P103_RATE_BASE"] = "0"
        # 6 路/段 × 6 段 = 36 并发撞过 DashScope 429（ls-1-02）；降到 3 路/段（18 并发）稳定
        env["P103_TTS_WORKERS"] = "3"
    if stage in ("codegen", "final"):
        env["P103_FORCE_WEB2D"] = "1"
    if stage == "final":
        env["P103_VENC"] = "nvenc"
        env.setdefault("P103_RENDER_SHARDS", "4")
        # 2026-12-18 B3 新增硬门禁：渲染前先跑运行时文字探针（拦截 fillText/strokeText 抓 undefined/NaN），
        # bad>0 或运行错就不许开渲（B1 有 2 段占位字是渲染完才发现的，白烧一轮 render）。
        tj = ROOT / "audio" / f"timing_{seg}.json"
        dur = json.loads(tj.read_text(encoding="utf-8"))["total"] if tj.exists() else 300
        pr = subprocess.run(["node", str(ROOT / "景观设计基础" / "_ls_b1_textprobe.mjs"),
                             f"--html=runs/{seg}/code/index.html",
                             f"--duration={float(dur):.2f}", "--step=1.5"],
                            cwd=str(ROOT), capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
        if pr.returncode != 0:
            return seg, f"FAIL-TEXTPROBE " + (pr.stdout or pr.stderr or "").strip()[-300:]
    log = ROOT / f"_lsb3_{stage}_{seg}.log"
    err = ROOT / f"_lsb3_{stage}_{seg}.err"
    cmd = [PY, "-X", "utf8", WRAP, f"runs/{seg}",
           "--topic", f"runs/{seg}/topic-{seg}.md",
           "--profile", "profiles/ls.profile.yaml",
           "--model", "solapi", "--effort", "high",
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
    ap.add_argument("--workers", type=int, default=3)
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
