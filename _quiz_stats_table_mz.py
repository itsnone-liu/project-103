# -*- coding: utf-8 -*-
"""把模型制作 62 题并入《随堂测验统计表_v1.md》（七门 433 题 → 八门 495 题），
并订正 §四 覆盖矩阵两处过时行（装饰材料与构造已交付 61 题；补模型制作、专业效果图两行）。"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
from _quiz_lib import validate  # noqa: E402

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
MD = ROOT / "随堂测验统计表_v1.md"

items, probs = validate("mz")
assert not probs, probs
aud = json.loads((ROOT / "_quiz_mz_audit.json").read_text(encoding="utf-8"))
assert aud["pass"] and aud["questions"] == 62, aud

t = MD.read_text(encoding="utf-8")
n_dan, n_jian = aud["dan"], aud["jian"]
tot_bytes = 310659 + aud["md_bytes"]
tot_q = 433 + 62

repls = [
    ("＋2026-12-21 专业制图 61 题＋其余课程随堂存量复核（逐份下载数题）。",
     "＋2026-12-21 专业制图 61 题、模型制作 62 题＋其余课程随堂存量复核（逐份下载数题）。"),
    ("## 一、总览（本次七门）", "## 一、总览（本次八门）"),
    ("| 交付课程 | **7 门**（计算机辅助设计／构成／设计表达／设计概论／室内环境设计初步／景观设计基础／专业制图） |",
     "| 交付课程 | **8 门**（计算机辅助设计／构成／设计表达／设计概论／室内环境设计初步／景观设计基础／专业制图／模型制作） |"),
    ("| 题数 | **433/433**（62×6＋61） |", "| 题数 | **495/495**（62×6＋61＋62） |"),
    ("| 题型 | 单选 **265** ／ 简答 **168**（61:39） |",
     f"| 题型 | 单选 **{265 + n_dan}** ／ 简答 **{168 + n_jian}**（61:39） |"),
    ("| 正文总字节 | **310,659 B**（7 份 md） |", f"| 正文总字节 | **{tot_bytes:,} B**（8 份 md） |"),
    ("| 归档件 | 14 件（7 md＋7 manifest）／远端 SHA256 逐件一致 |",
     "| 归档件 | 16 件（8 md＋8 manifest）／远端 SHA256 逐件一致 |"),
    ("| 脚本门禁 | 433/433 一次通过（题数=段数、题型配额、句号越界、选项数、答案下标、解析引原句、数字越界、禁用套话） |",
     f"| 脚本门禁 | {tot_q}/{tot_q} 一次通过（题数=段数、题型配额、句号越界、选项数、答案下标、解析引原句、数字越界、禁用套话） |"),
    ("| 软件名 | 0 处（七份正文全文扫描 AutoCAD/SketchUp/Revit/PS/V-Ray 等） |",
     "| 软件名 | 0 处（八份正文全文扫描 AutoCAD/SketchUp/Revit/PS/V-Ray 等） |"),
    ("## 三、逐段明细（433 题）", f"## 三、逐段明细（{tot_q} 题）"),
]
for old, new in repls:
    assert old in t, old
    t = t.replace(old, new, 1)

row = (f"| 模型制作 | 62 | 62 | {n_dan} | {n_jian} | {aud['md_bytes']:,} | "
       f"`{aud['md_sha256'][:12]}` | {aud['time_ratio_min']*100:.0f}%—{aud['time_ratio_max']*100:.0f}% | "
       f"{aud['sent_min']}—{aud['sent_max']} 句 | `/apps/ss2archive/103/模型制作/随堂/` |")
anchor = ("| 专业制图 | 61 | 61 | 37 | 24 | 41,973 | `48b38e8c1f64` | 23%—83% | 14—47 句 | "
          "`/apps/ss2archive/103/专业制图/随堂/` |\n")
assert anchor in t, "anchor row"
t = t.replace(anchor, anchor + row + "\n", 1)

sec = ["### 模型制作（62 题）", "", "| # | 段名 | 题型 | 时间点 | 句号 | 题干 |",
       "|---|---|---|---|---|---|"]
for i, x in enumerate(items, 1):
    stem = x["stem"].replace("|", "｜")
    sec.append(f"| {i} | {x['seg']} | {x['qtype']} | {x['t0']}–{x['t1']} | {x['sent_no']} | {stem} |")
sec.append("")
block = "\n".join(sec) + "\n"
anchor2 = "## 四、全课程随堂覆盖矩阵（2026-12-13 复核）"
assert anchor2 in t
t = t.replace(anchor2, block + "## 四、全课程随堂覆盖矩阵（2026-12-21 复核）", 1)

# §四 矩阵：订正两处过时行 + 补两行
old_zsg = "| 装饰材料与构造 | 无视频线 | — | — | — | 待产 |"
new_zsg = ("| 装饰材料与构造 | 61 | 61 | — | `/apps/ss2archive/103/装饰材料与构造/随堂/` | "
           "齐（2026-12-16 随视频线交付） |")
assert old_zsg in t
t = t.replace(old_zsg, new_zsg, 1)

mx_anchor = ("| 专业制图 | 61 | 61 | — | `/apps/ss2archive/103/专业制图/随堂/` | 齐（2026-12-21 新交付） |\n")
assert mx_anchor in t
mx_new = (mx_anchor
          + "| 模型制作 | 62 | 62 | — | `/apps/ss2archive/103/模型制作/随堂/` | 齐（2026-12-21 新交付） |\n"
          + "| 专业效果图 | 31/61 | 0 | — | — | 待产（视频线在产 31/61，余 B3 15＋B4 15＝30 段） |\n")
t = t.replace(mx_anchor, mx_new, 1)

old_todo = "**装饰材料与构造**视频线未立项，随堂随视频线立项再产。"
new_todo = ("**模型制作**已于 2026-12-21 交付 62 题（种子 1＋B1 16＋B2 15＋B3 14＋B4 16＝62 段全成片，网盘 `随堂/`，SHA256 核对）；"
            "**装饰材料与构造**已于 2026-12-16 随视频线交付 61 题（网盘 `随堂/`）；"
            "**专业效果图**视频线在产 31/61（余 B3 15＋B4 15＝30 段），随堂待视频线收官后按 61 段补齐。")
assert old_todo in t
t = t.replace(old_todo, new_todo, 1)

MD.write_text(t, encoding="utf-8")
print("更新", MD.name, MD.stat().st_size, "B")
