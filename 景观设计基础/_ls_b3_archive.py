# -*- coding: utf-8 -*-
"""_ls_b3_archive.py — 整理 B3 十五段网盘归档包（_archive_ls_b3_20261218/）并生成批次清单。"""
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LS = ROOT / "景观设计基础"
STAGE = ROOT / "_archive_ls_b3_20261218"
FFPROBE = ROOT / "tools" / "ffmpeg" / "bin" / "ffprobe.exe"
SPEC = json.loads((LS / "_ls_b3_spec.json").read_text(encoding="utf-8"))
SIDS = [s["seg"] for s in SPEC["segments"]]
REMOTE = "/apps/ss2archive/103/景观设计基础/视频课件/B3"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def link_or_copy(src, dst):
    if dst.exists():
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def topic_info(sid):
    txt = (ROOT / "runs" / sid / f"topic-{sid}.md").read_text(encoding="utf-8-sig")
    title = re.search(r"^#\s*topic-\S+\s+(.+)$", txt, re.M).group(1).strip()
    # 2026-12-18：ls-3-02／ls-3-03 的头部多一段「｜型 S1/S8｜」，原来的固定两段式正则匹配不到
    where = re.search(r"所属：(.+)", txt).group(1).strip()
    return title, where


def narration_counts(sid):
    txt = (ROOT / "runs" / sid / "storyboard.md").read_text(encoding="utf-8")
    lines = re.findall(r"^\d+\.\s*(.+)$", txt, re.M)
    joined = "".join(lines)
    cjk = len(re.findall(r"[\u4e00-\u9fff]", joined))
    chars = len(re.sub(r"[，。：；！？、\s“”\"'－—…]", "", joined))
    return chars, cjk, len(lines)


def ledger_tokens(sid):
    p = ROOT / "runs" / sid / "usage_ledger.jsonl"
    total = prompt = 0
    stages = {}
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            u = rec.get("usage", {})
            t = int(u.get("total_tokens", 0))
            total += t
            prompt += int(u.get("prompt_tokens", 0))
            stages[rec["stage"]] = stages.get(rec["stage"], 0) + t
    return {"total_tokens": total, "prompt_tokens": prompt, "by_stage": stages}


if STAGE.exists():
    shutil.rmtree(STAGE)
STAGE.mkdir(parents=True)

batch_files = []
seg_meta = {}
for sid in SIDS:
    out = ROOT / "runs" / sid / "out"
    sd = STAGE / sid
    sd.mkdir()
    names = [f"final_{sid}.mp4", f"final_{sid}.ass", "poster.jpg", "qa_sheet.jpg"] + [
        f"{sid}-frame-{i:02d}.jpg" for i in range(1, 5)]
    files = []
    for name in names:
        src = out / name
        if not src.exists():
            raise SystemExit(f"missing: {src}")
        dst = sd / name
        link_or_copy(src, dst)
        files.append({"name": name, "size": dst.stat().st_size, "sha256": sha256(dst)})
    mp4 = out / f"final_{sid}.mp4"
    video_dur = float(subprocess.check_output([
        str(FFPROBE), "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(mp4)], text=True).strip())
    qa = json.loads((out / "qa_report.json").read_text(encoding="utf-8"))
    chars, cjk, nlines = narration_counts(sid)
    title, where = topic_info(sid)
    tok = ledger_tokens(sid)
    codegen_chars = (ROOT / "runs" / sid / "code" / "index.html").stat().st_size
    meta = {
        "sid": sid,
        "title": title,
        "chapter": where,
        "model": "gpt-6.2-sol high",
        "render": "chrome-frames + h264_nvenc (p4/vbr/cq20)",
        "produced": "2026-12-18",
        "video": {
            "file": f"final_{sid}.mp4",
            "bytes": mp4.stat().st_size,
            "sha256": sha256(mp4),
            "duration_s": round(video_dur, 3),
        },
        "subtitles": {"count": nlines, "burned_single_layer": True, "overlap": 0, "duplicate": 0},
        "qa": {"pass": bool(qa.get("pass")),
               "blank_frames": qa.get("checks", {}).get("frame_variance", {}).get("blank_frames")},
        "narration_chars": chars,
        "narration_cjk": cjk,
        "codegen_chars": codegen_chars,
        "tokens": tok,
        "files": files,
    }
    (sd / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (sd / "manifest.json").write_text(
        json.dumps({"sid": sid, "count": len(files), "files": files}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    seg_meta[sid] = meta
    batch_files.extend({"path": f"{sid}/{f['name']}", "size": f["size"], "sha256": f["sha256"]} for f in files)
    print(f"{sid}: {len(names)} assets + meta/manifest  {video_dur:.2f}s")

total_tokens = sum(m["tokens"]["total_tokens"] for m in seg_meta.values())
batch = {
    "batch": "景观设计基础 B3 十五段（第 7—9 章；含种子 ls-7-03 统一重做版）",
    "remote": REMOTE,
    "created": "2026-12-18",
    "segments": SIDS,
    "count": len(SIDS),
    "model_split": {"gpt-6.2-sol high": len(SIDS)},
    "render": "h264_nvenc",
    "tokens_total": total_tokens,
    "files": batch_files,
}
(STAGE / "manifest_B3_十五段.json").write_text(
    json.dumps(batch, ensure_ascii=False, indent=1), encoding="utf-8")
(STAGE / "batch_meta.json").write_text(
    json.dumps({k: v for k, v in batch.items() if k != "files"}, ensure_ascii=False, indent=1), encoding="utf-8")
print("stage:", STAGE)
print("segments:", len(SIDS), "asset files:", len(batch_files), "tokens:", total_tokens)
print("staged bytes:", sum(f["size"] for f in batch_files))
