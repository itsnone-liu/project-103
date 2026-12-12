# -*- coding: utf-8 -*-
"""_cad_all_stats.py — 62 段全量成片统计（时长/字节/句数/字符），输出 _labs/cad_all_stats.md"""
import json
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SEGS = (["cad-00"] + [f"cad-1-0{i}" for i in range(1, 5)] + [f"cad-2-0{i}" for i in range(1, 6)]
        + [f"cad-{c}-0{i}" for c in range(3, 13) for i in range(1, 6) if not (c == 10 and i == 5)]
        + ["cad-3-06", "cad-ca1", "cad-ca2"])
rows = []
for seg in SEGS:
    final = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
    dur = 0.0
    try:
        dur = json.loads((ROOT / "audio" / f"timing_{seg}.json").read_text(encoding="utf-8-sig"))["total"]
    except Exception:
        pass
    sb = ROOT / "runs" / seg / "storyboard.md"
    n = chars = 0
    if sb.exists():
        narr = sb.read_text(encoding="utf-8-sig").split("## Narration")[1].split("## Parameters")[0]
        sents = re.findall(r"^\d+\.\s*(.+)$", narr, re.M)
        n, chars = len(sents), len("".join(sents))
    rows.append({"seg": seg, "ok": final.exists() and final.stat().st_size > 1_000_000,
                 "bytes": final.stat().st_size if final.exists() else 0,
                 "dur": round(dur, 2), "n": n, "chars": chars})

lines = ["| 段 | 成片 | 时长s | 字节 | 句 | 字符 |", "|---|---|---|---|---|---|"]
for r in rows:
    lines.append(f"| {r['seg']} | {'✓' if r['ok'] else '—'} | {r['dur']} | {r['bytes']:,} | {r['n']} | {r['chars']} |")
tot = sum(r["bytes"] for r in rows)
durs = [r["dur"] for r in rows if r["dur"]]
lines.append("")
lines.append(f"合计 {len(rows)} 段 / 成片 {sum(1 for r in rows if r['ok'])} / 总字节 {tot:,} / "
             f"时长 {min(durs):.2f}—{max(durs):.2f}s / 均值 {sum(durs)/len(durs):.2f}s")
for lo, hi in ((290, 320), (320, 330), (330, 999)):
    segs = [r["seg"] for r in rows if r["dur"] and lo < r["dur"] <= hi]
    lines.append(f"- {lo}—{hi}s：{len(segs)} 段" + ("（" + "、".join(segs) + "）" if segs and len(segs) < 30 else ""))
(ROOT / "_labs" / "cad_all_stats.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines[-8:]))
print("总表 → _labs/cad_all_stats.md")
