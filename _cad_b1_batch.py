# -*- coding: utf-8 -*-
"""_cad_b1_batch.py — CAD 视频课件 B1 批产（10 段：cad-00＋cad-1-01..04＋cad-2-01..05）
产线口径（2026-12-11 种子排障定档）：
  - P103_RATE_BASE=-8（龙小淳 0.92，全系列配音规格）
  - P103_MAX_TOKENS=131072（sol 高推理 reasoning 计入 completion，65k 会截断）
  - 对证位图预置 runs/<seg>/code/assets/（fig 名＋.png/.jpg/.jpeg 三别名）——
    capture 注入 P103_ASSET_DATA 数据 URI，代码不再 fetch 不存在路径（netfail 消零）
断点续跑：final mp4 存在即跳过该段；topic 缺失记 SKIP-TOPIC（不阻塞后续段）。
日志：_labs/logs/cad_b1_batch.log（本脚本 print 全部落盘由重定向承担）。
"""
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
PY = r"D:\ComfyUI_windows_portable\python_embeded\python.exe"
FIGS = ROOT / "计算机辅助设计" / "_figures" / "png"

B1 = ["cad-00", "cad-1-01", "cad-1-02", "cad-1-03", "cad-1-04",
      "cad-2-01", "cad-2-02", "cad-2-03", "cad-2-04", "cad-2-05"]

os.environ["P103_RATE_BASE"] = "-8"
os.environ["P103_MAX_TOKENS"] = "131072"


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def stage_assets(seg: str) -> list:
    """从 topic 提对证位 fig 并预置三别名到 code/assets/；返回预置清单。"""
    topic = ROOT / "runs" / seg / f"topic-{seg}.md"
    if not topic.exists():
        return []
    text = topic.read_text(encoding="utf-8-sig")
    figs = sorted(set(re.findall(r"fig-(\d+-\d+)", text)))
    staged = []
    for f in figs:
        src = FIGS / f"fig-{f}.png"
        if not src.exists():
            log(f"  !! fig-{f}.png 源不存在（figure_catalog 核对）")
            continue
        ad = ROOT / "runs" / seg / "code" / "assets"
        ad.mkdir(parents=True, exist_ok=True)
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            dst = ad / f"fig-{f}{ext}"
            if not dst.exists():
                import shutil
                shutil.copyfile(src, dst)
        staged.append(f"fig-{f}")
    return staged


def timing_total(seg: str) -> str:
    tp = ROOT / "audio" / f"timing_{seg}.json"
    if tp.exists():
        try:
            import json
            return f"{json.loads(tp.read_text(encoding='utf-8-sig'))['total']:.2f}s"
        except Exception:
            pass
    return "?"


def main() -> int:
    os.chdir(ROOT)
    ok, fail, skip = [], [], []
    for i, seg in enumerate(B1, 1):
        wd = ROOT / "runs" / seg
        topic = wd / f"topic-{seg}.md"
        final = wd / "out" / f"final_{seg}.mp4"
        if final.exists() and final.stat().st_size > 1_000_000:
            log(f"[{i}/10] {seg}: 已有成片，跳过")
            ok.append(seg)
            continue
        if not topic.exists():
            log(f"[{i}/10] {seg}: topic 缺失 → SKIP-TOPIC")
            skip.append(seg)
            continue
        staged = stage_assets(seg)
        log(f"[{i}/10] {seg}: 产线起跑（assets: {','.join(staged) or '无对证图'}）")
        t0 = time.time()
        r = subprocess.run(
            [PY, "-X", "utf8", "_run_produce.py", f"runs/{seg}",
             "--topic", f"runs/{seg}/topic-{seg}.md", "--model", "sol",
             "--effort", "high", "--profile", "profiles/cad.profile.yaml",
             "--title", seg],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(ROOT), timeout=5400)
        dt = (time.time() - t0) / 60
        if r.returncode == 0 and final.exists() and final.stat().st_size > 1_000_000:
            log(f"[{i}/10] {seg}: 成功 {final.stat().st_size:,}B 时长 {timing_total(seg)} 耗时 {dt:.0f}min")
            ok.append(seg)
        else:
            tail = (r.stdout or "").strip().splitlines()[-6:]
            log(f"[{i}/10] {seg}: 失败 rc={r.returncode} 耗时 {dt:.0f}min")
            for ln in tail:
                log("    " + ln[:150])
            if (r.stderr or "").strip():
                log("    ERR: " + r.stderr.strip()[-300:])
            fail.append(seg)
    log(f"B1 结束：成功 {len(ok)}／失败 {len(fail)}／缺 topic {len(skip)}")
    if fail:
        log("失败段：" + "、".join(fail))
    if skip:
        log("缺 topic：" + "、".join(skip))
    return 0 if not fail else 1


if __name__ == "__main__":
    sys.exit(main())
