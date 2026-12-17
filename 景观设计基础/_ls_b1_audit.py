# -*- coding: utf-8 -*-
"""_ls_b1_audit.py — B1 批产汇总审计：时长/门禁/字幕带/正文墨量/NVENC/色值/禁语/token。

用法: python 景观设计基础/_ls_b1_audit.py [seg …]
输出: 屏幕表 + 景观设计基础/_ls_b1_audit.json
"""
from __future__ import annotations
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
sys.path.insert(0, str(ROOT))
from pipeline import qa as qa_mod  # noqa: E402

SPEC = json.loads((ROOT / "景观设计基础" / "_ls_b1_spec.json").read_text(encoding="utf-8"))
ALL = [s["seg"] for s in SPEC["segments"]]
BANNED = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围",
          "视觉冲击力", "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]
PY = r"D:\ComfyUI_windows_portable\python_embeded\python.exe"


def run_aux(script: str, seg: str) -> str:
    # 2026-12-18：逐段起子进程跑 54 次 ffmpeg 太慢（16 段 ≈ 11 分钟，整表 >300 s 超时）。
    # 批产流程改为预先把 16 段结果落到 _lsb1_body_ink.txt / _lsb1_bottom_ink.txt，这里直接读缓存；
    # 缓存缺该段时才回退子进程现算。
    cache = ROOT / ("_lsb1_body_ink.txt" if "body" in script else "_lsb1_bottom_ink.txt")
    if cache.exists():
        for ln in cache.read_text(encoding="utf-8", errors="replace").splitlines():
            if ln.startswith(seg + ":"):
                return ln.strip()
    r = subprocess.run([PY, "-X", "utf8", str(ROOT / "景观设计基础" / script), seg],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT))
    return (r.stdout or r.stderr or "").strip().splitlines()[-1] if (r.stdout or r.stderr).strip() else ""


def audit(seg: str) -> dict:
    wd = ROOT / "runs" / seg
    out = wd / "out"
    d = {"seg": seg}
    final = out / f"final_{seg}.mp4"
    video = out / "video.mp4"
    timing = ROOT / "audio" / f"timing_{seg}.json"
    d["final_exists"] = final.exists()
    if final.exists():
        d["final_bytes"] = final.stat().st_size
        d["final_dur"] = round(qa_mod.duration(str(final)), 2)
        raw = final.read_bytes()
        d["nvenc_tag"] = b"h264_nvenc" in raw
        d["x264_sei"] = b"x264 - core" in raw
    if timing.exists():
        tj = json.loads(timing.read_text(encoding="utf-8"))
        d["timing_total"] = round(float(tj["total"]), 2)
        d["sentences"] = len(tj["starts"])
    # 字幕条数
    ass = out / f"final_{seg}.ass"
    if ass.exists():
        d["ass_bytes"] = ass.stat().st_size
        d["ass_lines"] = sum(1 for l in ass.read_text(encoding="utf-8", errors="replace").splitlines()
                             if l.startswith("Dialogue:"))
    # QA
    qr = out / "qa_report.json"
    if qr.exists():
        rep = json.loads(qr.read_text(encoding="utf-8"))
        d["qa_pass"] = bool(rep.get("pass"))
        d["blank_frames"] = (rep.get("checks", {}).get("frame_variance", {}) or {}).get("blank_frames")
    # 代码静态
    code_p = wd / "code" / "index.html"
    if code_p.exists():
        code = code_p.read_text(encoding="utf-8")
        d["code_bytes"] = code_p.stat().st_size
        d["banned"] = [w for w in BANNED if w in code]
        d["placeholder"] = ("/*DATA*/" in code or "/*RES*/" in code)
        d["tail_ok"] = code.rstrip().endswith("</html>")
        d["renderFrame"] = bool(re.search(r"function\s+renderFrame|renderFrame\s*=", code))
        d["p103"] = "window.P103" in code
        d["figs_in_code"] = sorted(set(re.findall(r"fig-\d\d-\d\d\.png", code)))
        cols = sorted(set(re.findall(r"#[0-9A-Fa-f]{6}", code)))
        d["colors_n"] = len(cols)
    # 口播字数
    tp = wd / f"topic-{seg}.md"
    if tp.exists():
        t = tp.read_text(encoding="utf-8")
        body = t.split("## 口播稿")[1]
        sents = [re.sub(r"^\s*\d+\.\s*", "", l.strip()) for l in body.splitlines()
                 if re.match(r"^\s*\d+\.\s", l.strip())]
        d["narration_chars"] = sum(len(s) for s in sents)
        d["topic_chars"] = len(t)
    # token
    ul = wd / "usage_ledger.jsonl"
    tok = {}
    if ul.exists():
        for line in ul.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            u = rec.get("usage") or {}
            st = rec.get("stage", "?")
            tok[st] = tok.get(st, 0) + int(u.get("total_tokens", 0) or 0)
    d["tokens_by_stage"] = tok
    d["tokens_total"] = sum(tok.values())
    # 底部字幕带 / 正文墨量
    if video.exists():
        d["bottom_ink"] = run_aux("_ls_bottom_ink.py", seg)
        d["body_ink"] = run_aux("_ls_body_ink.py", seg)
    return d


def main():
    segs = sys.argv[1:] or ALL
    rows = [audit(s) for s in segs]
    (ROOT / "景观设计基础" / "_ls_b1_audit.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{'seg':8} {'dur':>7} {'MB':>6} {'QA':4} {'blank':>5} {'ass':>4} {'nv':3} {'x264':4} {'tok':>8}")
    for d in rows:
        print(f"{d['seg']:8} {d.get('final_dur', 0):7.2f} {d.get('final_bytes', 0)/1e6:6.1f} "
              f"{'PASS' if d.get('qa_pass') else 'FAIL':4} {str(d.get('blank_frames', '?')):>5} "
              f"{str(d.get('ass_lines', '?')):>4} {('Y' if d.get('nvenc_tag') else 'N'):3} "
              f"{('Y' if d.get('x264_sei') else 'N'):4} {d.get('tokens_total', 0):8}")
    bad = [d["seg"] for d in rows if not (d.get("final_exists") and d.get("qa_pass") and not d.get("x264_sei")
                                          and d.get("nvenc_tag") and d.get("ass_lines") == 54
                                          and 290 <= d.get("final_dur", 0) <= 330)]
    print("BAD:", bad or "无")
    print("TOKENS_TOTAL:", sum(d.get("tokens_total", 0) for d in rows))


if __name__ == "__main__":
    main()
