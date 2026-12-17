# -*- coding: utf-8 -*-
"""_ls_b3_proberepair.py — 渲染前文字探针报错 → 直接调 solapi repair（不渲染）→ 再探针。

用法: python 景观设计基础/_ls_b3_proberepair.py <seg> [<seg> …]
背景: 2026-12-18 B3 起文字探针前置（_ls_b3_run.py 的 final 阶段开渲前必过）。
      探针挂掉时若直接甩给管道 final，会先烧一整轮 4—8 分钟抓帧才发现 JS 运行错；
      本脚本把修复也搬到渲染前：探针报错 → llm repair → 写回 index.html → 再探针。
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
sys.path.insert(0, str(ROOT))
from pipeline import llm, prompts  # noqa: E402
from pipeline.produce import _record_usage, _strip_burned_subtitles  # noqa: E402

PROBE = ROOT / "景观设计基础" / "_ls_b1_textprobe.mjs"
_BANNED = ("综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围", "视觉冲击力",
           "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手")


def _gate(new: str) -> list[str]:
    """repair 产物回闸（精简版）：不许把画布字幕画回来、不许带回禁语。"""
    bad = []
    if "drawSubtitle" in new:
        bad.append("drawSubtitle 画布字幕回潮")
    for w in _BANNED:
        if w in new:
            bad.append(f"禁语 {w}")
    return bad


def probe(seg: str, dur: float, step: float = 1.5):
    r = subprocess.run(["node", str(PROBE), f"--html=runs/{seg}/code/index.html",
                        f"--duration={dur:.2f}", f"--step={step}"],
                       cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    j = {}
    for ln in reversed((r.stdout or "").strip().splitlines()):
        try:
            j = json.loads(ln)
            break
        except Exception:
            continue
    if not j:
        j = {"errors": [(r.stdout or "")[-200:] + (r.stderr or "")[-200:]], "bad_count": 1, "bad_uniq": []}
    return r.returncode, j


def fix(seg: str, rounds: int = 2) -> tuple[bool, str]:
    wd = ROOT / "runs" / seg
    code_path = wd / "code" / "index.html"
    dec_path = wd / "decision.json"
    decision = json.loads(dec_path.read_text(encoding="utf-8")) if dec_path.exists() else {}
    dur = float(json.loads((ROOT / "audio" / f"timing_{seg}.json").read_text(encoding="utf-8"))["total"])
    rc, j = probe(seg, dur)
    if rc == 0:
        return True, "probe PASS（无需修复）"
    errs = []
    for e in (j.get("errors") or []):
        errs.append({"kind": "runtime", "message": str(e)[:600]})
    for b in (j.get("bad_uniq") or []):
        errs.append({"kind": "text", "message": f"画布占位文字 {b.get('text')!r} @t={b.get('t')}s｜{b.get('stack', '')[:260]}"})
    if not errs:
        errs = [{"kind": "runtime", "message": f"探针退出码非 0（bad_count={j.get('bad_count')}）"}]
    for i in range(1, rounds + 1):
        code = code_path.read_text(encoding="utf-8")
        fixed, meta = llm.call("solapi", think="low", effort="high",
                               messages=prompts.repair_prompt(decision, code, errs,
                                                              "（渲染前文字探针，无帧证据；只修报错点，别改其余版式）"))
        _record_usage(wd, f"probe_repair_{i}", meta)
        m = re.search(r"```(?:\w+)?\n(.*?)```", fixed, re.S)
        if not m:
            return False, f"round {i}: repair 未返回代码块"
        new = _strip_burned_subtitles(m.group(1).strip())
        if "</html>" not in new[-2000:] or len(new) < 8000:
            return False, f"round {i}: repair 产物可疑（{len(new)} chars／缺 </html>），拒写盘"
        gv = _gate(new)
        if gv:
            return False, f"round {i}: repair 后静态门禁 FAIL {gv[:2]}"
        code_path.write_text(new, encoding="utf-8")
        rc, j = probe(seg, dur)
        if rc == 0:
            return True, f"round {i}: repair 后探针 PASS（{len(new)} chars）"
        errs = [{"kind": "runtime", "message": str(e)[:600]} for e in (j.get("errors") or [])]
        errs += [{"kind": "text", "message": f"画布占位文字 {b.get('text')!r} @t={b.get('t')}s"}
                 for b in (j.get("bad_uniq") or [])]
        if not errs:
            errs = [{"kind": "runtime", "message": "探针仍失败"}]
    return False, f"{rounds} 轮 repair 后探针仍失败：{errs[:2]}"


if __name__ == "__main__":
    segs = sys.argv[1:]
    if not segs:
        raise SystemExit("usage: _ls_b3_proberepair.py <seg> [...]")
    for s in segs:
        ok, msg = fix(s)
        print(f"{s}: {'OK' if ok else 'FAIL'} — {msg}")
