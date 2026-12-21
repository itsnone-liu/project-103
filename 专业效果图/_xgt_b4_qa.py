# -*- coding: utf-8 -*-
"""_xgt_b4_qa.py — B4 批 15 段（收官）成片后置 QA（final 落地后跑一次）。

用法：python -X utf8 专业效果图/_xgt_b4_qa.py

硬门（FAIL 任一即该段不过）：
  1. final mp4 存在且 >1MB；时长 280—330 s（且 |dur-timing.total| ≤ 2 s）
  2. NVENC 凭证：流 h264/High + 成片字节含 h264_nvenc 标识 + 无「回落 libx264」
  3. .ass：Dialogue 54 条；与 storyboard Narration 逐句一致；与 timing 对齐（≤0.05 s）
  4. 字幕带：PlayResY=1080 下 MarginV+Fontsize ≤ 150
  5. 禁语零命中

软报告：对证位窗口 head/mid/tail 抽帧 → out/qa_frames/（drawFigureCard 约定：
(起始句号, 时长)→timing 换算成秒；figure: 约定直接是秒）；
usage_ledger 汇总（token 台账数据源）。汇总写 专业效果图/_xgt_b4_qa.json + 每段 out/b4_qa.json。
"""
from __future__ import annotations
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FFPROBE = ROOT / "tools" / "ffmpeg" / "bin" / "ffprobe.exe"
FFMPEG = ROOT / "tools" / "ffmpeg" / "bin" / "ffmpeg.exe"
SPEC = ROOT / "专业效果图" / "_xgt_b4_spec.json"
SEGS = [s["seg"] for s in json.loads(SPEC.read_text(encoding="utf-8"))["segments"]]
BAN = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围", "视觉冲击力",
       "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]
FIG_SPAN_RE = re.compile(r'figure\s*:\s*"(fig-\d\d-\d\d)"\s*,\s*start\s*:\s*([\d.]+)\s*,\s*end\s*:\s*([\d.]+)')
# 2026-12-20 xgt 实际约定：drawFigureCard('fig-NN-MM.png', …) 前置 const sN = SS(句号) + 0.3; const eN = sN + <dur>;
FIG_CARD_RE = re.compile(r"const (s\w+) = SS\((\d+)\) \+ ([\d.]+);\s*const e\w+ = \1 \+ ([\d.]+);[\s\S]{0,200}?drawFigureCard\('(fig-\d\d-\d\d)\.png'", re.S)


def _figure_spans(code_dir: Path, starts: list) -> dict:
    """读对证图实际出场窗口（秒），兼容 drawFigureCard（句号+时长）/figure（秒）两种约定。"""
    html = code_dir / "index.html"
    if not html.exists():
        return {}
    out = {}
    text = html.read_text(encoding="utf-8", errors="replace")
    for m in FIG_CARD_RE.finditer(text):
        idx, dur = int(m.group(2)), float(m.group(4))
        fa = starts[idx - 1] + 0.3
        out[m.group(5)] = (fa, fa + dur)
    for m in FIG_SPAN_RE.finditer(text):
        out[m.group(1)] = (float(m.group(2)), float(m.group(3)))
    return out


def _ffprobe_json(path: Path) -> dict:
    r = subprocess.run([str(FFPROBE), "-v", "error", "-print_format", "json",
                        "-show_format", "-show_streams", str(path)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return json.loads(r.stdout)


def _ass_parse(ass: Path) -> tuple[list, dict]:
    style, dialogues = {}, []
    for ln in ass.read_text(encoding="utf-8").splitlines():
        if ln.startswith("Style:"):
            parts = [p.strip() for p in ln[6:].split(",")]
            if len(parts) >= 23:
                style = {"Fontsize": int(parts[2]), "Alignment": int(parts[18]),
                         "MarginV": int(parts[21])}
        elif ln.startswith("Dialogue:"):
            parts = [p.strip() for p in ln[9:].split(",", 9)]
            if len(parts) == 10:
                dialogues.append({"start": parts[1], "end": parts[2], "text": parts[9]})
    return dialogues, style


def _ts2sec(ts: str) -> float:
    h, m, rest = ts.split(":")
    return int(h) * 3600 + int(m) * 60 + float(rest)


def _frame_extract(video: Path, t: float, out_png: Path) -> bool:
    r = subprocess.run([str(FFMPEG), "-y", "-loglevel", "error", "-ss", f"{t:.3f}",
                        "-i", str(video), "-frames:v", "1", str(out_png)],
                       capture_output=True, timeout=120)
    return r.returncode == 0 and out_png.exists() and out_png.stat().st_size > 5_000


def _narration_texts(wd: Path) -> list:
    texts, in_seg = [], False
    for ln in (wd / "storyboard.md").read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            in_seg = ln.strip().endswith("Narration")
            continue
        if in_seg:
            m = re.match(r"^\s*(\d+)\.\s+(.*)$", ln)
            if m:
                texts.append(m.group(2).strip())
    return texts


def qa_one(seg: str) -> dict:
    wd = ROOT / "runs" / seg
    timing = json.loads((ROOT / "audio" / f"timing_{seg}.json").read_text(encoding="utf-8"))
    checks, soft = {}, {}
    final = wd / "out" / f"final_{seg}.mp4"
    ass = wd / "out" / f"final_{seg}.ass"

    if not (final.exists() and final.stat().st_size > 1_000_000):
        return {"seg": seg, "pass": False, "fail": "final_missing_or_small"}
    fj = _ffprobe_json(final)
    vs = next((s for s in fj.get("streams", []) if s.get("codec_type") == "video"), {})
    dur = float(fj["format"]["duration"])
    checks["final"] = {"size": final.stat().st_size, "dur": round(dur, 2),
                        "timing_total": round(timing["total"], 2),
                        "pass": 280 <= dur <= 330 and abs(dur - timing["total"]) <= 2.0}

    # NVENC：批产/种子驱动 per-seg log + 成片字节标识
    log = ""
    for cand in [ROOT / f"_xgtb4_final_{seg}.log", ROOT / f"_xgt_final_{seg}.log"]:
        if cand.exists():
            log = cand.read_text(encoding="utf-8", errors="replace")
            break
    fallback = ("回落 libx264" in log) or ("+x264" in log)
    raw = final.read_bytes()
    nvenc_tag = b"h264_nvenc" in raw
    x264_sei = b"x264 - core" in raw
    checks["nvenc"] = {"codec": vs.get("codec_name"), "profile": vs.get("profile"),
                       "nvenc_tag": nvenc_tag, "x264_sei": x264_sei,
                       "fallback_log": fallback, "log_found": bool(log),
                       "pass": vs.get("codec_name") == "h264" and vs.get("profile") == "High"
                               and nvenc_tag and not x264_sei and not fallback}

    dialogues, style = _ass_parse(ass)
    narr = _narration_texts(wd)
    def _norm(s: str) -> str:
        return s.replace("\\N", "").replace("｜", "").replace(" ", "")
    texts_ok = len(dialogues) == len(narr) == 54 and all(
        _norm(d["text"])[:10] == _norm(narr[i])[:10] for i, d in enumerate(dialogues))
    tdiff = max((abs(_ts2sec(d["start"]) - timing["starts"][i]) for i, d in enumerate(dialogues)),
                default=99)
    checks["ass"] = {"dialogues": len(dialogues), "narration": len(narr),
                     "texts_match": texts_ok, "max_start_diff": round(tdiff, 3),
                     "pass": texts_ok and tdiff <= 0.05}

    fs, mv = style.get("Fontsize", 0), style.get("MarginV", 0)
    checks["sub_band"] = {"Fontsize": fs, "MarginV": mv, "pass": (fs + mv) <= 150}

    joined = " ".join(d["text"].replace("\\N", " ") for d in dialogues)
    hits = [b for b in BAN if b in joined]
    checks["ban"] = {"hits": hits, "pass": not hits}

    # 软：对证位抽帧（figure 实际出场窗口 头/中/尾）
    frames = wd / "out" / "qa_frames"
    frames.mkdir(parents=True, exist_ok=True)
    spans = _figure_spans(wd / "code", timing["starts"])
    ev = {}
    for fig, (fa, fb) in spans.items():
        got = []
        for tag, t in (("head", fa + 1.2), ("mid", (fa + fb) / 2), ("tail", fb - 1.2)):
            png = frames / f"{fig}_{tag}{t:.1f}s.png"
            if _frame_extract(final, t, png):
                got.append(png.name)
        ev[fig] = {"span": [round(fa, 2), round(fb, 2)], "frames": got,
                   "extracted": len(got) == 3}
    soft["evidence"] = ev

    ledger = wd / "usage_ledger.jsonl"
    usage = []
    if ledger.exists():
        for ln in ledger.read_text(encoding="utf-8").splitlines():
            try:
                rec = json.loads(ln)
                u = rec.get("usage", {})
                usage.append({"stage": rec.get("stage"), "prompt": u.get("prompt_tokens"),
                              "completion": u.get("completion_tokens"),
                              "total": u.get("total_tokens")})
            except Exception:
                pass
    soft["usage"] = usage

    report = {"seg": seg, "pass": all(c["pass"] for c in checks.values()),
              "dur": round(dur, 2), "bytes": final.stat().st_size,
              "checks": checks, "soft": soft}
    (wd / "out" / "b4_qa.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return report


def main() -> int:
    reports = [qa_one(seg) for seg in SEGS]
    ok = sum(1 for r in reports if r["pass"])
    durs = [r["dur"] for r in reports if r.get("dur")]
    total_bytes = sum(r.get("bytes", 0) for r in reports)
    stage_sum = {}
    for r in reports:
        for u in r.get("soft", {}).get("usage", []):
            st = u.get("stage") or "?"
            a = stage_sum.setdefault(st, {"prompt": 0, "completion": 0, "total": 0})
            a["prompt"] += u.get("prompt") or 0
            a["completion"] += u.get("completion") or 0
            a["total"] += u.get("total") or 0
    summary = {"batch": "B4", "ok": ok, "n": len(SEGS),
               "fail": [r["seg"] for r in reports if not r["pass"]],
               "durs": durs, "dur_min": round(min(durs), 2) if durs else None,
               "dur_max": round(max(durs), 2) if durs else None,
               "dur_total": round(sum(durs), 2) if durs else None,
               "total_mb": round(total_bytes / 1e6, 1),
               "token_by_stage": stage_sum,
               "token_total": sum(v["total"] for v in stage_sum.values()),
               "segments": [{k: r.get(k) for k in ("seg", "pass", "dur", "bytes")}
                            for r in reports]}
    (ROOT / "专业效果图" / "_xgt_b4_qa.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"QA {ok}/{len(SEGS)} pass; fail={summary['fail']}")
    for k, v in stage_sum.items():
        print(f"  {k}: {v['total']:,} (p{v['prompt']:,}/c{v['completion']:,})")
    print(f"  TOTAL: {summary['token_total']:,}")
    print(f"  dur {summary['dur_min']}—{summary['dur_max']} s total {summary['dur_total']} s; {summary['total_mb']} MB")
    return 0 if ok == len(SEGS) else 1


if __name__ == "__main__":
    raise SystemExit(main())



