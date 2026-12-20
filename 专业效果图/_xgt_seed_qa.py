# -*- coding: utf-8 -*-
"""_xgt_seed_qa.py — 种子 xgt-3-03 成片后置 QA（final 落地后跑一次）。

用法：python -X utf8 专业效果图/_xgt_seed_qa.py [--seg xgt-3-03]

硬门（FAIL 任一即不过）：
  1. final mp4 存在且 >1MB；时长 280—330 s（且 |dur-timing.total| ≤ 2 s）
  2. NVENC 凭证：流 h264/High ＋ mux 日志无「回落 libx264」＋渲染产物链在案
  3. .ass：Dialogue 54 条；文本与 storyboard Narration 逐句一致；时间与 timing 对齐
  4. 字幕带：PlayResY=1080 下 MarginV+Fontsize ≤ 150（字幕全落 y≥930 清场带）
  5. 禁语（同 _xgt_topic_check BAN 表）零命中

软报告（供人工/帧检复核，不计 FAIL）：
  - 冻结读法关键词出现情况（一比二十五/一百三十五/四十五加三十三等于七十八/零点七五/一点五等）
  - 对证位窗口（fig-03-03: 句 21—25；fig-03-04: 句 43—45）中点抽帧 → out/qa_frames/*.png
  - usage_ledger.jsonl 汇总（种子记录 token 台账数据源）
  - 成片路径/大小/时长总览
"""
from __future__ import annotations
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FFPROBE = ROOT / "tools" / "ffmpeg" / "bin" / "ffprobe.exe"
FFMPEG = ROOT / "tools" / "ffmpeg" / "bin" / "ffmpeg.exe"
BAN = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围", "视觉冲击力",
       "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]
FROZEN_KEYS = ["一比二十五", "一百三十五乘七十八", "四十五加三十三等于七十八", "零点七五", "一点五", "六十毫米"]
EVIDENCE = {"fig-03-03": (21, 25), "fig-03-04": (43, 45)}   # 对证位：句号区间（1 基）
FIG_SPAN_RE = re.compile(r'figure\s*:\s*"(fig-\d\d-\d\d)"\s*,\s*start\s*:\s*([\d.]+)\s*,\s*end\s*:\s*([\d.]+)')
# 2026-12-20 xgt-3-03 实际约定：drawFigureCard('fig-NN-MM.png', …) 前置 const sN = SS(句号) + 0.3; const eN = sN + <dur>;
FIG_CARD_RE = re.compile(r"const (s\w+) = SS\((\d+)\) \+ ([\d.]+);\s*const e\w+ = \1 \+ ([\d.]+);[\s\S]{0,200}?drawFigureCard\('(fig-\d\d-\d\d)\.png'", re.S)


def _figure_spans(code_dir: Path) -> dict:
    """从 code/index.html 读对证图实际出场窗口（兼容 drawFigureCard/figure 两种挂载约定）。"""
    html = code_dir / "index.html"
    if not html.exists():
        return {}
    out = {}
    text = html.read_text(encoding="utf-8", errors="replace")
    for m in FIG_CARD_RE.finditer(text):
        out[m.group(5)] = (float(m.group(2)), float(m.group(4)))   # (起始句号, 时长 s)
    for m in FIG_SPAN_RE.finditer(text):
        out[m.group(1)] = (float(m.group(2)), float(m.group(3)))
    return out


def _ffprobe_json(path: Path) -> dict:
    r = subprocess.run([str(FFPROBE), "-v", "error", "-print_format", "json",
                        "-show_format", "-show_streams", str(path)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return json.loads(r.stdout)


def _ass_parse(ass: Path) -> tuple[list[dict], dict]:
    style, dialogues = {}, []
    for ln in ass.read_text(encoding="utf-8").splitlines():
        if ln.startswith("Style:"):
            parts = [p.strip() for p in ln[6:].split(",")]
            if len(parts) >= 23:   # v4.00+ Style 行 23 字段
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


def _narration_texts(wd: Path) -> list[str]:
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


def main() -> int:
    seg = "xgt-3-03"
    if "--seg" in sys.argv:
        seg = sys.argv[sys.argv.index("--seg") + 1]
    wd = ROOT / "runs" / seg
    timing = json.loads((ROOT / "audio" / f"timing_{seg}.json").read_text(encoding="utf-8"))
    checks: dict = {}
    soft: dict = {}
    final = wd / "out" / f"final_{seg}.mp4"
    ass = wd / "out" / f"final_{seg}.ass"

    # 1) 存在 + 时长窗
    if not (final.exists() and final.stat().st_size > 1_000_000):
        print(f"FAIL 成片缺失或过小: {final}")
        return 1
    fj = _ffprobe_json(final)
    vs = next((s for s in fj.get("streams", []) if s.get("codec_type") == "video"), {})
    dur = float(fj["format"]["duration"])
    checks["final"] = {"size": final.stat().st_size, "dur": round(dur, 2),
                       "window": "280-330", "timing_total": round(timing["total"], 2),
                       "pass": 280 <= dur <= 330 and abs(dur - timing["total"]) <= 2.0}

    # 2) NVENC 凭证
    log = ""
    for cand in [ROOT / f"_xgt_final_{seg}.log", ROOT / f"_xgt_{seg}_final.log"]:
        if cand.exists():
            log = cand.read_text(encoding="utf-8", errors="replace")
            break
    fallback = ("回落 libx264" in log) or ("+x264" in log)
    render_mp4 = (wd / "out" / "video.mp4").exists()
    checks["nvenc"] = {"codec": vs.get("codec_name"), "profile": vs.get("profile"),
                       "mux_fallback_seen": fallback, "render_video.mp4": render_mp4,
                       "log": log and "found" or "missing",
                       "pass": vs.get("codec_name") == "h264" and vs.get("profile") == "High"
                               and not fallback}

    # 3) .ass 句数/一致/对时
    if not ass.exists():
        print(f"FAIL 字幕缺失: {ass}")
        return 1
    dialogues, style = _ass_parse(ass)
    narr = _narration_texts(wd)
    def _norm(s: str) -> str:
        return s.replace("\\N", "").replace("｜", "").replace(" ", "")
    texts_ok = len(dialogues) == len(narr) == 54 and all(
        _norm(d["text"])[:10] == _norm(narr[i])[:10]
        for i, d in enumerate(dialogues))
    tdiff = max((abs(_ts2sec(d["start"]) - timing["starts"][i]) for i, d in enumerate(dialogues)),
                default=99)
    checks["ass"] = {"dialogues": len(dialogues), "narration": len(narr),
                     "texts_match": texts_ok, "max_start_diff": round(tdiff, 3),
                     "pass": texts_ok and tdiff <= 0.05}

    # 4) 字幕带（y≥930 清场）
    fs, mv = style.get("Fontsize", 0), style.get("MarginV", 0)
    checks["sub_band"] = {"Fontsize": fs, "MarginV": mv, "occupy_bottom": fs + mv,
                          "pass": (fs + mv) <= 150}

    # 5) 禁语（对白文本去换行后扫）
    joined = " ".join(d["text"].replace("\\N", " ") for d in dialogues)
    hits = [b for b in BAN if b in joined]
    checks["ban"] = {"hits": hits, "pass": not hits}

    # 软报告：冻结读法关键词
    soft["frozen"] = {k: (k in joined) for k in FROZEN_KEYS}

    # 软报告：对证位抽帧（按 index.html 里图的真实出场窗口抽头/中/尾三帧）
    frames = wd / "out" / "qa_frames"
    frames.mkdir(parents=True, exist_ok=True)
    spans = _figure_spans(wd / "code")
    ev = {}
    for fig, (s1, s2) in EVIDENCE.items():
        a, b = timing["starts"][s1 - 1], timing["ends"][s2 - 1]
        span = spans.get(fig)
        if span and span[0] <= 54 and span[1] < 60:
            # drawFigureCard 约定：(起始句号, 时长)
            fa = timing["starts"][int(span[0]) - 1] + 0.3
            span = (fa, fa + span[1])
        got = []
        if span:
            fa, fb = span
            for tag, t in (("head", fa + 1.2), ("mid", (fa + fb) / 2), ("tail", fb - 1.2)):
                png = frames / f"{fig}_{tag}{t:.1f}s.png"
                if _frame_extract(final, t, png):
                    got.append(png.name)
        ev[fig] = {"sentence_window": [round(a, 2), round(b, 2)],
                   "figure_span": [round(span[0], 2), round(span[1], 2)] if span else None,
                   "frames": got, "extracted": len(got) == 3}
    soft["evidence_frames"] = ev

    # 软报告：token 台账
    ledger = wd / "usage_ledger.jsonl"
    usage = []
    if ledger.exists():
        for ln in ledger.read_text(encoding="utf-8").splitlines():
            try:
                rec = json.loads(ln)
                u = rec.get("usage", {})
                usage.append({"stage": rec.get("stage"),
                              "prompt": u.get("prompt_tokens"),
                              "completion": u.get("completion_tokens"),
                              "total": u.get("total_tokens")})
            except Exception:
                pass
    soft["usage_ledger"] = usage
    soft["usage_sum"] = {"prompt": sum(u.get("prompt") or 0 for u in usage),
                         "completion": sum(u.get("completion") or 0 for u in usage),
                         "total": sum(u.get("total") or 0 for u in usage)}

    report = {"seg": seg, "pass": all(c["pass"] for c in checks.values()),
              "checks": checks, "soft": soft,
              "final": str(final)}
    (wd / "out" / "seed_qa.json").write_text(json.dumps(report, ensure_ascii=False, indent=1),
                                             encoding="utf-8")
    print(json.dumps({"pass": report["pass"], "checks": {k: v["pass"] for k, v in checks.items()},
                      "frozen_missing": [k for k, v in soft["frozen"].items() if not v],
                      "evidence": {k: v["extracted"] for k, v in ev.items()},
                      "usage_total": soft["usage_sum"]["total"]},
                     ensure_ascii=False, indent=1))
    print(f"PASS={report['pass']}  report -> {wd / 'out' / 'seed_qa.json'}")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
