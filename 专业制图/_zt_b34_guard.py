# -*- coding: utf-8 -*-
"""_zt_b34_guard.py — B3/B4 额度护栏 + 自动续跑（sol 高推理 codegen → NVENC final）。

用法（独立进程，Start-Process 拉起，终端关掉也继续跑）：
  python -X utf8 专业制图/_zt_b34_guard.py --codegen-workers 4 --final-workers 2

探测口径（2026-12-20 实测 codex-proxy 8080，ChatGPT Plus 账号）：
  - 5 小时窗口用满时 /v1/chat/completions 直接回 401「Not authenticated. Please login first at /」，
    而 /auth/status 给出 authenticated=false、pool.rate_limited=1；
    /auth/accounts 里 quota.rate_limit.reset_at（epoch）= 窗口重置时刻。
  → guard 一律先读 /auth/status + /auth/accounts：
      authenticated=true        → 开跑一轮（env P1308_FAIL_FAST=1，撞额度立刻让路）
      pool.rate_limited>=1      → 等到 reset_at+30 s 再探（每 ≤5 min 复查一次防漂移）
      pool.total==0 / 无账号     → 真掉登录，退出码 4（需人工在 8080 登录）
      连不上代理                → 60 s 重探
  - 阶段顺序：B3 codegen → B4 codegen → B3 final → B4 final；完成段自动跳过。
  - 连续 max-attempts 轮无进度且非额度原因 → 标 stuck 退出码 6。
日志：专业制图/_b34_guard.log；状态：专业制图/_b34_guard_state.json。
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
D = ROOT / "专业制图"
PY = r"D:\ComfyUI_windows_portable\python_embeded\python.exe"
LOG = D / "_b34_guard.log"
STATE = D / "_b34_guard_state.json"
PROXY = "http://127.0.0.1:8080"

SEGS = {}
for tag, name in (("b3", "_zt_b3_spec.json"), ("b4", "_zt_b4_spec.json")):
    SEGS[tag] = [s["seg"] for s in json.loads((D / name).read_text(encoding="utf-8"))["segments"]]


def log(msg: str):
    line = f"[{time.strftime('%m-%d %H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def _get(path: str):
    with urllib.request.urlopen(PROXY + path, timeout=15) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def probe() -> tuple[str, dict]:
    """返回 (state, detail)：ok / quota / auth / busy / down。"""
    try:
        st = _get("/auth/status")
    except Exception as e:
        return "down", {"err": f"{type(e).__name__}: {e}"[:160]}
    pool = st.get("pool") or {}
    if st.get("authenticated"):
        return "ok", {"pool": pool}
    if (pool.get("rate_limited") or 0) >= 1:
        reset_at = None
        try:
            acc = _get("/auth/accounts").get("accounts") or []
            for a in acc:
                rl = ((a.get("quota") or {}).get("rate_limit") or {})
                if rl.get("limit_reached") and rl.get("reset_at"):
                    reset_at = max(reset_at or 0, int(rl["reset_at"]))
        except Exception:
            pass
        return "quota", {"pool": pool, "reset_at": reset_at}
    if (pool.get("total") or 0) == 0:
        return "auth", {"pool": pool}
    return "busy", {"pool": pool}


def done(seg: str, stage: str) -> bool:
    if stage == "tts":
        return (ROOT / "audio" / f"timing_{seg}.json").exists()
    wd = ROOT / "runs" / seg
    if stage == "codegen":
        return (wd / "code" / ".done").exists() and (wd / "decision.json").exists()
    mp4 = wd / "out" / f"final_{seg}.mp4"
    return mp4.exists() and mp4.stat().st_size > 1_000_000


def run_stage(tag: str, stage: str, workers: int) -> tuple[int, int]:
    before = sum(1 for s in SEGS[tag] if done(s, stage))
    env = dict(os.environ)
    env.update(P1308_FAIL_FAST="1", PYTHONUTF8="1", PYTHONIOENCODING="utf-8",
               PYTHONUNBUFFERED="1", P103_MAX_TOKENS="131072")
    if stage in ("codegen", "final"):
        env["P103_FORCE_WEB2D"] = "1"
    if stage == "final":
        env["P103_VENC"] = "nvenc"
        env.setdefault("P103_RENDER_SHARDS", "4")
    cmd = [PY, "-X", "utf8", str(D / f"_zt_{tag}_run.py"), "--stage", stage, "--workers", str(workers)]
    log(f"RUN  {tag} {stage} workers={workers}（已完成 {before}/{len(SEGS[tag])}）")
    with subprocess.Popen(cmd, cwd=str(ROOT), env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") as p:
        for line in p.stdout:
            line = line.rstrip()
            if line:
                log(f"  {tag}| {line}")
    after = sum(1 for s in SEGS[tag] if done(s, stage))
    log(f"RUN  {tag} {stage} exit={p.returncode} 进度 {before}→{after}/{len(SEGS[tag])}")
    return p.returncode, after - before


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--codegen-workers", type=int, default=4)
    ap.add_argument("--final-workers", type=int, default=2)
    ap.add_argument("--max-hours", type=float, default=12.0)
    ap.add_argument("--max-attempts", type=int, default=4)
    a = ap.parse_args()

    plan = [("b3", "codegen"), ("b4", "codegen"), ("b3", "final"), ("b4", "final")]
    t0 = time.time()
    log(f"GUARD start codegen_w={a.codegen_workers} final_w={a.final_workers}")
    stall = 0
    while True:
        try:
            st = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
        except Exception:
            st = {}
        st.update(last_tick=time.strftime("%Y-%m-%dT%H:%M:%S"),
                  plan=[f"{t}:{s}" for t, s in plan],
                  remaining={f"{t}:{s}": [x for x in SEGS[t] if not done(x, s)] for t, s in plan})
        STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")

        todo = [(t, s) for t, s in plan if any(not done(x, s) for x in SEGS[t])]
        if not todo:
            log("GUARD 全部阶段完成（B3/B4 codegen+final）")
            return 0
        if (time.time() - t0) / 3600 > a.max_hours:
            log(f"GUARD 超时 {a.max_hours}h；未完：{[f'{t}:{s}' for t, s in todo]}")
            return 7

        state, detail = probe()
        if state == "quota":
            ra = detail.get("reset_at")
            wait_s = 60
            if ra:
                wait_s = max(20, min(300, ra + 30 - time.time()))
            log(f"QUOTA 5h 窗口用满 → {time.strftime('%H:%M:%S', time.localtime(ra)) if ra else '?'}"
                f" 重置；睡 {wait_s:.0f}s 再探（剩余 {[f'{t}:{s}' for t, s in todo]}）")
            time.sleep(wait_s)
            continue
        if state == "busy":
            log(f"BUSY pool={detail.get('pool')} → 60 s 重探")
            time.sleep(60)
            continue
        if state == "auth":
            log(f"AUTH pool={detail.get('pool')} → 无账号/掉登录，需人工在 http://127.0.0.1:8080/ 登录（退出 4）")
            return 4
        if state == "down":
            log(f"DOWN 代理不可达 {detail.get('err')} → 60 s 重探")
            time.sleep(60)
            continue

        tag, stage = todo[0]
        workers = a.codegen_workers if stage == "codegen" else a.final_workers
        rc, gained = run_stage(tag, stage, workers)
        if gained > 0:
            stall = 0
        else:
            stall += 1
            if stall >= a.max_attempts:
                log(f"GUARD stuck：{tag}:{stage} 连续 {stall} 轮无进度（rc={rc}）→ 退出 6")
                return 6
            log(f"本轮无进度（stall={stall}/{a.max_attempts}）→ 60 s 后重探")
            time.sleep(60)


if __name__ == "__main__":
    raise SystemExit(main())
