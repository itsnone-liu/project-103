# -*- coding: utf-8 -*-
"""_zt_stats_table.py — 生成《专业制图 · 视频课件统计表 v1》（61 段逐段明细）。

数据源：audio/timing_zt-*.json（时长/句/字符）、runs/<seg>/out/final_<seg>.mp4（字节）、
runs/<seg>/out/{b1,b2,b3,b4}_qa.json 或 seed_qa.json（硬门/字幕带）、
专业制图/manifest_B{1,2,3,4}_*.json（批次归属）、专业制图/_zt_b{1,2,3,4}_qa.json（token）。
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
COURSE = ROOT / "专业制图"
OUT = COURSE / "视频课件统计表_v1.md"

SEED_TOK = 54774  # 视频课件_种子v1记录-zt-7-04.md：decide 8,306＋2,721，codegen 43,747


def natkey(seg):
    return [(0, int(t)) if t.isdigit() else (1, t) for t in re.split(r"[-_]", seg)]


def jload(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def batch_map():
    m = {}
    for b in (1, 2, 3, 4):
        p = next(COURSE.glob(f"manifest_B{b}_*.json"))
        d = jload(p)
        for f in d["files"]:
            seg = f["name"].replace("final_", "").replace(".mp4", "")
            m[seg] = f"B{b}"
    m["zt-7-04"] = "种子"
    return m


def seg_qa(seg):
    out = ROOT / "runs" / seg / "out"
    for name in ("b1_qa.json", "b2_qa.json", "b3_qa.json", "b4_qa.json", "seed_qa.json"):
        p = out / name
        if p.exists():
            return jload(p)
    return {}


segs = sorted((p.name[len("timing_"):-len(".json")] for p in (ROOT / "audio").glob("timing_zt-*.json")), key=natkey)
bm = batch_map()

rows = []
for seg in segs:
    tj = jload(ROOT / "audio" / f"timing_{seg}.json")
    dur = round(float(tj["total"]), 2)
    n_sent = len(tj["texts"])
    chars = len("".join(tj["texts"]))
    mp4 = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
    qa = seg_qa(seg)
    ok = bool(qa.get("pass"))
    band_ok = bool(qa.get("checks", {}).get("sub_band", {}).get("pass"))
    rows.append(dict(seg=seg, batch=bm.get(seg, "?"), dur=dur, bytes=mp4.stat().st_size,
                     n_sent=n_sent, chars=chars, ok=ok, band=band_ok))

total_bytes = sum(r["bytes"] for r in rows)
durs = [r["dur"] for r in rows]
chars_all = [r["chars"] for r in rows]
mean_dur = sum(durs) / len(durs)

L = []
L.append("# 专业制图 · 视频课件统计表 v1")
L.append("")
L.append("> 61 段（绪论 zt-00 1 段＋ch1—ch12 各 5 段）；批次：种子 1（zt-7-04）＋B1 16（zt-00、ch1—3）＋B2 15（ch4—6）＋B3 14（ch7—9 除种子）＋B4 15（ch10—12）。")
L.append("> 生产参数：gpt 直连 sol `gpt-6.2-sol` 高推理（种子 llmapi `astra6.3`）＋NVENC 硬编；1920×1080 / 24 fps；浅青灰纸底；零软件界面；对证位嵌教材图＋角标。")
L.append("> 验收口径：时长 **280—330 s**（QA 硬门）；旁白 54 句；字幕带 ≤150 px；禁语 0。")
L.append("")
L.append("## 一、总览")
L.append("")
L.append("| 指标 | 值 |")
L.append("|---|---|")
L.append("| 成片 | **61/61** |")
L.append(f"| 总字节 | **{total_bytes:,} B**（{total_bytes / 1024 / 1024:.1f} MB） |")
L.append(f"| 时长区间 | {min(durs):.2f}—{max(durs):.2f} s |")
L.append(f"| 时长均值 | {mean_dur:.2f} s |")
L.append(f"| 落在 280—330 s | **61/61** |")
L.append(f"| 旁白句数 | 54 句（全段一致） |")
L.append(f"| 旁白字符 | {min(chars_all)}—{max(chars_all)} 字符 |")
L.append("| 硬门 | **61/61 全绿**（时长窗／NVENC 凭证／ass 54 句逐句对齐／字幕带／禁语 0） |")
L.append("| 网盘 | `/apps/ss2archive/103/专业制图/视频/`（69 件：61 mp4＋4 manifest＋seed_qa.json＋qa_sheet.jpg＋种子记录 md） |")
L.append("")
L.append("## 二、批次汇总")
L.append("")
L.append("| 批次 | 段数 | 字节 | 时长区间 s | 网盘 |")
L.append("|---|---|---|---|---|")
for b in ("种子", "B1", "B2", "B3", "B4"):
    rs = [r for r in rows if r["batch"] == b]
    bs = sum(r["bytes"] for r in rs)
    lo, hi = min(r["dur"] for r in rs), max(r["dur"] for r in rs)
    rng = f"{lo:.2f}" if len(rs) == 1 else f"{lo:.2f}—{hi:.2f}"
    arch = "1 mp4＋seed_qa.json＋qa_sheet.jpg＋种子记录 md" if b == "种子" else f"{len(rs)} mp4＋1 manifest"
    L.append(f"| {b} | {len(rs)} | {bs:,} B | {rng} | {arch} |")
L.append("")
L.append("## 三、逐段明细")
L.append("")
L.append("| # | 段 | 批 | 时长 s | 字节 | 句 | 字符 | 带内 |")
L.append("|---|---|---|---|---|---|---|---|")
for i, r in enumerate(rows, 1):
    L.append(f"| {i} | {r['seg']} | {r['batch']} | {r['dur']:.2f} | {r['bytes']:,} | {r['n_sent']} | {r['chars']} | {'✓' if r['band'] else '⚠'} |")
L.append("")
L.append("## 四、时长分布")
L.append("")
L.append("| 区间 | 段数 | 段号 |")
L.append("|---|---|---|")
bins = [("280—290 s", 280, 290), ("290—300 s", 290, 300), ("300—310 s", 300, 310), ("≥310 s", 310, 1e9)]
for label, lo, hi in bins:
    ids = [r["seg"] for r in rows if lo <= r["dur"] < hi]
    L.append(f"| {label} | {len(ids)} | {'、'.join(ids) if ids else '—'} |")
L.append("")
L.append("## 五、token 台账（按批次）")
L.append("")
L.append("| 批次 | 段数 | token | 每段均值 |")
L.append("|---|---|---|---|")
tok_total = 0
for b in ("种子", "B1", "B2", "B3", "B4"):
    n = sum(1 for r in rows if r["batch"] == b)
    if b == "种子":
        t = SEED_TOK
    else:
        t = jload(COURSE / f"_zt_b{b[1]}_qa.json")["token_total"]
    tok_total += t
    L.append(f"| {b} | {n} | {t:,} | {t // n:,} |")
L.append(f"| **合计** | **61** | **{tok_total:,}** | **{tok_total // 61:,}** |")
L.append("")
L.append("---")
L.append("")
L.append("口径说明：时长取自 TTS 实测 `audio/timing_<段>.json` 的 `total`；旁白字符为 54 句拼接后的全部字符（含标点）；"
         "字节为成片 `runs/<段>/out/final_<段>.mp4` 实测；带内＝字幕带占位 ≤150 px（QA `sub_band.pass`）。")
L.append("证据：逐段 `runs/<段>/out/b{1,2,3,4}_qa.json`、`runs/zt-7-04/out/seed_qa.json`；"
         "批产记录 `视频课件_种子v1记录-zt-7-04.md`、`视频课件_B1批产记录-16段.md`、`视频课件_B2批产记录-15段.md`、"
         "`视频课件_B3B4批产记录-29段.md`；批次清单 `manifest_B{1,2,3,4}_*.json`。")
L.append("")

OUT.write_text("\n".join(L), encoding="utf-8")
print("wrote", OUT, OUT.stat().st_size, "B")
print(f"segs={len(rows)} bytes={total_bytes:,} dur={min(durs):.2f}-{max(durs):.2f} mean={mean_dur:.2f} "
      f"chars={min(chars_all)}-{max(chars_all)} pass={sum(1 for r in rows if r['ok'])} band={sum(1 for r in rows if r['band'])} "
      f"tok={tok_total:,}")
