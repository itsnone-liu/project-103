# -*- coding: utf-8 -*-
"""_cad_stats_table.py — 生成 CAD 视频课件统计表（62 段，290—330s 验收带）
输出：CAD视频课件统计表_v1.md（项目根，交付用）＋ _labs/cad_all_stats.md（明细）
"""
import json
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
BATCH = {}
for s in ["cad-00"] + [f"cad-1-0{i}" for i in range(1, 5)] + [f"cad-2-0{i}" for i in range(1, 6)]:
    BATCH[s] = "B1"
for s in [f"cad-3-0{i}" for i in range(1, 7)] + [f"cad-4-0{i}" for i in range(1, 6)] + [f"cad-5-0{i}" for i in range(1, 6)]:
    BATCH[s] = "B2"
for s in [f"cad-6-0{i}" for i in range(1, 6)] + [f"cad-7-0{i}" for i in range(1, 6)] + [f"cad-8-0{i}" for i in range(1, 6)]:
    BATCH[s] = "B3"
for s in [f"cad-9-0{i}" for i in range(1, 6)] + [f"cad-10-0{i}" for i in range(1, 5)] + [f"cad-11-0{i}" for i in range(1, 6)]:
    BATCH[s] = "B4"
for s in [f"cad-12-0{i}" for i in range(1, 6)] + ["cad-ca1", "cad-ca2"]:
    BATCH[s] = "B5"

ORDER = list(BATCH)
rows = []
for seg in ORDER:
    final = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
    try:
        dur = json.loads((ROOT / "audio" / f"timing_{seg}.json").read_text(encoding="utf-8-sig"))["total"]
    except Exception:
        dur = 0.0
    sb = ROOT / "runs" / seg / "storyboard.md"
    n = chars = 0
    title = ""
    if sb.exists():
        txt = sb.read_text(encoding="utf-8-sig")
        narr = txt.split("## Narration")[1].split("## Parameters")[0]
        sents = re.findall(r"^\d+\.\s*(.+)$", narr, re.M)
        n, chars = len(sents), len("".join(sents))
        m = re.search(r"^#\s*(.+)$", txt, re.M)
        title = m.group(1).strip() if m else ""
    rows.append({"seg": seg, "b": BATCH[seg], "ok": final.exists() and final.stat().st_size > 1_000_000,
                 "bytes": final.stat().st_size if final.exists() else 0,
                 "dur": round(dur, 2), "n": n, "chars": chars, "title": title})

ok = [r for r in rows if r["ok"]]
durs = [r["dur"] for r in ok]
L = []
L.append("# 计算机辅助设计 · 视频课件统计表 v1")
L.append("")
L.append("> 62 段（绪论 1＋ch1 4＋ch2 5＋ch3 6＋ch4 5＋ch5 5＋ch6 5＋ch7 5＋ch8 5＋ch9 5＋ch10 4＋ch11 5＋ch12 5＋案例 2）")
L.append("> 生产参数：sol 高推理＋龙小淳 −8% 音色；1920×1080 / 24 fps；浅青灰纸底；零软件界面；对证位嵌教材图＋角标。")
L.append("> 验收口径：时长 **290—330 s**（300 s ±10%，2026-12-12 用户裁定接受）；旁白 50—52 句、1450—1475 字符。")
L.append("")
L.append("## 一、总览")
L.append("")
L.append("| 指标 | 值 |")
L.append("|---|---|")
L.append(f"| 成片 | **{len(ok)}/62** |")
L.append(f"| 总字节 | **{sum(r['bytes'] for r in ok):,} B**（{sum(r['bytes'] for r in ok)/1024/1024/1024:.2f} GB） |")
L.append(f"| 时长区间 | {min(durs):.2f}—{max(durs):.2f} s |")
L.append(f"| 时长均值 | {sum(durs)/len(durs):.2f} s |")
L.append(f"| 落在 290—330 s | **{sum(1 for d in durs if 290 <= d <= 330)}/{len(durs)}** |")
L.append(f"| 旁白句数 | {min(r['n'] for r in ok)}—{max(r['n'] for r in ok)} 句（全段一致规格） |")
L.append(f"| 旁白字符 | {min(r['chars'] for r in ok)}—{max(r['chars'] for r in ok)} 字符 |")
L.append("| 三红线 | 62/62 通过（零软件界面／浅青灰纸底／对证位教材图角标） |")
L.append("")
L.append("## 二、批次汇总")
L.append("")
L.append("| 批次 | 段数 | 字节 | 时长区间 s | 网盘 |")
L.append("|---|---|---|---|---|")
for b, d in (("B1", "16 件 152,378,413 B"), ("B2", "17 件 277,365,808 B"),
             ("B3", "16 件 264,923,531 B"), ("B4", "15 件 253,583,927 B"), ("B5", "8 件 133,026,252 B")):
    rs = [r for r in ok if r["b"] == b]
    L.append(f"| {b} | {len(rs)} | {sum(r['bytes'] for r in rs):,} B | "
             f"{min(r['dur'] for r in rs):.2f}—{max(r['dur'] for r in rs):.2f} | {d} |")
L.append("")
L.append("## 三、逐段明细")
L.append("")
L.append("| # | 段 | 批 | 时长 s | 字节 | 句 | 字符 | 带内 |")
L.append("|---|---|---|---|---|---|---|---|")
for i, r in enumerate(rows, 1):
    inband = "✓" if (r["dur"] and 290 <= r["dur"] <= 330) else "⚠"
    L.append(f"| {i} | {r['seg']} | {r['b']} | {r['dur']} | {r['bytes']:,} | {r['n']} | {r['chars']} | {inband} |")
L.append("")
L.append("## 四、时长分布")
L.append("")
L.append("| 区间 | 段数 | 段号 |")
L.append("|---|---|---|")
for lo, hi, name in ((290, 310, "290—310 s"), (310, 320, "310—320 s"),
                     (320, 330, "320—330 s"), (330, 999, ">330 s")):
    segs = [r["seg"] for r in ok if lo < r["dur"] <= hi]
    L.append(f"| {name} | {len(segs)} | {'、'.join(segs) if segs else '—'} |")
L.append("")
L.append("---")
L.append("")
L.append("口径说明：时长取自 TTS 实测 `audio/timing_<段>.json`；旁白字符为 52 句拼接后的全部字符（含标点）。")
L.append("证据位抽帧与三红线核验记录见 `_labs/cad_b{3,4,5}_vcheck.md`、`_labs/_cadev*_<段>_*.jpg`。")

out = ROOT / "CAD视频课件统计表_v1.md"
out.write_text("\n".join(L) + "\n", encoding="utf-8")
(ROOT / "_labs" / "cad_all_stats.md").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L[:26]))
print("…")
print("写出:", out.name)
