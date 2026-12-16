# -*- coding: utf-8 -*-
"""_ine_update_ledgers_b4.py — B4 十六段出片后更新课程台账 MD/CSV、归档台账、状态事件（全课收官）。"""
import csv
import io
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
INE = ROOT / "室内环境设计初步"
STAGE = ROOT / "_archive_ine_b4_20261217"
ver = json.loads((ROOT / "_ine_b4_archive_verify.json").read_text(encoding="utf-8"))
cards = json.loads((INE / "_ine_b4_cards.json").read_text(encoding="utf-8"))
nfiles = ver["count"] + 1
nbytes = sum(p.stat().st_size for p in STAGE.rglob("*") if p.is_file())
tot_dur = sum(c["dur"] for c in cards)
tot_bytes = sum(c["bytes"] for c in cards)
min_dur = min(c["dur"] for c in cards)
max_dur = max(c["dur"] for c in cards)
tot_tok = sum(c["total"] for c in cards)
print("archive", nfiles, nbytes, "verified", ver["verified"], "token", tot_tok, tot_dur)

# ---------- 课程课件完成情况台账 MD ----------
p = ROOT / "课程课件完成情况台账_v1.md"
s = p.read_text(encoding="utf-8")

old = "| 有批量视频成片 | **17 门全量＋室内环境设计初步 B1+B2+B3 46 段在产**（2026-12-17 口径：18 门中 17 门均有批量成片，室内 46/62 在产；"
new = "| 有批量视频成片 | **18 门全量**（2026-12-17 口径：18 门中 18 门均有批量成片，室内 62/62 收官；"
assert old in s
s = s.replace(old, new, 1)

old = "室内环境设计初步 B1 16 段＋B2 15 段＋B3 15 段含种子 ine-3-02（2026-12-17，已计入 46/62 在产）"
new = "室内环境设计初步 B1 16 段＋B2 15 段＋B3 15 段＋B4 16 段含种子 ine-3-02（2026-12-17，已计入 62/62 收官）"
assert old in s
s = s.replace(old, new, 1)

old = "| 视频成片总量 | **984 段**（2026-12-17 逐课行合计：18 门中 17 门全量＋室内环境设计初步 B1 16＋B2 15＋B3 15 段；本次补计移动UI 43、CAD 62、设计概论 52（10→62）、装饰 61、室内 45；旧总览 721 段/13.79 GB 未含上述 263 段。"
new = "| 视频成片总量 | **1,000 段**（2026-12-17 逐课行合计：18 门全量＋室内环境设计初步 B1 16＋B2 15＋B3 15＋B4 16 段；本次补计移动UI 43、CAD 62、设计概论 52（10→62）、装饰 61、室内 61；旧总览 721 段/13.79 GB 未含上述 279 段。"
assert old in s
s = s.replace(old, new, 1)

old = "16 门方案口径实产 877 段，其中 15 门全量、室内环境设计初步 46/62 在产；全库 18 门视频合计 984 段＝16 门方案 877＋光与色彩 58＋环境心理 49"
new = "16 门方案口径实产 893 段，其中 16 门全量、室内环境设计初步 62/62 收官；全库 18 门视频合计 1,000 段＝16 门方案 893＋光与色彩 58＋环境心理 49"
assert old in s
s = s.replace(old, new, 1)

row_re = re.compile(r"^\| 室内环境设计初步 \| \*\*46\*\* .*? \|$", re.M)
new_row = (
    "| 室内环境设计初步 | **62** | **B1+B2+B3+B4 62/62 段（分段方案 v1，2026-12-16 立项）** | **100%（B1 16/16＋B2 15/15＋B3 15/15＋B4 16/16）** | "
    "**全课 62 段 2026-12-17 出齐并过审片页**：B1 绪论＋ch1—3 16 段（含种子 ine-3-02），B2 ch4—6 15 段，B3 ch7—9 15 段，B4 ch10—12 16 段（均 llmapi.pro gpt-6.2-sol 高推理）。"
    f"B4 成片 {min_dur:.2f}—{max_dur:.2f} s、合计 {tot_dur:,.2f} s、{tot_bytes/1e6:.1f} MB；每段 54 句、单层字幕、QA PASS、0 空白帧、y≥930 字幕带 0 墨迹；VLM 32/32 PASS；"
    f"B4 总 token {tot_tok:,}（全课四批合计 3,869,589）；逐段按阶段台账 `视频课件_B4_token台账.md`。网盘 `103/室内环境设计初步/视频课件/B4/` "
    f"{nfiles} 件（16 段各 8 资产＋meta/manifest＋批次清单）；审片页 /inev4.html。全课 62/62 收官 |"
)
s, n = row_re.subn(new_row, s, count=1)
assert n == 1, "§3 row not replaced"

anchor = "| 2026-12-17 | 室内环境设计初步（03820） | 视频 B3 十五段批产（llmapi.pro gpt-6.2-sol 高推理） |"
idx = s.find(anchor)
assert idx >= 0
eol = s.find("\n", idx)
new_log = (
    "| 2026-12-17 | 室内环境设计初步（03820） | 视频 B4 十六段批产（llmapi.pro gpt-6.2-sol 高推理，全课收官） | "
    f"① **批产**：ch10—12 共 16 段（ine-10-01—10-05、11-01—11-05、12-01—12-06），每段 54 句／单层 54 条字幕／成片 {min_dur:.2f}—{max_dur:.2f} s（合计 {tot_dur:,.2f} s／{tot_bytes/1e6:.1f} MB）。"
    "② **流程**：确定性 storyboard（0 tok，旁白人工定稿）→ CosyVoice v2 龙小淳 rate 0.92 整声 → decide A/B → codegen（web_2d）→ 4 分片渲染 → QA → mux。"
    "③ **门禁**：16/16 QA PASS／0 空白帧；`_ine_body_ink.py` 54 句逐句正文墨迹 empty=0；`_ine_bottom_ink.py` y≥930 字幕带 0 墨迹；VLM qwen3-vl-plus 审片 32/32 PASS；narration audit 16/16 PASS。"
    "④ **返工**：12-03 `y1 is not defined`、12-05 `t is not defined`，各 repair round 1 后重渲；10-03 样布面板上移、11-01 图板旋转位移 `-sy→-sh/2`、12-03 底部装饰退出字幕带、12-04 补第 28／37 句内容，均重渲（未新增 LLM 调用）。"
    f"⑤ **token**：B4 合计 {tot_tok:,}（decide 185,565＋codegen 474,365＋重试/修复 201,123，含 6 次重试）；逐段按阶段台账 `视频课件_B4_token台账.md`；全课四批合计 3,869,589。"
    f"⑥ **归档**：`/apps/ss2archive/103/室内环境设计初步/视频课件/B4/` 16 段×8 资产＋meta/manifest＋批次清单，共 {nfiles} 件／{nbytes:,} B；远端逐件字节复核 {ver['verified']}/{ver['count']} 一致。"
    "⑦ **审片页**：`/inev4.html`（16 播放器＋每段 4 帧＋token 台账）；全课 62/62 收官。 | 见本批提交 |"
)
s = s[:eol] + "\n" + new_log + s[eol:]
p.write_text(s, encoding="utf-8")
print("md patched")

# ---------- CSV ----------
p2 = ROOT / "课程课件完成情况台账_v1.csv"
raw = p2.read_text(encoding="utf-8-sig")
rows = list(csv.reader(io.StringIO(raw)))
for r in rows[1:]:
    if r and r[0] == "室内环境设计初步":
        r[4] = "62（B1 16＋B2 15＋B3 15＋B4 16：B4 16 sol high，2026-12-17）"
        r[5] = (f"B1+B2+B3+B4 62/62 收官（B1 绪论＋ch1—3 16 段；B2 ch4—6 15 段；B3 ch7—9 15 段；B4 ch10—12 16 段；"
                f"B4 {min_dur:.2f}—{max_dur:.2f} s，合计 {tot_dur:,.2f} s／{tot_bytes/1e6:.1f} MB，均 54 句/QA PASS/0 空白帧；VLM 32/32 PASS）；"
                f"B4 token {tot_tok:,}（全课四批 3,869,589）")
        r[8] = (f"读本＋教师手册＋配图96幅＋考务三件＋视频 B1 十六段＋B2 十五段＋B3 十五段＋B4 十六段"
                f"（B4 16 sol high，2026-12-17，合计 {tot_dur:,.2f} s）成稿；全课 62/62")
        r[9] = f"已归档 {331 + 153 + nfiles} 件（装配 6＋配图 2＋视频种子 7＋B1 163＋B2 153＋B3 153＋B4 {nfiles}，2026-12-17）"
        r[10] = "/apps/ss2archive/103/室内环境设计初步/（装配/＋配图96幅/＋视频课件/＋视频课件/B1/＋视频课件/B2/＋视频课件/B3/＋视频课件/B4/）"
        r[11] = "2026-12-17"
        break
else:
    raise SystemExit("CSV 室内 row not found")
out = io.StringIO()
w = csv.writer(out, lineterminator="\n")
w.writerows(rows)
p2.write_text("\ufeff" + out.getvalue(), encoding="utf-8")
print("csv patched")

# ---------- 文件存储与网盘归档台账 ----------
p3 = ROOT / "文件存储与网盘归档台账_v1.md"
s3 = p3.read_text(encoding="utf-8")
lines3 = s3.splitlines()
inc = (
    f"> **2026-12-17 增量（室内环境设计初步 B4 十六段视频归档，全课收官）**：`103/室内环境设计初步/视频课件/B4/` {nfiles} 件/{nbytes:,} B（约 {nbytes/1000000:.2f} MB）——"
    "16 段各 `final_<sid>.mp4`＋ass＋poster＋qa_sheet＋4 帧＋meta.json＋manifest.json，另根 batch_meta.json＋manifest_B4_十六段.json＋manifest.json；"
    f"逐件字节核对 {ver['verified']}/{ver['count']} 一致、缺失 0；本地 `runs/<sid>/` 保留供审片页播放。"
)
assert lines3[0].startswith("# ")
lines3.insert(1, inc)
lines3.insert(2, "")
for i, ln in enumerate(lines3):
    if ln.startswith("> **最近更新："):
        lines3[i] = ("> **最近更新：2026-12-17（室内环境设计初步 B4 十六段视频归档，全课 62/62："
                     f"{nfiles} 件/{nbytes:,} B，远端逐件字节一致。上次：2026-12-17 室内 B3 十五段 153 件；2026-12-17 室内 B2 十五段 153 件）**")
        break
else:
    raise SystemExit("storage 最近更新 line not found")
for i, ln in enumerate(lines3):
    if ln.startswith("| 室内环境设计初步 |"):
        lines3[i] = (f"| 室内环境设计初步 | `103/室内环境设计初步/` | 见分项 | 见分项 | "
                     "装配 6（读本 v1.0/v1.1＋教师手册 v1.0＋考纲/样卷/题库 v1）· 配图96幅 2（tar.gz＋manifest）· 视频种子 7 · "
                     f"**B1 十六段 163 件** · **B2 十五段 153 件** · **B3 十五段 153 件** · **B4 十六段 {nfiles} 件**（各 8 资产＋meta/manifest＋批次清单） | 2026-12-17 B4 逐件字节核对一致；全课 62/62 |")
        break
else:
    raise SystemExit("storage INE table row not found")
p3.write_text("\n".join(lines3) + "\n", encoding="utf-8")
print("storage ledger patched")

# ---------- status_events.json ----------
p4 = ROOT / "_labs" / "status_events.json"
data = json.loads(p4.read_text(encoding="utf-8"))
data.append({
    "time": "2026-12-17",
    "event": ("室内环境设计初步（03820）视频 B4 十六段出片并归档，全课 62/62 收官：第 10—12 章"
              "（ine-10-01—10-05、11-01—11-05、12-01—12-06），均 llmapi.pro gpt-6.2-sol 高推理；"
              f"成片 {min_dur:.2f}—{max_dur:.2f} s（合计 {tot_dur:,.2f} s／{tot_bytes/1e6:.1f} MB），"
              "54 句/段、单层字幕、QA PASS、0 空白帧；body-ink empty=0、y≥930 字幕带 0 墨迹；VLM 32/32 PASS。"
              f"B4 总 token {tot_tok:,}（decide 185,565＋codegen 474,365＋重试/修复 201,123，含 6 次重试），"
              "逐段台账 视频课件_B4_token台账.md；全课四批合计 3,869,589。网盘 "
              f"/apps/ss2archive/103/室内环境设计初步/视频课件/B4/ {nfiles} 件/{nbytes:,} B，"
              "远端逐件字节核对一致；审片页 /inev4.html。全课 62/62 收官。"),
    "scope": "103/室内环境设计初步/视频线",
})
p4.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("status events patched", len(data))
