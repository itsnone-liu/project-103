# -*- coding: utf-8 -*-
"""把专业制图 61 题并入《随堂测验统计表_v1.md》（六门 372 题 → 七门 433 题）。"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
from _quiz_lib import validate  # noqa: E402

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
MD = ROOT / "随堂测验统计表_v1.md"

items, probs = validate("zt")
assert not probs, probs
aud = json.loads((ROOT / "_quiz_zt_audit.json").read_text(encoding="utf-8"))
assert aud["pass"] and aud["questions"] == 61, aud

t = MD.read_text(encoding="utf-8")
n_dan, n_jian = aud["dan"], aud["jian"]
tot_bytes = 268686 + aud["md_bytes"]
tot_q = 372 + 61

repls = [
    ("＋2026-12-18 景观设计基础 62 题＋其余课程随堂存量复核（逐份下载数题）。",
     "＋2026-12-18 景观设计基础 62 题＋2026-12-21 专业制图 61 题＋其余课程随堂存量复核（逐份下载数题）。"),
    ("## 一、总览（本次六门）", "## 一、总览（本次七门）"),
    ("| 交付课程 | **6 门**（计算机辅助设计／构成／设计表达／设计概论／室内环境设计初步／景观设计基础） |",
     "| 交付课程 | **7 门**（计算机辅助设计／构成／设计表达／设计概论／室内环境设计初步／景观设计基础／专业制图） |"),
    ("| 题数 | **372/372**（62×6） |", "| 题数 | **433/433**（62×6＋61） |"),
    ("| 题型 | 单选 **228** ／ 简答 **144**（61:39） |",
     f"| 题型 | 单选 **{228 + n_dan}** ／ 简答 **{144 + n_jian}**（61:39） |"),
    ("| 正文总字节 | **268,686 B**（6 份 md） |", f"| 正文总字节 | **{tot_bytes:,} B**（7 份 md） |"),
    ("| 归档件 | 12 件（6 md＋6 manifest）／远端 SHA256 逐件一致 |",
     "| 归档件 | 14 件（7 md＋7 manifest）／远端 SHA256 逐件一致 |"),
    ("| 脚本门禁 | 372/372 一次通过（题数=段数、题型配额、句号越界、选项数、答案下标、解析引原句、数字越界、禁用套话） |",
     f"| 脚本门禁 | {tot_q}/{tot_q} 一次通过（题数=段数、题型配额、句号越界、选项数、答案下标、解析引原句、数字越界、禁用套话） |"),
    ("| 软件名 | 0 处（六份正文全文扫描 AutoCAD/SketchUp/Revit/PS/V-Ray 等） |",
     "| 软件名 | 0 处（七份正文全文扫描 AutoCAD/SketchUp/Revit/PS/V-Ray 等） |"),
    ("## 三、逐段明细（372 题）", f"## 三、逐段明细（{tot_q} 题）"),
]
for old, new in repls:
    assert old in t, old
    t = t.replace(old, new, 1)

row = (f"| 专业制图 | 61 | 61 | {n_dan} | {n_jian} | {aud['md_bytes']:,} | "
       f"`{aud['md_sha256'][:12]}` | {aud['time_ratio_min']*100:.0f}%—{aud['time_ratio_max']*100:.0f}% | "
       f"{aud['sent_min']}—{aud['sent_max']} 句 | `/apps/ss2archive/103/专业制图/随堂/` |")
anchor = ("| 景观设计基础 | 62 | 62 | 38 | 24 | 57,058 | `0e00f4f54fb2` | 35%—77% | 20—46 句 | "
          "`/apps/ss2archive/103/景观设计基础/随堂/` |\n")
assert anchor in t, "anchor row"
t = t.replace(anchor, anchor + row + "\n", 1)

sec = ["### 专业制图（61 题）", "", "| # | 段名 | 题型 | 时间点 | 句号 | 题干 |",
       "|---|---|---|---|---|---|"]
for i, x in enumerate(items, 1):
    stem = x["stem"].replace("|", "｜")
    sec.append(f"| {i} | {x['seg']} | {x['qtype']} | {x['t0']}–{x['t1']} | {x['sent_no']} | {stem} |")
sec.append("")
block = "\n".join(sec) + "\n"
anchor2 = "## 四、全课程随堂覆盖矩阵（2026-12-13 复核）"
assert anchor2 in t
t = t.replace(anchor2, block + anchor2, 1)

mx = "| 景观设计基础 | 62 | 62 | — | `/apps/ss2archive/103/景观设计基础/随堂/` | 齐（2026-12-18 新交付） |\n"
assert mx in t
t = t.replace(mx, mx + "| 专业制图 | 61 | 61 | — | `/apps/ss2archive/103/专业制图/随堂/` | 齐（2026-12-21 新交付） |\n", 1)

old_todo = "**装饰材料与构造**视频线未立项，随堂随视频线立项再产。"
new_todo = ("**专业制图**已于 2026-12-21 交付 61 题（种子 1＋B1 16＋B2 15＋B3 14＋B4 15＝61 段全成片，网盘 `随堂/`，SHA256 核对）；"
            "**装饰材料与构造**视频线未立项，随堂随视频线立项再产。")
assert old_todo in t
t = t.replace(old_todo, new_todo, 1)

MD.write_text(t, encoding="utf-8")
print("更新", MD.name, MD.stat().st_size, "B")
