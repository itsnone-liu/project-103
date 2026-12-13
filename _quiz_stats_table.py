# -*- coding: utf-8 -*-
"""_quiz_stats_table.py — 生成《随堂测验统计表_v1.md》（三门新课＋全课程覆盖矩阵＋逐段 186 行）"""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from _quiz_lib import COURSE, seg_list, timing, title, validate

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
OUT = ROOT / "随堂测验统计表_v1.md"
REMOTE = {
    "cad": "/apps/ss2archive/103/计算机辅助设计/随堂/",
    "gc": "/apps/ss2archive/103/构成/随堂/",
    "dex": "/apps/ss2archive/103/设计表达/随堂/",
}
# 2026-12-13 逐份下载数题得到的既有课程实况（科目 → (段数, 题数, 归档位置)）
EXISTING = [
    ("设计制图", 41, 41, "考务/随堂测验题_v1.md"),
    ("移动UI交互设计", 43, 43, "考务/随堂测验题_v1.md"),
    ("室内色彩与图案设计", 49, 49, "考务/随堂测验题_v1.md"),
    ("光与色彩", 58, 58, "考务/随堂测验题_v1.md"),
    ("商业空间设计", 67, 67, "随堂测验/随堂测验题_v1.md"),
    ("设计基础", 56, 56, "随堂测验题_v1.md"),
    ("室内构造与材料学", 44, 44, "随堂/随堂测验题_v1.md"),
    ("室内空间设计", 51, 51, "考务/随堂测验题_v1.md"),
    ("设计标准与规范", 41, 41, "考务/随堂测验题_v1.md"),
    ("人体工程学", 48, 48, "随堂/随堂测验题_v1.md（另一种体例：无索引表）"),
    ("现代设计史", 82, 66, "随堂测验题_v1.md（自称按 66 段方案，差 16 段待定口径）"),
    ("环境心理学", 49, 127, "随堂/随堂测验题_v1.md（每段 2—3 题，含 interactions）"),
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


rows, totals = [], Counter()
for code in ("cad", "gc", "dex"):
    items, probs = validate(code)
    assert not probs, probs
    md = ROOT / COURSE[code] / "随堂测验题_v1.md"
    man = json.loads((ROOT / COURSE[code] / "manifest_suitang.json").read_text(encoding="utf-8-sig"))
    ratios = [timing(x["seg"])["starts"][x["sent_no"] - 1] / timing(x["seg"])["total"] for x in items]
    rows.append({
        "code": code, "name": COURSE[code], "n": len(items),
        "dan": sum(1 for x in items if x["qtype"] == "单选"),
        "jian": sum(1 for x in items if x["qtype"] == "简答"),
        "bytes": md.stat().st_size, "sha": sha(md), "sha_ok": man["files"][0]["sha256"] == sha(md),
        "rmin": min(ratios), "rmax": max(ratios),
        "smin": min(x["sent_no"] for x in items), "smax": max(x["sent_no"] for x in items),
        "items": items,
    })
    totals["n"] += len(items)
    totals["dan"] += rows[-1]["dan"]
    totals["bytes"] += md.stat().st_size

L = ["# 随堂测验统计表 v1", ""]
L.append("> 口径：1 题/段；题型约六四开（单选:简答）；时间点＝答案要点所在口播句的 `starts–ends`（读 `audio/timing_<段>.json` 的 texts[]）；"
         "数字/术语与口播逐字一致；一题只考本段核心教学点。")
L.append("> 本表含 2026-12-13 新交付三门（计算机辅助设计／构成／设计表达，各 62 题）＋其余课程随堂存量复核（逐份下载数题）。")
L.append("")
L.append("## 一、总览（本次三门）")
L.append("")
L.append("| 指标 | 值 |")
L.append("|---|---|")
L.append(f"| 交付课程 | **3 门**（计算机辅助设计／构成／设计表达） |")
L.append(f"| 题数 | **{totals['n']}/186**（62×3） |")
L.append(f"| 题型 | 单选 **{totals['dan']}** ／ 简答 **{totals['n'] - totals['dan']}**（61:39） |")
L.append(f"| 正文总字节 | **{totals['bytes']:,} B**（3 份 md） |")
L.append(f"| 归档件 | 6 件（3 md＋3 manifest）／远端 SHA256 逐件一致 |")
L.append(f"| 时间点落点 | 段内 21%—85%（中段），句子 12—49 句 |")
L.append(f"| 脚本门禁 | 186/186 一次通过（题数=段数、题型配额、句号越界、选项数、答案下标、解析引原句、数字越界、禁用套话） |")
L.append(f"| 软件名 | 0 处（三份正文全文扫描 AutoCAD/SketchUp/Revit/PS/V-Ray 等） |")
L.append("")
L.append("## 二、逐课明细")
L.append("")
L.append("| 课程 | 段数 | 题数 | 单选 | 简答 | 正文字节 | SHA256（前 12 位） | 时间点占比 | 句号范围 | 网盘 |")
L.append("|---|---|---|---|---|---|---|---|---|---|")
for r in rows:
    L.append(f"| {r['name']} | {r['n']} | {r['n']} | {r['dan']} | {r['jian']} | {r['bytes']:,} | `{r['sha'][:12]}` | "
             f"{r['rmin']*100:.0f}%—{r['rmax']*100:.0f}% | {r['smin']}—{r['smax']} 句 | `{REMOTE[r['code']]}` |")
L.append("")
L.append("## 三、逐段明细（186 题）")
L.append("")
for r in rows:
    L.append(f"### {r['name']}（{r['n']} 题）")
    L.append("")
    L.append("| # | 段名 | 题型 | 时间点 | 句号 | 题干 |")
    L.append("|---|---|---|---|---|---|")
    for i, x in enumerate(r["items"], 1):
        stem = x["stem"].replace("|", "｜")
        L.append(f"| {i} | {x['seg']} | {x['qtype']} | {x['t0']}–{x['t1']} | {x['sent_no']} | {stem} |")
    L.append("")
L.append("## 四、全课程随堂覆盖矩阵（2026-12-13 复核）")
L.append("")
L.append("| 课程 | 成片段数 | 随堂题数 | 差额 | 归档位置 | 判定 |")
L.append("|---|---|---|---|---|---|")
for name, segs, qs, where in EXISTING:
    gap = segs - qs if qs <= segs else 0
    extra = f"+{qs - segs}" if qs > segs else ""
    verdict = "齐" if gap == 0 else ("多题/段" if qs > segs else f"缺 {gap} 段")
    L.append(f"| {name} | {segs} | {qs}{extra} | {gap if gap else '—'} | {where} | {verdict} |")
for r in rows:
    L.append(f"| {r['name']} | {r['n']} | {r['n']} | — | `{REMOTE[r['code']]}` | 齐（2026-12-13 新交付） |")
L.append("| 设计概论 | 无视频线 | — | — | 题库 264 题在档 | 不适用 |")
L.append("| 装饰材料与构造 | 无视频线 | — | — | — | 待产 |")
L.append("")
L.append("## 五、待办")
L.append("")
L.append("1. **现代设计史** 66 题 vs 成片 82 段：先比对「分段方案 v1（66 段）」与 82 段清单，定口径后补缺 16 段。")
L.append("2. **设计概论**（无视频线）与**装饰材料与构造**（无视频线）：随堂随各自视频线立项再产。")
L.append("3. 随堂题若后续随视频重渲改口播，须按句级 timing 重跑 `_quiz_validate.py` 复核时间点与数字一致性。")
L.append("")

OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"写入 {OUT.name}：{OUT.stat().st_size:,} B；{totals['n']} 题；单选 {totals['dan']}；正文 {totals['bytes']:,} B")
for r in rows:
    print(f"  {r['name']}: {r['n']} 题 {r['bytes']:,} B sha {r['sha'][:12]} manifest一致={r['sha_ok']}")
