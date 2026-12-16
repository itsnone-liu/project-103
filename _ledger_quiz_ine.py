# -*- coding: utf-8 -*-
"""室内环境设计初步随堂测验入账：CSV＋归档台账＋status_events。"""
import csv
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
CSV = ROOT / "课程课件完成情况台账_v1.csv"
MD = ROOT / "文件存储与网盘归档台账_v1.md"
EV = ROOT / "_labs" / "status_events.json"

rows = list(csv.reader(CSV.open(encoding="utf-8-sig")))
out = [rows[0]]
for r in rows[1:]:
    if r and r[0] == "室内环境设计初步":
        assert len(r) == 12
        assert "随堂" not in r[6]
        r[8] = r[8] + "；随堂 62 题已归档网盘 `随堂/`"
        r[6] = r[6] + "＋随堂62题（2026-12-17：1题/段，单选38＋简答24，40,926 B，SHA256 187092252d3e…）"
        r[9] = r[9].replace("已归档 647 件", "已归档 649 件")
        r[9] = r[9] + "＋随堂 2 件（41,151 B，2026-12-17）"
        r[10] = r[10].replace("/B4/）", "/B4/＋随堂/）")
        r[11] = "2026-12-17（随堂 62 题归档）"
    out.append(r)
with CSV.open("w", encoding="utf-8", newline="") as f:
    csv.writer(f).writerows(out)
bad = [i for i, r in enumerate(out) if len(r) != 12]
print("CSV OK；列数异常行:", bad)

t = MD.read_text(encoding="utf-8-sig")
top = "> **2026-12-15 增量（设计概论随堂测验上线）**"
assert top in t
add = ("> **2026-12-17 增量（室内环境设计初步随堂测验上线）**：`103/室内环境设计初步/随堂/` 2 件——"
       "`随堂测验题_v1.md`（40,926 B，62 题＝1 题/段，单选 38＋简答 24；时间点取 `audio/timing_<段>.json` 句级起止；"
       "数字/术语与口播逐字一致；零软件名）＋`manifest_suitang.json`（225 B，SHA256）；远端下载回比对 SHA256 一致。\n")
t = t.replace(top, add + top, 1)

row = ("| 室内环境设计初步·随堂 | `103/室内环境设计初步/随堂/` | 2 | 40 KB | "
       "`随堂测验题_v1.md`（40,926 B，62 题＝1 题/段：单选 38＋简答 24；时间点取 `audio/timing_<段>.json` 句级起止；"
       "数字/术语与口播逐字一致；零软件名）＋`manifest_suitang.json`（225 B，SHA256）；远端下载回比对 SHA256 一致 | 2026-12-17 |\n")
anchor = ("| 设计概论·随堂 | `103/设计概论/随堂/` | 2 | 39 KB | "
          "`随堂测验题_v1.md`（39,241 B，62 题＝1 题/段：单选 38＋简答 24；时间点取 `audio/timing_<段>.json` 句级起止；"
          "数字/术语与口播逐字一致；零软件名）＋`manifest_suitang.json`（215 B，SHA256）；远端下载回比对 SHA256 一致 | 2026-12-15 |\n")
assert anchor in t
t = t.replace(anchor, anchor + row, 1)

old_row = ("| 室内环境设计初步 | `103/室内环境设计初步/` | 见分项 | 见分项 | "
           "装配 6（读本 v1.0/v1.1＋教师手册 v1.0＋考纲/样卷/题库 v1）· 配图96幅 2（tar.gz＋manifest）· 视频种子 7 · "
           "**B1 十六段 163 件** · **B2 十五段 153 件** · **B3 十五段 153 件** · **B4 十六段 163 件**"
           "（各 8 资产＋meta/manifest＋批次清单） | 2026-12-17 B4 逐件字节核对一致；全课 62/62 |")
new_row = ("| 室内环境设计初步 | `103/室内环境设计初步/` | 见分项 | 见分项 | "
           "装配 6（读本 v1.0/v1.1＋教师手册 v1.0＋考纲/样卷/题库 v1）· 配图96幅 2（tar.gz＋manifest）· 视频种子 7 · "
           "**B1 十六段 163 件** · **B2 十五段 153 件** · **B3 十五段 153 件** · **B4 十六段 163 件** · **随堂 2**"
           "（`随堂测验题_v1.md`＋`manifest_suitang.json`） | 2026-12-17 随堂与 B4 逐件字节核对一致；全课 62/62 |")
assert old_row in t
t = t.replace(old_row, new_row, 1)

old_todo = ("2. **随堂缺口（2026-12-15 复核）**：计算机辅助设计、构成、设计表达、设计概论四门已各补 62 题并归档"
            "（网盘 `随堂/`，SHA256 核对）；余缺：")
new_todo = ("2. **随堂缺口（2026-12-17 复核）**：计算机辅助设计、构成、设计表达、设计概论、室内环境设计初步五门已各补 62 题并归档"
            "（网盘 `随堂/`，SHA256 核对）；余缺：")
assert old_todo in t
t = t.replace(old_todo, new_todo, 1)

old_top = "> **最近更新：2026-12-17（室内环境设计初步 B4 十六段视频归档，全课 62/62：163 件/350,936,987 B，远端逐件字节一致。上次：2026-12-17 室内 B3 十五段 153 件；2026-12-17 室内 B2 十五段 153 件）**"
new_top = ("> **最近更新：2026-12-17（室内环境设计初步随堂测验 62 题上线并归档 2 件/41,151 B，SHA256 核对一致；"
           "同日 B4 十六段视频归档，全课 62/62：163 件/350,936,987 B，远端逐件字节一致。"
           "上次：2026-12-17 室内 B3 十五段 153 件；2026-12-17 室内 B2 十五段 153 件）**")
assert old_top in t
t = t.replace(old_top, new_top, 1)
MD.write_text(t, encoding="utf-8")
print("归档台账 OK")

ev = json.loads(EV.read_text(encoding="utf-8-sig"))
ev.append({
    "time": "2026-12-17",
    "event": "室内环境设计初步（03820）随堂测验交付：B1—B4 全部成片 62 段，每段 1 题，共 62 题"
             "（单选 38＋简答 24），正文 40,926 B，SHA256 187092252d3e…；题源 runs/_quiz_ine/*.json，"
             "_quiz_lib 全量校验 62/62 零问题（时间点 20.5%—82.7%、句号 12—47、数字与口播一致、零软件名、零禁用语），"
             "_quiz_ine_audit.json 通过；装配 室内环境设计初步/随堂测验题_v1.md，manifest_suitang.json；"
             "网盘 /apps/ss2archive/103/室内环境设计初步/随堂/ 2 件/41,151 B，下载回比对 SHA256 全一致；"
             "统计表扩为五门 310 题，课程台账与归档台账已更新。",
    "scope": "103/室内环境设计初步/随堂",
})
EV.write_text(json.dumps(ev, ensure_ascii=False, indent=2), encoding="utf-8")
print("status_events OK", len(ev))
