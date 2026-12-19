# -*- coding: utf-8 -*-
"""_zt_seed_run.py — 专业制图视频线种子分阶段跑（gpt 直连 astra 6.3 + GPU NVENC）。

用法（g1 cwd 或 103 根均可，内部固定 103 根）：
  python -X utf8 专业制图/_zt_seed_run.py --stage tts    [--seg zt-7-04]
  python -X utf8 专业制图/_zt_seed_run.py --stage codegen [--seg zt-7-04]
  python -X utf8 专业制图/_zt_seed_run.py --stage final  [--seg zt-7-04]
阶段语义同 pipeline.produce --stage：
  tts     = 复用 storyboard.md → CosyVoice TTS → timing → narration → audit
  codegen = decide 两步 + codegen + 字幕带静态门禁（含就地重生成 ≤3 轮）
  final   = render（Chrome 抓帧 + h264_nvenc）→ QA → mux（NVENC 烧字幕）
断点：tts 看 audio/timing_<seg>.json；codegen 看 code/.done＋decision.json；final 看 out/final_<seg>.mp4>1MB。

与 mz B1 差异：
  - 模型＝astra（gpt 直连：codex 代理 127.0.0.1:8080，gpt-6.3-astra，CODEX_PROXY_API_KEY；
    2026-12-20 用户澄清"gptw 是打错字、不存在"——此前 astra_gptw/pro365 线作废。
    代理口 2026-12-20 实测在线：/v1/models 14 模型含 gpt-6.3-astra）
  - profile = profiles/zt.profile.yaml（zt 口播纪律/色板/角标）
  - 长任务建议 Start-Process cmd /c 启动器后台跑＋log 轮询（mz 教训④：不用 pwsh Start-Job）
"""
from __future__ import annotations
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
PY = r"D:\ComfyUI_windows_portable\python_embeded\python.exe"
WRAP = str(ROOT / "_run_produce.py")
MODEL = "astra"
PROFILE = "profiles/zt.profile.yaml"
DEFAULT_SEGS = ["zt-7-04"]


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
    # PYTHONUNBUFFERED：llm.py 的重试/错误 print 不落盘会被块缓冲吞掉（2026-12-20 种子实测：
    # 8080 连接已 TIME_WAIT 却四分钟无日志，无法判断是慢还是 429/1308 静默重试）
    env.update(PYTHONIOENCODING="utf-8", P103_MAX_TOKENS="131072", PYTHONUNBUFFERED="1")
    if stage == "tts":
        # zt：默认语速（rate_base=0）。1,440—1,470 字 ≈ 299—305 s，直接过门禁，勿加 P103_RATE_BASE
        env["P103_TTS_WORKERS"] = "3"
    if stage in ("codegen", "final"):
        env["P103_FORCE_WEB2D"] = "1"
    if stage == "final":
        env["P103_VENC"] = "nvenc"
        env.setdefault("P103_RENDER_SHARDS", "4")
    log = ROOT / f"_zt_{stage}_{seg}.log"
    err = ROOT / f"_zt_{stage}_{seg}.err"
    cmd = [PY, "-X", "utf8", WRAP, f"runs/{seg}",
           "--topic", f"runs/{seg}/topic-{seg}.md",
           "--profile", PROFILE,
           "--model", MODEL, "--effort", "high",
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
    global MODEL                     # 2026-12-20 修：global 声明须先于任何 MODEL 引用
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["tts", "codegen", "final"])
    ap.add_argument("--model", default=MODEL, help=f"覆盖模型名（缺省 {MODEL}）")
    ap.add_argument("--segs", nargs="*", default=DEFAULT_SEGS)
    a = ap.parse_args()
    MODEL = a.model
    results = []
    for s in a.segs:
        seg, msg = run_one(s, a.stage)
        print(f"[{time.strftime('%H:%M:%S')}] {seg}: {msg}", flush=True)
        results.append((seg, msg))
    bad = [s for s, m in results if m.startswith("FAIL")]
    print(f"STAGE={a.stage} DONE ok={sum(1 for _, m in results if m.startswith(('OK', 'SKIP')))}/{len(results)} fail={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
