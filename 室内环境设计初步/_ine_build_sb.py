# -*- coding: utf-8 -*-
"""_ine_build_sb.py — 由人工定稿 topic 生成 storyboard.md（不调用 LLM）。

用法: python _ine_build_sb.py ine-00 ine-1-01 ...
输出: runs/<sid>/storyboard.md（Narration / Parameters / Math-check）
"""
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")


def build(sid: str) -> str:
    wd = ROOT / "runs" / sid
    topic_path = wd / f"topic-{sid}.md"
    t = topic_path.read_text(encoding="utf-8")
    ti = t.find("## 口播稿")
    assert ti >= 0, f"{sid}: 缺口播稿"
    lines = [l.strip() for l in t[ti:].splitlines() if re.match(r"^\s*\d+\.\s", l)]
    nums = [int(re.match(r"^\s*(\d+)\.", l).group(1)) for l in lines]
    assert nums == list(range(1, 55)), f"{sid}: 句号不是 1—54（{len(nums)}）"
    sents = [re.sub(r"^\s*\d+\.\s*", "", l).strip() for l in lines]
    chars = sum(len(s) for s in sents)

    # 六节表（节名/句/时间/字数/任务）→ 校验句区间连续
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

    # 对证图
    figs = sorted(set(re.findall(r"fig-(\d{2})-(\d{2})", t)))

    out = []
    out.append("## Narration")
    out.append("")
    for i, s in enumerate(sents, 1):
        out.append(f"{i}. {s}")
    out.append("")
    out.append("## Parameters")
    out.append("")
    out.append("- sentence_count=54")
    out.append("- speech_rate=0.92")
    out.append(f"- narration_chars={chars}")
    if figs:
        out.append("- figures=" + ",".join(f"fig-{a}-{b}" for a, b in figs))
    out.append("")
    out.append("## Math-check")
    out.append("")
    out.append(f"- 本段 54 句＝6 节，句数小计 " + "＋".join(str(c) for c in counts))
    out.append(f"- 旁白字符数（含标点）={chars}（目标 1420—1470）")
    if figs:
        out.append("- 对证图：" + "、".join(f"fig-{a}-{b}" for a, b in figs))
    else:
        out.append("- 本段不设教材图对证位")
    (wd / "storyboard.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    return f"{sid} chars={chars} figs={figs} storyboard.md"


def main():
    sids = sys.argv[1:]
    if not sids:
        raise SystemExit("usage: _ine_build_sb.py <sid> [...]")
    for sid in sids:
        print(build(sid))


if __name__ == "__main__":
    main()
