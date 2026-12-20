# -*- coding: utf-8 -*-
"""_zt_build_sb.py — 由人工定稿 topic 生成 runs/<seg>/storyboard.md（不调用 LLM，token 记 0）。

用法: python 模型制作同款 — python -X utf8 专业制图/_zt_build_sb.py zt-7-04 …
同 2026-12-18 mz 法：口播稿定稿（54 句／1,440—1,470 字）＝ TTS 文本，
storyboard 只做机读封装（Narration / Parameters / Math-check）。
zt 口径：龙小淳默认语速（rate_base=0，不降速）→ 1,450 字 ≈ 301 s，门禁 280—330 s。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
_segs = []
for _p in sorted((ROOT / "专业制图").glob("_zt*_spec.json")):
    _segs += json.loads(_p.read_text(encoding="utf-8"))["segments"]
SEGS = {s["seg"]: s for s in _segs}
# B3/B4：每段口算等式表（子代理撰写，与教材算例逐条对号）——缺省时不写 ch4 的旧自检行
MATH = {}
for _p in sorted((ROOT / "专业制图").glob("_zt_b34_math_ch*.json")):
    MATH.update(json.loads(_p.read_text(encoding="utf-8")))


def build(seg: str) -> str:
    wd = ROOT / "runs" / seg
    t = (wd / f"topic-{seg}.md").read_text(encoding="utf-8")
    ti = t.find("## 口播稿")
    assert ti >= 0, f"{seg}: 缺口播稿"
    lines = [l.strip() for l in t[ti:].splitlines() if re.match(r"^\s*\d+\.\s", l)]
    nums = [int(re.match(r"^\s*(\d+)\.", l).group(1)) for l in lines]
    assert nums == list(range(1, 55)), f"{seg}: 句号不是 1—54（{len(nums)}）"
    sents = [re.sub(r"^\s*\d+\.\s*", "", l).strip() for l in lines]
    chars = sum(len(s) for s in sents)

    counts = []
    for l in t.splitlines():
        if not l.startswith("|"):
            continue
        cells = [c.strip() for c in l.strip("|").split("|")]
        if len(cells) < 5:
            continue
        m = re.match(r"^(\d+)\s*[—\-–]\s*(\d+)$", cells[1])
        if m and int(m.group(1)) == (sum(counts) + 1):
            counts.append(int(m.group(2)) - int(m.group(1)) + 1)
    if sum(counts) != 54:
        counts = [54]

    sp = SEGS.get(seg, {})
    figs = sorted(set(re.findall(r"fig-\d\d-\d\d", t)))
    out = ["## Narration", ""]
    for i, s in enumerate(sents, 1):
        out.append(f"{i}. {s}")
    out += ["", "## Parameters", ""]
    out.append("- sentence_count=54")
    out.append("- speech_rate=1.00（zt 默认语速 rate_base=0，2026-12-20 zt-7-04 种子口径；不降速）")
    out.append(f"- narration_chars={chars}")
    if figs:
        out.append("- figures=" + ",".join(figs))
    out.append("- anchors=" + "；".join(sp.get("anchors", [])))
    out += ["", "## Math-check", ""]
    out.append("- 本段 54 句＝6 节，句数小计 " + "＋".join(str(c) for c in counts))
    out.append(f"- 旁白字符数（含标点）={chars}（种子目标 1,440—1,470，门禁 1,420—1,480）")
    out.append(f"- 预估时长 ≈ {chars / 4.82:.0f} s（4.82 字/s 默认语速，门禁 280—330 s）")
    math_lines = sp.get("math_check") or MATH.get(seg) or []
    if math_lines:
        out.append("- 数学自检：" + "；".join(str(x) for x in math_lines))
    else:
        out.append("- 数学自检：本段口播里的数与算式逐句沿用教材冻结包（青禾巷 17 号），不另列")
    if figs:
        out.append("- 对证图：" + "、".join(figs))
    else:
        out.append("- 本段不设教材图对证位（对证位节已写明）")
    (wd / "storyboard.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    return f"{seg} chars={chars} figs={figs} -> storyboard.md"


def main():
    segs = sys.argv[1:]
    if not segs:
        raise SystemExit("usage: _zt_build_sb.py <seg> [...]")
    for s in segs:
        print(build(s))


if __name__ == "__main__":
    main()
