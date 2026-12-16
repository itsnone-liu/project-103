"""web2d.py — WEB_2D 适配器：puppeteer-core 帧捕获（web2d_capture.mjs）+ ffmpeg 编码。"""
from __future__ import annotations
import json, os, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
NODE_MODULES = ROOT / "pipeline" / "node_modules"          # junction → case-c/luna（puppeteer-core）
# ffmpeg 解析链（同 audio.py，2026-10-16）：tools 完整版优先 → 旧 remotion compositor 兜底
FFMPEG = ROOT / "tools" / "ffmpeg" / "bin" / "ffmpeg.exe"
if not FFMPEG.exists():
    FFMPEG = ROOT / "runs" / "architecture-smoke" / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffmpeg.exe"

# 2026-10-17 渲染分片并行（批2 工序升级，用户批准"渲染并行可以定下来"）：
# P103_RENDER_SHARDS=N 时起 N 个 capture 进程各渲一片（纯渲染层提速，不影响设计/代码）。
# 默认 1 = 旧单进程行为，零风险回退。
RENDER_SHARDS = max(1, int(os.environ.get("P103_RENDER_SHARDS", "1")))

# 2026-12-17 编码改 GPU 硬件编码（用户要求）：原来 libx264 软编码跑 CPU，本机有 GTX 1660 SUPER 闲置。
# 默认 h264_nvenc（NVENC）；P103_VENC=cpu 可整段回退 libx264；nvenc 编码失败自动回落 libx264 并在 meta 留痕。
VENC = os.environ.get("P103_VENC", "nvenc").strip().lower()
NVENC_ARGS = ["-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "20",
              "-b:v", "0", "-pix_fmt", "yuv420p"]
X264_ARGS = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p"]


def _encode_frames(frames: Path, video: Path) -> tuple[object, str]:
    """帧序列 → mp4。默认 GPU(NVENC)，失败回落 CPU(libx264)；返回 (CompletedProcess, 实际编码器)。"""
    base = [str(FFMPEG), "-y", "-loglevel", "error", "-framerate", "24",
            "-i", str(frames / "f%05d.jpg")]
    tail = ["-movflags", "+faststart", str(video)]
    args, name = (X264_ARGS, "libx264") if VENC == "cpu" else (NVENC_ARGS, "h264_nvenc")
    enc = subprocess.run(base + args + tail, capture_output=True, timeout=1800)
    if enc.returncode != 0 and name == "h264_nvenc":
        print("web2d: nvenc 编码失败，回落 libx264:", (enc.stderr or b"")[-200:], flush=True)
        enc = subprocess.run(base + X264_ARGS + tail, capture_output=True, timeout=1800)
        name = "libx264"
    return enc, name


def render(workdir: Path, timing: dict, *, html: Path | None = None) -> dict:
    html = html or workdir / "code" / "index.html"
    if not html.exists():
        return {"ok": False, "errors": [{"kind": "env", "message": f"缺少 {html}"}]}
    frames = workdir / "out" / "frames"
    err_path = workdir / "out" / "capture_errors.json"
    _decode = lambda b: (b or b"").decode("utf-8", errors="replace")

    cap = Path(__file__).parent / "web2d_capture.mjs"
    if RENDER_SHARDS > 1:
        # 并发分片：各进程只渲自己的帧区间，错误写 capture_errors.shardK.json，此处汇总合并。
        # 页面加载/ready 等待（KP-012）每片各走一遍——确定性渲染保证跨片帧一致。
        procs = []
        for old in frames.parent.glob("capture_errors.shard*.json"):
            old.unlink()  # 清理上轮残留，避免陈旧错误混入合并
        import shutil
        shutil.rmtree(frames, ignore_errors=True)  # 分片模式清场责任在驱动方（capture 各片不做 rmSync 防互删）
        for k in range(1, RENDER_SHARDS + 1):
            procs.append(subprocess.Popen(
                ["node", str(cap), f"--html={html}", f"--out={frames}",
                 f"--duration={timing['total']}", f"--shard={k}/{RENDER_SHARDS}"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(ROOT)))
        outs = [p.communicate(timeout=1800) for p in procs]
        merged: list = []
        fail_msg = ""
        for p, (o, e) in zip(procs, outs):
            if p.returncode != 0:
                fail_msg += _decode(e)[-300:]
        for k in range(1, RENDER_SHARDS + 1):
            sp = frames.parent / f"capture_errors.shard{k}.json"
            if sp.exists():
                merged += json.loads(sp.read_text(encoding="utf-8"))
                sp.unlink()
        err_path.write_text(json.dumps(merged, ensure_ascii=False, indent=1), encoding="utf-8")
        if fail_msg or merged:
            return {"ok": False, "errors": merged or [{"kind": "render", "message": fail_msg[-500:]}]}
    else:
        r = subprocess.run(["node", str(cap),
                            f"--html={html}", f"--out={frames}", f"--duration={timing['total']}"],
                           capture_output=True, timeout=1800, cwd=str(ROOT))
        # 2026-10-17: node stderr 可能含非 UTF-8/GBK 字节（console 打印二进制/图片数据），
        # text=True 会让 reader 线程在 GBK 下 UnicodeDecodeError → stderr=None → 下游 NoneType 崩。
        # 改为 bytes 捕获 + utf-8 replace 解码，None 安全。
        r_out, r_err = _decode(r.stdout), _decode(r.stderr)
        page_errors = json.loads(err_path.read_text(encoding="utf-8")) if err_path.exists() else []
        if r.returncode != 0 or page_errors:                    # KP-003 双通道
            return {"ok": False, "errors": page_errors or [{"kind": "render", "message": r_err[-500:]}]}
    video = workdir / "out" / "video.mp4"
    enc, enc_name = _encode_frames(frames, video)
    if enc.returncode != 0:
        return {"ok": False, "errors": [{"kind": "render", "message": _decode(enc.stderr)[-500:]}]}
    return {"ok": True, "video": str(video),
            "meta": {"frames": len(list(frames.glob("f*.jpg"))), "venc": enc_name}}


def smoke(workdir: Path) -> dict:
    """环境探针 + 10 帧冒烟：用内置 fixture 页验证捕获链本身健康。"""
    fx = Path(__file__).parent / "fixture_smoke.html"
    return render(workdir, {"total": 10 / 24}, html=fx)
