# -*- coding: utf-8 -*-
"""模型制作随堂测验入账：CSV＋课程台账 MD（§2 行＋§6 变更记录）＋归档台账＋status_events。"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
CSV = ROOT / "课程课件完成情况台账_v1.csv"
LEDGER = ROOT / "课程课件完成情况台账_v1.md"
ARCH = ROOT / "文件存储与网盘归档台账_v1.md"
EV = ROOT / "_labs" / "status_events.json"
NAME = "模型制作"

mdp = ROOT / NAME / "随堂测验题_v1.md"
mfp = ROOT / NAME / "manifest_suitang.json"
ver = json.loads((ROOT / "_quiz_mz_archive_verify.json").read_text(encoding="utf-8"))
aud = json.loads((ROOT / "_quiz_mz_audit.json").read_text(encoding="utf-8"))
assert ver["pass"] and aud["pass"], (ver, aud)
MB = mdp.stat().st_size
MFB = mfp.stat().st_size
SHA = hashlib.sha256(mdp.read_bytes()).hexdigest()
assert SHA == aud["md_sha256"], "audit sha mismatch"
print("md", MB, SHA[:12], "manifest", MFB, "remote bytes", ver["verified_bytes"])

# ---------- CSV ----------
rows = list(csv.reader(CSV.open(encoding="utf-8-sig", newline="")))
out = [rows[0]]
for r in rows[1:]:
    if r and r[0] == NAME:
        assert len(r) == 12, len(r)
        assert "随堂" not in r[6], "r6 already has 随堂"
        assert "随堂" not in r[9], "r9 already has 随堂"
        r[6] = r[6] + (f"＋随堂 62 题（2026-12-21 交付：1 题/段，单选 38／简答 24，{MB:,} B，"
                       f"SHA256 {SHA[:12]}…，网盘 随堂/ 2 件）")
        r[8] = r[8].replace("＋考务 240 题＋", "＋考务 240 题＋随堂 62 题（2026-12-21）＋", 1)
        assert "随堂 62 题（2026-12-21）" in r[8]
        r[9] = r[9] + (f"；随堂 2 件（2026-12-21：随堂测验题_v1.md {MB:,} B＋manifest_suitang.json {MFB} B，"
                       "SHA256 下载回比一致）")
        r[10] = r[10] + "；/apps/ss2archive/103/模型制作/随堂/（随堂测验题_v1.md＋manifest_suitang.json）"
        r[11] = "2026-12-21（随堂测验 62 题交付：1 题/段，单选 38／简答 24，网盘 2 件 SHA256 核对；视频线 62/62 已于 12-19 收官）"
    out.append(r)
with CSV.open("w", encoding="utf-8", newline="") as f:
    csv.writer(f).writerows(out)
bad = [i for i, r in enumerate(out) if len(r) != 12]
print("CSV OK；列数异常行:", bad)

# ---------- 课程台账 MD：§2 行 ----------
t = LEDGER.read_text(encoding="utf-8-sig")
lines = t.splitlines()
hit = [i for i, ln in enumerate(lines) if ln.startswith("| **模型制作** |")]
assert len(hit) == 1, hit
i = hit[0]
cells = lines[i].split("|")
assert len(cells) == 10, len(cells)
assert "随堂" not in lines[i]
cells[6] = cells[6].rstrip() + ("；● **随堂 62 题（2026-12-21）**：1 题/段（单选 38／简答 24），"
                                f"正文 {MB:,} B，SHA256 `{SHA[:12]}`，网盘 `随堂/` 2 件回比一致 ")
cells[8] = cells[8].replace("＋考务 240 题＋", "＋考务 240 题＋随堂 62 题（2026-12-21）＋", 1)
assert "随堂 62 题（2026-12-21）" in cells[8]
lines[i] = "|".join(cells)
t = "\n".join(lines) + ("\n" if LEDGER.read_text(encoding="utf-8-sig").endswith("\n") else "")

# ---------- 课程台账 MD：§6 变更记录（最新行插到最上） ----------
anchor = "| 2026-12-21 | 模型制作（05420） | **台账订正：视频线 62/62 全课收官"
assert anchor in t
newrow = (
    "| 2026-12-21 | 模型制作（05420） | **随堂测验 62 题交付（1 题/段，单选 38／简答 24）** | "
    "① **出题**：62 段逐段 1 题，12 批并行子代理（每批 5—6 段，读 `topic`＋`audio/timing`＋`storyboard`），JSON 落 `runs/_quiz_mz/`；"
    "② **门禁**：`_quiz_validate.py mz` 62/62 问题 0 条（题型配额 38:24／句号 21—41／时间点占比 40.0%—69.8%／选项数/答案下标／解析引原句／阿拉伯数字与口播逐字／禁用套话）；"
    f"`_quiz_mz_audit.py` 62 节＋62 索引行，正文 {MB:,} B（SHA256 `{SHA[:12]}…`），零软件名、零套话、零英文缩写越界（CNC/CP3 系口播原有）；"
    "③ **归档**：`/apps/ss2archive/103/模型制作/随堂/` 2 件——`随堂测验题_v1.md`＋`manifest_suitang.json`（213 B），下载回比 SHA256 2/2 一致（52,847 B）；"
    "④ **统计表**：`随堂测验统计表_v1.md` 七门 433→**八门 495 题**（单选 303／简答 192；正文 363,293 B），§四 覆盖矩阵同步订正（装饰材料与构造 61 题已交付；补模型制作、专业效果图两行）；"
    "⑤ 台账 CSV/MD 双写、`_labs/status_events.json`、`_labs/103_课程情况统计表.md`（网盘根 7 件口径）同轮更新 | 本次提交（已 push origin/main） |\n")
lines = t.splitlines()
j = [k for k, ln in enumerate(lines) if ln.startswith(anchor)]
assert len(j) == 1, j
lines.insert(j[0], newrow.rstrip("\n"))
t = "\n".join(lines) + ("\n" if t.endswith("\n") else "")
LEDGER.write_text(t, encoding="utf-8")
print("课程台账 MD OK", LEDGER.stat().st_size, "B")

# ---------- 归档台账 ----------
a = ARCH.read_text(encoding="utf-8-sig")
block = ("> **2026-12-21 增量（模型制作随堂测验上线）**：`103/模型制作/随堂/` 2 件——"
         f"`随堂测验题_v1.md`（{MB:,} B，62 题＝1 题/段，单选 38＋简答 24；时间点取 `audio/timing_<段>.json` 句级起止；"
         "数字/术语与口播逐字一致；零软件名）＋"
         f"`manifest_suitang.json`（{MFB} B，SHA256）；远端下载回比对 SHA256 一致（2/2，52,847 B）。\n")
top = "> **2026-12-21 增量（专业效果图视频线 B2 批产归档，第五轮）**"
assert top in a
a = a.replace(top, block + top, 1)

old_recent = ("> 最近更新：2026-12-21（专业效果图视频线 B2 批产归档 16 件≈240.9 MB：final mp4 ×15＋manifest_B2_十五段.json，"
              "REMOTE_CHECK 16/16；token 610,882；前四轮见下）")
new_recent = ("> 最近更新：2026-12-21（模型制作随堂测验 62 题上线并归档 2 件/52,847 B，SHA256 核对一致；"
              "同日补录专业制图随堂 61 题明细行；专业效果图视频线 B2 批产归档 16 件≈240.9 MB，REMOTE_CHECK 16/16；token 610,882）")
assert old_recent in a
a = a.replace(old_recent, new_recent, 1)

al = a.splitlines()
k = [x for x, ln in enumerate(al) if ln.startswith("| 景观设计基础·随堂 |")]
assert len(k) == 1, k
rows_new = [
    ("| 模型制作·随堂 | `103/模型制作/随堂/` | 2 | 52 KB | "
     f"`随堂测验题_v1.md`（{MB:,} B，62 题＝1 题/段：单选 38＋简答 24；时间点取 `audio/timing_<段>.json` 句级起止；"
     "数字/术语与口播逐字一致；零软件名）＋"
     f"`manifest_suitang.json`（{MFB} B，SHA256）；远端下载回比对 SHA256 一致 | 2026-12-21 |"),
    ("| 专业制图·随堂 | `103/专业制图/随堂/` | 2 | 42 KB | "
     "`随堂测验题_v1.md`（41,973 B，61 题＝1 题/段：单选 37＋简答 24；时间点取 `audio/timing_<段>.json` 句级起止；"
     "数字/术语与口播逐字一致；零软件名）＋`manifest_suitang.json`（SHA256）；远端下载回比对 SHA256 一致 | 2026-12-21 |"),
]
for off, rw in enumerate(rows_new, 1):
    al.insert(k[0] + off, rw)
a = "\n".join(al) + ("\n" if a.endswith("\n") else "")

old_todo = "装饰材料与构造无视频线，随堂随视频线立项再产。"
new_todo = ("装饰材料与构造已于 2026-12-16 随视频线交付 61 题（网盘 `随堂/`）；"
            "模型制作已于 2026-12-21 交付 62 题（网盘 `随堂/`）；专业制图 61 题已于 2026-12-21 交付；"
            "余缺仅剩：现代设计史（66 题 vs 成片 82 段，待比对分段方案）、专业效果图（视频线在产 31/61，随堂待收官）。")
assert old_todo in a
a = a.replace(old_todo, new_todo, 1)
ARCH.write_text(a, encoding="utf-8")
print("归档台账 OK", ARCH.stat().st_size, "B")

# ---------- status_events ----------
ev = json.loads(EV.read_text(encoding="utf-8-sig"))
ev.append({
    "time": "2026-12-21",
    "event": ("模型制作（05420）随堂测验交付：全课 62 段成片（绪论 1＋12 章 61），每段 1 题，共 62 题"
              "（单选 38＋简答 24），正文 52,634 B，SHA256 518b3a0e27b4…；题源 runs/_quiz_mz/*.json，"
              "_quiz_lib 全量校验 62/62 零问题（时间点 40.0%—69.8%、句号 21—41、数字与口播一致、零软件名、零禁用语），"
              "_quiz_mz_audit.json 通过；装配 模型制作/随堂测验题_v1.md＋manifest_suitang.json（213 B）；"
              "网盘 /apps/ss2archive/103/模型制作/随堂/ 2 件/52,847 B，下载回比对 SHA256 全一致；"
              "随堂测验统计表扩为八门 495 题（单选 303／简答 192，正文 363,293 B）；"
              "课程台账 CSV/MD 双写（综合态补随堂 62、最近更新 12-21）、文件存储与网盘归档台账同步、"
              "_labs/103_课程情况统计表.md 重生成。"),
    "scope": "103/模型制作/随堂",
})
EV.write_text(json.dumps(ev, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("status_events OK", len(ev))
