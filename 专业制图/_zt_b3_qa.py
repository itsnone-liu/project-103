# -*- coding: utf-8 -*-
"""_zt_b3_qa.py — B3 批 14 段成片后置 QA（final 落地后跑一次）。

用法：python -X utf8 专业制图/_zt_b3_qa.py

硬门（FAIL 任一即该段不过）：
  1. final mp4 存在且 >1MB；时长 280—330 s（且 |dur-timing.total| ≤ 2 s）
  2. NVENC 凭证：流 h264/High + 成片字节含 h264_nvenc 标识 + 无「回落 libx264」
  3. .ass：Dialogue 54 条；与 storyboard Narration 逐句一致；与 timing 对齐（≤0.05 s）
  4. 字幕带：PlayResY=1080 下 MarginV+Fontsize ≤ 150
  5. 禁语零命中

软报告：对证位窗口中点抽帧（按 code/index.html 实际 figure span）→ out/qa_frames/；
usage_ledger 汇总（token 台账数据源）。汇总写 _zt_b3_qa.json + 每段 out/b3_qa.json。
"""
from __future__ import annotations
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FFPROBE = ROOT / "tools" / "ffmpeg" / "bin" / "ffprobe.exe"
FFMPEG = ROOT / "tools" / "ffmpeg" / "bin" / "ffmpeg.exe"
SPEC = ROOT / "专业制图" / "_zt_b3_spec.json"
SEGS = [s["seg"] for s in json.loads(SPEC.read_text(encoding="utf-8"))["segments"]]
BAN = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围", "视觉冲击力",
       "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]
FIG_SPAN_RES = [
    re.compile(r'file\s*:\s*"(fig-\d\d-\d\d)\.png"\s*,\s*in\s*:\s*([\d.]+)\s*,\s*out\s*:\s*([\d.]+)'),
    re.compile(r'figure\s*:\s*"(fig-\d\d-\d\d)"\s*,\s*start\s*:\s*([\d.]+)\s*,\s*end\s*:\s*([\d.]+)'),
]


def _topic_spans(wd: Path, timing: dict) -> dict:
    """兜底：从 topic 的「对证位」表读「第 N—M 句」→ 秒区间。

    有些段落的 index.html 用句号闸门（n===20 / s===16）而不给显式时长窗口。
    对证位表是权威口径：出现句 N—M → starts[N-1] 到 ends[M-1]。
    """
    seg = wd.name
    topic = wd / f"topic-{seg}.md"
    if not topic.exists():
        return {}
    starts = timing.get("starts") or []
    ends = timing.get("ends") or []
    out = {}
    for ln in topic.read_text(encoding="utf-8").splitlines():
        if not ln.startswith("|"):
            continue
        mfig = re.search(r"(fig-\d\d-\d\d)", ln)
        msen = re.search(r"第\s*(\d+)\s*[—\-–~]\s*(\d+)\s*句", ln)
        if mfig and msen and mfig.group(1) not in out:
            a, b = int(msen.group(1)), int(msen.group(2))
            if 1 <= a <= len(ends) and 1 <= b <= len(ends):
                out[mfig.group(1)] = (float(starts[a - 1]), float(ends[b - 1]))
    return out


def _figure_spans(code_dir: Path, timing: dict) -> dict:
    """从 generated index.html 取每张对证图的实际出场窗口。

    三种写法（B1/B2 代码生成器都有出现）：
      1. file:"fig-xx-yy.png", in:124.9, out:134.9          （数字直给）
      2. figure:{file:"assets/fig-xx-yy.png", start:evidenceStart, end:evidenceEnd}
         其中 const evidenceStart = at(15), evidenceEnd = evidenceStart + 10
      3. y:{file:"fig-06-06.png", tag:…, first:12, last:18, span:10}
         句号 → 秒：at(12) 起，span 秒
    """
    html = code_dir / "index.html"
    if not html.exists():
        return {}
    txt = html.read_text(encoding="utf-8", errors="replace")
    starts = timing.get("starts") or []
    out = {}

    def _at(n: int) -> float:
        return float(starts[n - 1]) if 0 < n <= len(starts) else None

    # 标识符 → 秒（const X = at(N); const Y = X + L）
    ident = {}
    for m in re.finditer(r'\b(\w+)\s*=\s*at\((\d+)\)', txt):
        t = _at(int(m.group(2)))
        if t is not None:
            ident[m.group(1)] = t
    for m in re.finditer(r'\b(\w+)\s*=\s*(\w+)\s*\+\s*([\d.]+)', txt):
        if m.group(2) in ident:
            ident[m.group(1)] = ident[m.group(2)] + float(m.group(3))

    def _val(tok: str):
        tok = tok.strip()
        if re.fullmatch(r"[\d.]+", tok):
            return float(tok)
        return ident.get(tok)

    # 数字直给 / 标识符直给
    for m in re.finditer(r'file\s*:\s*"[^"]*?(fig-\d\d-\d\d)\.png"\s*,\s*(?:in|start)\s*:\s*([\w.]+)\s*,\s*(?:out|end)\s*:\s*([\w.]+)', txt):
        a, b = _val(m.group(2)), _val(m.group(3))
        if a is not None and b is not None and b > a:
            out.setdefault(m.group(1), (a, b))

    # files 数组（files[0] → 文件名）
    files_arr = []
    mfiles = re.search(r'(?:const\s+)?files\s*=\s*(?:Object\.freeze\()?\[([^\]]*)\]', txt)
    if mfiles:
        files_arr = re.findall(r'"(fig-\d\d-\d\d)\.png"', mfiles.group(1))

    def _idx_fig(tok: str):
        m = re.search(r'files\[(\d+)\]', tok)
        if m and int(m.group(1)) < len(files_arr):
            return files_arr[int(m.group(1))]
        m = re.search(r'(fig-\d\d-\d\d)', tok)
        return m.group(1) if m else None

    # ev = {file:files[i], from:at(N), to:at(N)+L}
    for m in re.finditer(r'file\s*:\s*([^,}]+?)\s*,\s*from\s*:\s*(?:at|start)\((\d+)[^)]*\)\s*,\s*to\s*:\s*(?:at|start)\(\2[^)]*\)\s*\+\s*([\d.]+)', txt):
        fig = _idx_fig(m.group(1))
        a = _at(int(m.group(2)))
        if fig and a is not None:
            out.setdefault(fig, (a, a + float(m.group(3))))

    # if(t>=at(N)&&t<at(N)+L){evidence(idx…}
    for m in re.finditer(r't\s*>=\s*at\((\d+)[^)]*\)\s*&&\s*t\s*<\s*at\(\1[^)]*\)\s*\+\s*([\d.]+)\s*\)\s*\{\s*evidence\((\d+)', txt):
        idx = int(m.group(3))
        a = _at(int(m.group(1)))
        if idx < len(files_arr) and a is not None:
            out.setdefault(files_arr[idx], (a, a + float(m.group(2))))

    # first/last/span 句号写法
    for m in re.finditer(r'file\s*:\s*"[^"]*?(fig-\d\d-\d\d)\.png"[^{}]*?first\s*:\s*(\d+)\s*,\s*last\s*:\s*(\d+)(?:[^{}]*?span\s*:\s*([\d.]+))?', txt):
        if m.group(1) in out:
            continue
        a = _at(int(m.group(2)))
        span = float(m.group(4)) if m.group(4) else 10.0
        if a is not None:
            out[m.group(1)] = (a, a + span)

    # 兜底：file 名无窗口 → 不给帧
    for rx in FIG_SPAN_RES:
        for m in rx.finditer(txt):
            a, b = float(m.group(2)), float(m.group(3))
            if b > a:
                out.setdefault(m.group(1), (a, b))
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

    # NVENC：mux 日志（批产驱动 per-seg log）+ 成片字节标识
    log = ""
    for cand in [ROOT / f"_ztb3_final_{seg}.log", ROOT / f"_zt_final_{seg}.log"]:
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
    spans = _figure_spans(wd / "code", timing)
    for fig, sp in _topic_spans(wd, timing).items():
        spans.setdefault(fig, sp)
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
    (wd / "out" / "b3_qa.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return report


def main() -> int:
    reports = [qa_one(seg) for seg in SEGS]
    ok = sum(1 for r in reports if r["pass"])
    durs = [r["dur"] for r in reports if r.get("dur")]
    total_bytes = sum(r.get("bytes", 0) for r in reports)
    # 按阶段 token 汇总
    stage_sum = {}
    for r in reports:
        for u in r.get("soft", {}).get("usage", []):
            st = u.get("stage") or "?"
            a = stage_sum.setdefault(st, {"prompt": 0, "completion": 0, "total": 0})
            a["prompt"] += u.get("prompt") or 0
            a["completion"] += u.get("completion") or 0
            a["total"] += u.get("total") or 0
    summary = {"batch": "B3", "ok": ok, "n": len(SEGS),
               "fail": [r["seg"] for r in reports if not r["pass"]],
               "durs": durs, "dur_min": round(min(durs), 2) if durs else None,
               "dur_max": round(max(durs), 2) if durs else None,
               "dur_total": round(sum(durs), 2) if durs else None,
               "total_mb": round(total_bytes / 1e6, 1),
               "token_by_stage": stage_sum,
               "token_total": sum(v["total"] for v in stage_sum.values()),
               "segments": [{k: r.get(k) for k in ("seg", "pass", "dur", "bytes")}
                            for r in reports]}
    (ROOT / "专业制图" / "_zt_b3_qa.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"QA {ok}/{len(SEGS)} pass; fail={summary['fail']}")
    for k, v in stage_sum.items():
        print(f"  {k}: {v['total']:,} (p{v['prompt']:,}/c{v['completion']:,})")
    print(f"  TOTAL: {summary['token_total']:,}")
    print(f"  dur {summary['dur_min']}—{summary['dur_max']} s total {summary['dur_total']} s; {summary['total_mb']} MB")
    return 0 if ok == len(SEGS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
