# -*- coding: utf-8 -*-
"""_ine_update_ledgers.py — B1 十六段出片后更新课程台账 MD/CSV、归档台账、状态事件。"""
import csv
import io
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
STAGE = ROOT / "_archive_ine_b1_20261216"
ver = json.loads((ROOT / "_ine_b1_archive_verify.json").read_text(encoding="utf-8"))
nfiles = ver["count"] + 1  # 含根 manifest.json
nbytes = sum(p.stat().st_size for p in STAGE.rglob("*") if p.is_file())
print("archive", nfiles, nbytes, "verified", ver["verified"])

# ---------- 课程课件完成情况台账 MD ----------
p = ROOT / "课程课件完成情况台账_v1.md"
s = p.read_text(encoding="utf-8")

old = "| 有批量视频成片 | **17 门**（2026-12-16 口径：18 门中除室内环境设计初步 1/62 在产外，其余 17 门均有批量成片；"
new = "| 有批量视频成片 | **17 门全量＋室内环境设计初步 B1 16 段在产**（2026-12-16 口径：18 门中 17 门均有批量成片，室内 16/62 在产；"
assert old in s
s = s.replace(old, new, 1)

old = "室内环境设计初步种子 1 段（ine-3-02，2026-12-16，已计入 1/62 在产）"
new = "室内环境设计初步 B1 16 段含种子 ine-3-02（2026-12-16，已计入 16/62 在产）"
assert old in s
s = s.replace(old, new, 1)

old = "| 视频成片总量 | **939 段**（2026-12-16 逐课行合计：18 门中 17 门全量＋室内环境设计初步 1 段；本次补计移动UI 43、CAD 62、设计概论 52（10→62）、装饰 61；旧总览 721 段/13.79 GB 未含上述 218 段。"
new = "| 视频成片总量 | **954 段**（2026-12-16 逐课行合计：18 门中 17 门全量＋室内环境设计初步 B1 16 段；本次补计移动UI 43、CAD 62、设计概论 52（10→62）、装饰 61、室内 15；旧总览 721 段/13.79 GB 未含上述 233 段。"
assert old in s
s = s.replace(old, new, 1)

old = "16 门方案口径实产 832 段，其中 15 门全量、室内环境设计初步 1/62 在产；全库 18 门视频合计 939 段＝16 门方案 832＋光与色彩 58＋环境心理 49"
new = "16 门方案口径实产 847 段，其中 15 门全量、室内环境设计初步 16/62 在产；全库 18 门视频合计 954 段＝16 门方案 847＋光与色彩 58＋环境心理 49"
assert old in s
s = s.replace(old, new, 1)

old = "● **视频课件种子 1 ine-3-02 出片（2026-12-16，astra 6.3 高推理）**：312.67 s／54 句／1,470 字／QA PASS／0 空白帧、图 3-2＋图 3-6 对证在位；分段方案 v1（62 段）＋参考库 v1＋ine profile v1 落库，审片页 `/inev.html` |"
new = ("● **视频课件 B1 十六段出齐（2026-12-16）**：绪论＋ch1—3（ine-00、1-01—1-05、2-01—2-05、3-01—3-05），15 段 llmapi.pro gpt-6.2-sol 高推理＋种子 ine-3-02（astra 6.3）；"
       "成片 295.38—317.92 s（合计 4,918.52 s／250.9 MB），每段 54 句／单层 54 条字幕／QA PASS／0 空白帧／y≥930 字幕带 0 墨迹；VLM 联系表审片 32/32 PASS；"
       "按阶段 token 1,144,643（含种子 storyboard 8,726）；审片页 `/inev.html`（16 播放器＋4 帧/段）；全课 16/62，B2—B4 46 段待批产 |")
assert old in s
s = s.replace(old, new, 1)

row_re = re.compile(r"^\| 室内环境设计初步 \| \*\*1\*\* .*? \|$", re.M)
new_row = (
    "| 室内环境设计初步 | **16** | **B1 16/62 段（分段方案 v1，2026-12-16 立项）** | **26%（B1 16/16）** | "
    "**B1 十六段 2026-12-16 出齐并过审片页**：绪论＋ch1—3（ine-00、1-01—1-05、2-01—2-05、3-01—3-05，含种子 ine-3-02）。"
    "15 段 llmapi.pro gpt-6.2-sol 高推理（decide＋codegen），种子 astra 6.3；成片 295.38—317.92 s、合计 4,918.52 s、250.9 MB；"
    "每段 54 句、单层字幕、QA PASS、0 空白帧、y≥930 字幕带 0 墨迹；VLM 审片 32/32 PASS；总 token 1,144,643（含种子 storyboard 8,726；不含种子 1,135,917）；"
    "逐段按阶段 token 台账 `视频课件_B1_token台账.md`。网盘 `103/室内环境设计初步/视频课件/B1/` 163 件（16 段各 8 资产＋meta/manifest＋批次清单）；"
    "审片页 /inev.html。B2 ch4—6 15／B3 ch7—9 15／B4 ch10—12 16 待批产 |"
)
s, n = row_re.subn(new_row, s, count=1)
assert n == 1, "§3 row not replaced"

anchor = "| 2026-12-16 | 室内环境设计初步（03820） | 自编教材工程·读本＋教师手册双册成稿 |"
idx = s.find(anchor)
assert idx >= 0
eol = s.find("\n", idx)
new_log = (
    "| 2026-12-16 | 室内环境设计初步（03820） | 视频 B1 十六段批产（llmapi.pro gpt-6.2-sol 高推理） | "
    "① **批产**：绪论＋ch1—3 共 16 段（ine-00、1-01—1-05、2-01—2-05、3-01—3-05），15 段新制＋种子 ine-3-02；每段 54 句／单层 54 条字幕／成片 295.38—317.92 s（合计 4,918.52 s／250.9 MB）。"
    "② **流程**：确定性 storyboard（0 tok，旁白人工定稿）→ CosyVoice v2 龙小淳 rate 0.92 整声（290—330 s 门禁）→ decide A/B → codegen（web_2d）→ 4 分片渲染 → QA → mux。"
    "③ **门禁**：16/16 QA PASS／0 空白帧；`_ine_body_ink.py` 54 句逐句正文墨迹 empty=0；`_ine_bottom_ink.py` y≥930 字幕带 max 0.25% 以下、多数 0.00%；VLM qwen3-vl-plus 审片 32/32 PASS；`_ine_check_topic.py` 16/16 PASS（54 句、1,420—1,470 字、禁语 0、软件名 0）。"
    "④ **返工**：1-02 subtitle_gate 重试；1-04 删字幕带绘制＋边界收口重渲；1-05 卡片出界修复；2-01 两处句间空白（fade-out 终点）修复；2-02 renderFrame `rewrite is not defined` 触发 repair 1 轮后重渲；2-03 drawBackground 覆盖顺序＋分场索引错位（句 40/41/49 空白）修复；2-04 圆圈/红线重叠修复；3-04 底部字幕带越界＋装饰纹修复；3-05 repair 后 `x is not defined` 人工修复重渲。"
    "⑤ **token**：B1 合计 1,144,643（decide A 114,009＋decide B 59,722＋codegen 596,535＋重试/修复 365,651＋种子 storyboard 8,726）；逐段按阶段台账 `视频课件_B1_token台账.md`。"
    f"⑥ **归档**：`/apps/ss2archive/103/室内环境设计初步/视频课件/B1/` 16 段×8 资产＋meta/manifest＋批次清单，共 {nfiles} 件／{nbytes:,} B；远端逐件字节复核 {ver['verified']}/{ver['count']} 一致。"
    "⑦ **审片页**：`/inev.html`（16 播放器＋每段 4 帧＋token 台账）；总入口链接更新。 | 见本批提交 |"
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
        r[4] = "16（B1 十六段：15 sol high＋1 astra 种子，2026-12-16）"
        r[5] = "B1 16/62 完成（绪论＋ch1—3：ine-00／1-01—1-05／2-01—2-05／3-01—3-05；295.38—317.92 s，合计 4,918.52 s／250.9 MB，均 54 句/QA PASS/0 空白帧；VLM 32/32 PASS）；总 token 1,144,643；B2 ch4—6 15／B3 ch7—9 15／B4 ch10—12 16 待批产"
        r[8] = "读本＋教师手册＋配图96幅＋考务三件＋视频 B1 十六段（15 sol high＋1 astra 种子，2026-12-16，合计 4,918.52 s）成稿"
        r[9] = f"已归档 {15 + nfiles} 件（装配 6＋配图 2＋视频种子 7＋B1 {nfiles}，2026-12-16）"
        r[10] = "/apps/ss2archive/103/室内环境设计初步/（装配/＋配图96幅/＋视频课件/＋视频课件/B1/）"
        r[11] = "2026-12-16"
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
    f"> **2026-12-16 增量（室内环境设计初步 B1 十六段视频归档）**：`103/室内环境设计初步/视频课件/B1/` {nfiles} 件/{nbytes:,} B（约 {nbytes/1000000:.2f} MB）——"
    "16 段各 `final_<sid>.mp4`＋ass＋poster＋qa_sheet＋4 帧＋meta.json＋manifest.json，另根 batch_meta.json＋manifest_B1_十六段.json＋manifest.json；"
    f"逐件字节核对 {ver['verified']}/{ver['count']} 一致、缺失 0；本地 `runs/<sid>/` 保留供审片页播放。"
)
assert lines3[0].startswith("# ")
lines3.insert(1, inc)
lines3.insert(2, "")
for i, ln in enumerate(lines3):
    if ln.startswith("> **最近更新："):
        lines3[i] = ("> **最近更新：2026-12-16（室内环境设计初步 B1 十六段视频归档："
                     f"{nfiles} 件/{nbytes:,} B，远端字节与 MD5 逐件一致。上次：2026-12-16 室内视频种子 ine-3-02 归档 7 件；2026-12-15 设计概论随堂测验上线）**")
        break
else:
    raise SystemExit("storage 最近更新 line not found")
# add table row before 批量包
for i, ln in enumerate(lines3):
    if ln.startswith("| 批量包（历史行"):
        newrow = (f"| 室内环境设计初步 | `103/室内环境设计初步/` | 见分项 | 见分项 | "
                  "装配 6（读本 v1.0/v1.1＋教师手册 v1.0＋考纲/样卷/题库 v1）· 配图96幅 2（tar.gz＋manifest）· 视频种子 7 · "
                  f"**B1 十六段 {nfiles} 件**（16 段各 8 资产＋meta/manifest＋批次清单） | 2026-12-16 B1 逐件字节核对一致 |")
        lines3.insert(i, newrow)
        break
else:
    raise SystemExit("storage table anchor not found")
p3.write_text("\n".join(lines3) + "\n", encoding="utf-8")
print("storage ledger patched")

# ---------- status_events.json ----------
p4 = ROOT / "_labs" / "status_events.json"
data = json.loads(p4.read_text(encoding="utf-8"))
data.append({
    "time": "2026-12-16",
    "event": ("室内环境设计初步（03820）视频 B1 十六段出片并归档：绪论＋ch1—3（ine-00、1-01—1-05、2-01—2-05、3-01—3-05），"
              "15 段 llmapi.pro gpt-6.2-sol 高推理＋种子 ine-3-02（astra 6.3）；成片 295.38—317.92 s（合计 4,918.52 s／250.9 MB），"
              "54 句/段、单层字幕、QA PASS、0 空白帧；body-ink empty=0、y≥930 字幕带 0 墨迹；VLM 32/32 PASS。"
              "B1 总 token 1,144,643（decide A 114,009＋decide B 59,722＋codegen 596,535＋重试/修复 365,651＋种子 storyboard 8,726），"
              "逐段台账 视频课件_B1_token台账.md。网盘 /apps/ss2archive/103/室内环境设计初步/视频课件/B1/ "
              f"{nfiles} 件/{nbytes:,} B，远端逐件字节核对一致；审片页 /inev.html 扩为 16 播放器。全课 16/62，B2—B4 46 段待批产。"),
    "scope": "103/室内环境设计初步/视频线",
})
p4.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("status events patched", len(data))
