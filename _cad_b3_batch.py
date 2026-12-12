# -*- coding: utf-8 -*-
"""_cad_b3_batch.py — CAD 视频课件 B3 批产（15 段：cad-3-01/03..06＋cad-4-01..05＋cad-5-01..05）
（cad-3-02 为已过审种子，已在 runs/ 归档，本批不重产。）
产线口径（B1 十段实测沿用）：
  - P103_RATE_BASE=-8（龙小淳 0.92）
  - P103_MAX_TOKENS=131072（sol 高推理 reasoning 计入 completion）
  - 对证位图预置 runs/<seg>/code/assets/（fig 名＋.png/.jpg/.jpeg/.webp 四别名）
  - duration 契约已加严：production-contract.md「逐字等于 total」——codegen 违约会走 repair 轮
断点续跑：final mp4 存在即跳过；topic 缺失记 SKIP-TOPIC（不阻塞后续段）。
日志：_labs/logs/cad_b2_batch.log（重定向承担落盘）。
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

B2 = ["cad-6-01", "cad-6-02", "cad-6-03", "cad-6-04", "cad-6-05",
      "cad-7-01", "cad-7-02", "cad-7-03", "cad-7-04", "cad-7-05",
      "cad-8-01", "cad-8-02", "cad-8-03", "cad-8-04", "cad-8-05"]

os.environ["P103_RATE_BASE"] = "-8"
os.environ["P103_MAX_TOKENS"] = "131072"


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def stage_assets(seg: str) -> list:
    """从 topic 提对证位 fig 并预置四别名到 code/assets/；返回预置清单。"""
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


def purge_stale_audio(seg: str):
    """storyboard 修剪后 timing 会过期：storyboard 比 timing 新则清音频缓存，强制重跑 TTS。"""
    sb = ROOT / "runs" / seg / "storyboard.md"
    tp = ROOT / "audio" / f"timing_{seg}.json"
    if not (sb.exists() and tp.exists()):
        return False
    if sb.stat().st_mtime <= tp.stat().st_mtime:
        return False
    removed = []
    for f in (tp, ROOT / "audio" / f"scene_{seg}.json", ROOT / "audio" / f"narration_{seg}.wav"):
        if f.exists():
            f.unlink()
            removed.append(f.name)
    vd = ROOT / "audio" / "voice" / seg
    if vd.exists():
        import shutil
        shutil.rmtree(vd, ignore_errors=True)
        removed.append("voice/" + seg)
    log(f"  !! 旧 timing 过期（storyboard 更新）→ 清 {', '.join(removed)}")
    return True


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
    segs = sys.argv[1:] or B2
    n = len(segs)
    for i, seg in enumerate(segs, 1):
        wd = ROOT / "runs" / seg
        topic = wd / f"topic-{seg}.md"
        final = wd / "out" / f"final_{seg}.mp4"
        if final.exists() and final.stat().st_size > 1_000_000:
            log(f"[{i}/{n}] {seg}: 已有成片，跳过")
            ok.append(seg)
            continue
        if not topic.exists():
            log(f"[{i}/{n}] {seg}: topic 缺失 → SKIP-TOPIC")
            skip.append(seg)
            continue
        purge_stale_audio(seg)
        staged = stage_assets(seg)
        log(f"[{i}/{n}] {seg}: 产线起跑（assets: {','.join(staged) or '无对证图'}）")
        ok_seg = False
        for attempt in range(1, 4):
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
                log(f"[{i}/{n}] {seg}: 成功 {final.stat().st_size:,}B 时长 {timing_total(seg)} 耗时 {dt:.0f}min")
                ok.append(seg)
                ok_seg = True
                break
            tail = (r.stdout or "").strip().splitlines()[-6:]
            log(f"[{i}/{n}] {seg}: 第 {attempt}/3 次失败 rc={r.returncode} 耗时 {dt:.0f}min")
            for ln in tail:
                log("    " + ln[:150])
            if (r.stderr or "").strip():
                log("    ERR: " + r.stderr.strip()[-300:])
            if attempt < 3:
                log(f"    {seg}: 等 360s 后重试（上游 503/瞬时故障）")
                time.sleep(360)
        if not ok_seg:
            fail.append(seg)
    log(f"B3 结束：成功 {len(ok)}／失败 {len(fail)}／缺 topic {len(skip)}")
    if fail:
        log("失败段：" + "、".join(fail))
    if skip:
        log("缺 topic：" + "、".join(skip))
    return 0 if not fail else 1


if __name__ == "__main__":
    sys.exit(main())
