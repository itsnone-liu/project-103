# -*- coding: utf-8 -*-
"""景观设计基础随堂测验入账：CSV＋归档台账＋status_events。"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
CSV = ROOT / "课程课件完成情况台账_v1.csv"
MD = ROOT / "文件存储与网盘归档台账_v1.md"
EV = ROOT / "_labs" / "status_events.json"
NAME = "景观设计基础"

mdp = ROOT / NAME / "随堂测验题_v1.md"
mfp = ROOT / NAME / "manifest_suitang.json"
ver = json.loads((ROOT / "_quiz_ls_archive_verify.json").read_text(encoding="utf-8"))
assert ver["pass"], ver
MB = mdp.stat().st_size
MFB = mfp.stat().st_size
SHA = hashlib.sha256(mdp.read_bytes()).hexdigest()
print("md", MB, SHA[:12], "manifest", MFB, "remote bytes", ver["verified_bytes"])

# ---------- CSV ----------
rows = list(csv.reader(CSV.open(encoding="utf-8-sig")))
out = [rows[0]]
for r in rows[1:]:
    if r and r[0] == NAME:
        assert len(r) == 12
        assert "随堂" not in r[6]
        r[6] = r[6] + (f"＋随堂62题（2026-12-18：1题/段，单选38＋简答24，{MB:,} B，"
                      f"SHA256 {SHA[:12]}…）")
        r[8] = r[8] + "；随堂 62 题已归档网盘 `随堂/`"
        old9 = r[9]
        assert old9.startswith("已归档 ")
        # 修正旧口径（336＋B3 152＋B4 162 未累加完整）：按明细逐项重算合法总数
        r[9] = ("已归档 652 件（2026-12-18：教材 5＋考务 10＋视频种子 6＋交接记录 1＋B1 十六段 162 件 331.1 MB"
                "＋B2 十五段 152 件 292.3 MB＋B3 十五段 152 件 273.5 MB＋B4 十六段 162 件 301.3 MB"
                "＋随堂 2 件 57,277 B）")
        r[10] = r[10] + "；/apps/ss2archive/103/景观设计基础/随堂/（随堂测验题_v1.md＋manifest_suitang.json）"
        r[11] = "2026-12-18（随堂 62 题归档；同日 B4 十六段批产出片＝全课 62/62 收官＋归档＋审片页 /lsv4.html）"
    out.append(r)
with CSV.open("w", encoding="utf-8", newline="") as f:
    csv.writer(f).writerows(out)
bad = [i for i, r in enumerate(out) if len(r) != 12]
print("CSV OK；列数异常行:", bad)

# ---------- 归档台账 ----------
t = MD.read_text(encoding="utf-8-sig")

block = ("> **2026-12-18 增量（景观设计基础随堂测验上线）**：`103/景观设计基础/随堂/` 2 件——"
         f"`随堂测验题_v1.md`（{MB:,} B，62 题＝1 题/段，单选 38＋简答 24；"
         "时间点取 `audio/timing_<段>.json` 句级起止；数字/术语与口播逐字一致；零软件名）＋"
         f"`manifest_suitang.json`（{MFB} B，SHA256）；远端下载回比对 SHA256 一致。\n")
top = "> **2026-12-17 增量（室内环境设计初步随堂测验上线）**"
assert top in t
t = t.replace(top, block + top, 1)

old_recent = ("> **最近更新：2026-12-17（室内环境设计初步随堂测验 62 题上线并归档 2 件/41,151 B，SHA256 核对一致；"
              "同日 B4 十六段视频归档，全课 62/62：163 件/350,936,987 B，远端逐件字节一致。"
              "上次：2026-12-17 室内 B3 十五段 153 件；2026-12-17 室内 B2 十五段 153 件）**")
new_recent = ("> **最近更新：2026-12-18（景观设计基础随堂测验 62 题上线并归档 2 件/57,277 B，SHA256 核对一致；"
              "同日 B4 十六段视频归档，全课 62/62：162 件/301.3 MB，远端逐件字节一致。"
              "上次：2026-12-17 室内环境设计初步随堂 2 件；2026-12-17 室内 B4 十六段 163 件）**")
assert old_recent in t
t = t.replace(old_recent, new_recent, 1)

big = ("| 景观设计基础 | `103/景观设计基础/` | 见分项 | 见分项 | "
       "教材与考务（读本 v1.0/v1.1＋配图 96 幅＋考纲/样卷/答案/题库 360 题）· 视频种子 6 · "
       "**B1 十六段 162 件 331.1 MB** · **B2 十五段 152 件 292.3 MB** · **B3 十五段 152 件 273.5 MB** · "
       "**B4 十六段 162 件 301.3 MB** · **随堂 2**（`随堂测验题_v1.md`＋`manifest_suitang.json`） | "
       "2026-12-18 随堂与 B4 逐件字节核对一致；全课 62/62 |\n")
anchor_big = "| 批量包（历史行，目录已两次迁移）"
assert anchor_big in t
t = t.replace(anchor_big, big + anchor_big, 1)

row = ("| 景观设计基础·随堂 | `103/景观设计基础/随堂/` | 2 | 56 KB | "
       f"`随堂测验题_v1.md`（{MB:,} B，62 题＝1 题/段：单选 38＋简答 24；"
       "时间点取 `audio/timing_<段>.json` 句级起止；数字/术语与口播逐字一致；零软件名）＋"
       f"`manifest_suitang.json`（{MFB} B，SHA256）；远端下载回比对 SHA256 一致 | 2026-12-18 |\n")
anchor_row = ("| 室内环境设计初步·随堂 | `103/室内环境设计初步/随堂/` | 2 | 40 KB | "
              "`随堂测验题_v1.md`（40,926 B，62 题＝1 题/段：单选 38＋简答 24；"
              "时间点取 `audio/timing_<段>.json` 句级起止；数字/术语与口播逐字一致；零软件名）＋"
              "`manifest_suitang.json`（225 B，SHA256）；远端下载回比对 SHA256 一致 | 2026-12-17 |\n")
assert anchor_row in t
t = t.replace(anchor_row, anchor_row + row, 1)

old_todo = ("2. **随堂缺口（2026-12-17 复核）**：计算机辅助设计、构成、设计表达、设计概论、室内环境设计初步五门已各补 62 题并归档"
            "（网盘 `随堂/`，SHA256 核对）；余缺：")
new_todo = ("2. **随堂缺口（2026-12-18 复核）**：计算机辅助设计、构成、设计表达、设计概论、室内环境设计初步、景观设计基础六门已各补 62 题并归档"
            "（网盘 `随堂/`，SHA256 核对）；余缺：")
assert old_todo in t
t = t.replace(old_todo, new_todo, 1)

MD.write_text(t, encoding="utf-8")
print("归档台账 OK", MD.stat().st_size, "B")

# ---------- status_events ----------
ev = json.loads(EV.read_text(encoding="utf-8-sig"))
ev.append({
    "time": "2026-12-18",
    "event": ("景观设计基础（13898·550106）随堂测验交付：全课 62 段成片（绪论 1＋12 章 61），每段 1 题，共 62 题"
              "（单选 38＋简答 24），正文 57,058 B，SHA256 0e00f4f54fb2…；题源 runs/_quiz_ls/*.json，"
              "_quiz_lib 全量校验 62/62 零问题（时间点 34.6%—76.5%、句号 20—46、数字与口播一致、零软件名、零禁用语），"
              "_quiz_ls_audit.json 通过；装配 景观设计基础/随堂测验题_v1.md＋manifest_suitang.json；"
              "网盘 /apps/ss2archive/103/景观设计基础/随堂/ 2 件/57,277 B，下载回比对 SHA256 全一致；"
              "统计表扩为六门 372 题，课程台账（已归档 652 件）与归档台账已更新。"),
    "scope": "103/景观设计基础/随堂",
})
EV.write_text(json.dumps(ev, ensure_ascii=False, indent=2), encoding="utf-8")
print("status_events OK", len(ev))
