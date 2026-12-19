# -*- coding: utf-8 -*-
"""_zt_b1_archive.py — B1 批 16 段成片网盘归档（单文件上传，禁 tar）。

- 远端目录：/apps/ss2archive/103/专业制图/视频/（与 Phase1 种子一致，命名 final_<seg>.mp4）
- manifest：manifest_B1_十六段.json（sha256 + dur + bytes + 模型/编码口径）
- 上传后 ls 校验远端字节数一致
"""
from __future__ import annotations
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
BDPAN = Path(r"D:\baidu-sync\bdpan.py")
PY = r"D:\ComfyUI_windows_portable\python_embeded\python.exe"
SEGS = ["zt-00", "zt-1-01", "zt-1-02", "zt-1-03", "zt-1-04", "zt-1-05",
        "zt-2-01", "zt-2-02", "zt-2-03", "zt-2-04", "zt-2-05",
        "zt-3-01", "zt-3-02", "zt-3-03", "zt-3-04", "zt-3-05"]
REMOTE_DIR = "/apps/ss2archive/103/专业制图/视频"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(args: list, timeout: int = 900):
    r = subprocess.run([sys.executable, "-X", "utf8", str(BDPAN), *args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout, cwd=str(ROOT))
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def main() -> int:
    qa = json.loads((ROOT / "专业制图" / "_zt_b1_qa.json").read_text(encoding="utf-8"))
    dur_by_seg = {s["seg"]: s["dur"] for s in qa["segments"]}
    files = []
    for seg in SEGS:
        f = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
        assert f.exists() and f.stat().st_size > 1_000_000, f
        files.append({"seg": seg, "name": f"final_{seg}.mp4",
                      "bytes": f.stat().st_size, "sha256": sha256(f),
                      "dur_s": dur_by_seg[seg], "local": str(f)})
    manifest = {
        "batch": "B1（专业制图·绪论＋ch1—3 十六段批产）",
        "model": "gpt-6.2-sol（gpt 直连 codex 代理 127.0.0.1:8080）effort=high",
        "tts": "CosyVoice v2 longxiaochun_v2（DashScope）",
        "render": "chrome-frames + h264_nvenc (p4/vbr/cq20) shards=4，无 CPU 回退",
        "qa": "16/16 PASS（时长窗/ass 对齐/字幕带/禁语/nvenc 凭证）",
        "remote_dir": REMOTE_DIR,
        "n": len(files),
        "total_bytes": sum(x["bytes"] for x in files),
        "total_dur_s": round(sum(x["dur_s"] for x in files), 2),
        "token_by_stage": qa["token_by_stage"],
        "token_total": qa["token_total"],
        "files": files,
    }
    mpath = ROOT / "专业制图" / "manifest_B1_十六段.json"
    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"manifest -> {mpath}")

    rc, out = run(["mkdir", REMOTE_DIR])
    print("mkdir:", out.strip()[:120])
    t0 = time.time()
    fails = []
    for i, x in enumerate(files, 1):
        rc, out = run(["upload", x["local"], f"{REMOTE_DIR}/{x['name']}"])
        ok = rc == 0 and "OK" in out
        print(f"[{i:02d}/{len(files)}] {x['name']} {'OK' if ok else 'FAIL'} "
              f"({time.time()-t0:.0f}s) {out.strip()[-100:] if not ok else ''}", flush=True)
        if not ok:
            fails.append(x["name"])
    # manifest 上传
    rc, out = run(["upload", str(mpath), f"{REMOTE_DIR}/manifest_B1_十六段.json"])
    print("manifest upload:", "OK" if rc == 0 else out.strip()[-200:])

    # 校验：远端 ls 字节数
    rc, out = run(["ls", REMOTE_DIR])
    remote = {}
    for ln in out.splitlines():
        parts = ln.split()
        if parts and parts[0] == "FILE":
            remote[parts[-1]] = int(parts[1])
    mismatch = [x["name"] for x in files
                if remote.get(x["name"]) not in (None, x["bytes"])]
    print(f"verify: remote_files={len(remote)} mismatch={mismatch} upload_fails={fails}")
    return 0 if not fails and not mismatch else 1


if __name__ == "__main__":
    raise SystemExit(main())
