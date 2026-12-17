# -*- coding: utf-8 -*-
"""_ls_b3_ledger.py — B3 十五段交付后回填四本台账。

1. 课程课件完成情况台账_v1.md（§3 视频表 景观设计基础行 32→46＋§6 变更记录追加一行）
2. 课程课件完成情况台账_v1.csv（同口径一行）
3. 交接记录_景观设计基础_v1.md（新增 §10《B3 批产交付》）
4. 文件存储与网盘归档台账_v1.md（追加 2026-12-18 B3 增量段）
"""
import csv
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
LS = ROOT / "景观设计基础"
STAGE = ROOT / "_archive_ls_b3_20261218"
SPEC = json.loads((LS / "_ls_b3_spec.json").read_text(encoding="utf-8"))
SIDS = [s["seg"] for s in SPEC["segments"]]
AUD = {d["seg"]: d for d in json.loads((LS / "_ls_b3_audit.json").read_text(encoding="utf-8"))}
CARDS = json.loads((LS / "_ls_b3_cards.json").read_text(encoding="utf-8"))

tot_dur = sum(AUD[s]["final_dur"] for s in SIDS)
tot_bytes = sum(AUD[s]["final_bytes"] for s in SIDS)
tot_tok = sum(AUD[s]["tokens_total"] for s in SIDS)
dmin = min(AUD[s]["final_dur"] for s in SIDS)
dmax = max(AUD[s]["final_dur"] for s in SIDS)
mb = tot_bytes / 1e6

# 归档件数／字节（15 段各 10 件＋根 2 件）
up_files = []
for s in SIDS:
    d = STAGE / s
    for f in d.iterdir():
        up_files.append(f)
for name in ("batch_meta.json", "manifest_B3_十五段.json"):
    up_files.append(STAGE / name)
N_FILES = len(up_files)
UP_BYTES = sum(f.stat().st_size for f in up_files)
# 分阶段 token
stages = {}
for s in SIDS:
    for k, v in AUD[s]["tokens_by_stage"].items():
        stages[k] = stages.get(k, 0) + v
tok_dec = sum(v for k, v in stages.items() if k.startswith("decide"))
tok_code = stages.get("codegen", 0)
tok_retry = sum(v for k, v in stages.items() if "retry" in k or "repair" in k)
tok_sb = stages.get("storyboard", 0)

# 返工一句话（生产结束后按 _lsb3_repairs.md 填）
REWORK = (
    "字幕带静态门禁就地重生成 6 段、渲染前探针定点修复 6 次／5 段（ls-7-01 两轮）、管道 repair 1 次（ls-9-02 资产路径 `code/code/assets`）；"
    "渲染后墨迹复核返工 **9 段重渲**（ls-7-01 scene 号 0/1-based 错位致句 1 全空；ls-7-05 六字卡 reveal 起点晚于场景致句 20 全白；"
    "ls-9-02 sceneFour 本地 idx 致句 32—42 空页＋y=1028 进度线压字幕带；ls-9-03 sectionTransition 淡出归零致每节后长段全白＋bottomDecor 压字幕带＋面板 h 溢出；"
    "ls-8-04／8-05 多屏越界与 idx 守卫错位＋句 50 死代码；ls-8-01 句 19 墨迹 1.11%；ls-9-04 三处分支缺口），"
    "另清禁语 2 段（ls-9-01「复习抓手」→「复习要点」、ls-9-03「层次与氛围」→「层次与重点」）；"
    "终态 15 段×54 句墨迹扫描 empty=0／bottom=0、文字探针 3,042 帧 bad=0 errs=0"
)

B3_BLOCK = (
    f"**B3 十五段 2026-12-18 出齐**（ch7—9：ls-7-01—7-05／8-01—8-05／9-01—9-05，其中 **ls-7-03 为种子统一重做版**；"
    f"llmapi.pro `gpt-6.2-sol` 高推理；GPU 硬编码 h264_nvenc 无回退）：成片 {dmin:.2f}—{dmax:.2f} s（合计 {tot_dur:.2f} s）／{mb:.1f} MB；"
    f"每段 54 句、单层 54 条字幕、QA 15/15 PASS、0 空白帧、y≥930 字幕带 0 墨迹、正文墨迹 empty=0、VLM 审片 30/30 PASS；"
    f"token {tot_tok:,}（脚本 {tok_sb:,}／decide {tok_dec:,}／codegen {tok_code:,}／重试修复 {tok_retry:,}／配音剪辑 0）；"
    "**本批口径沿用 B2**：sol 高推理＋NVENC＋默认语速 `P103_RATE_BASE=0`＋时长门禁 280—330 s＋文字探针渲染前硬门禁；"
    "按用户「增加字数」把字数窗 1,420—1,490 抬到 **1,460—1,520**（实测 1,472—1,496 字 → 295.23—311.64 s）；"
    "**种子 ls-7-03 统一重做**：① 对证图 7-4／7-5 改「完整原图不裁切＋同屏局部放大窗（约 1.8×）」；② 下渗率 12.5 mm/h 与 24 h 排空拆第 35／36 两句两屏；"
    f"返工：{REWORK}；"
    f"审片页 http://199.68.217.229:8861/lsv3.html ；网盘 `103/景观设计基础/视频课件/B3/`（15 段各 10 件＋根 batch_meta／manifest，"
    f"{N_FILES} 件／{UP_BYTES/1e6:.1f} MB）；逐段 token 台账 `视频课件_B3_token台账.md`＋交付摘要 `视频课件_B3_交付摘要.md`。"
)

# ---------- 1. 台账 MD ----------
p = ROOT / "课程课件完成情况台账_v1.md"
s = p.read_text(encoding="utf-8")
assert s.count("> 最近更新：2026-12-18") == 1

old_head = ("| 景观设计基础 | **32** | **62 段（分段方案 v1，2026-12-17 立项：绪论 1＋ch1—11 各 5＋ch12 6）** | "
            "**52%（32/62＝种子 1＋B1 16＋B2 15）** | **B2 十五段 2026-12-18 出齐**")
new_head = ("| 景观设计基础 | **46** | **62 段（分段方案 v1，2026-12-17 立项：绪论 1＋ch1—11 各 5＋ch12 6）** | "
            "**74%（46/62＝B1 16＋B2 15＋B3 15）** | " + B3_BLOCK + "**B2 十五段 2026-12-18 出齐**")
assert s.count(old_head) == 1
s = s.replace(old_head, new_head)

old_tail = "B3—B4 30 段待排产（B1 16 段＋B2 15 段 2026-12-18 已出并归档）"
new_tail = "种子 v1（290.50 s）由 B3 重做版取代、旧稿留档 `runs/ls-7-03/seedv1/`；B4 16 段待排产（B1 16＋B2 15＋B3 15＝46/62 已出并归档）"
assert s.count(old_tail) == 1
s = s.replace(old_tail, new_tail)

row = (
    "| 2026-12-18 | 景观设计基础（13898） | **视频课件 B3 十五段批产交付（第 7—9 章；含种子 ls-7-03 统一重做；字数窗 1,460—1,520＋探针前置硬门禁）** | "
    f"① **15/15 出齐**（ls-7-01—7-05、ls-8-01—8-05、ls-9-01—9-05，`--model solapi --effort high`，`P103_VENC=nvenc` 硬编码无回退）："
    f"成片 {dmin:.2f}—{dmax:.2f} s／合计 {tot_dur:.2f} s／{mb:.1f} MB；每段 54 句、单层 54 条 .ass、QA 15/15 PASS、空白帧 0、"
    "y≥930 字幕带墨迹 0.00%、正文墨迹 empty=0、VLM 审片 30/30 PASS；"
    "② **口径**：沿用 B2（sol 高推理＋NVENC＋默认语速 `P103_RATE_BASE=0`＋时长门禁 280—330 s＋文字探针渲染前硬门禁）；"
    "按用户 2026-12-18 答复「3增加字数」，字数门禁 1,420—1,490→**1,460—1,520**（写作目标 1,470—1,500，实测 1,472—1,496 字→295.23—311.64 s）；"
    "③ **种子 ls-7-03 统一重做**（旧稿 1,464 字 @ −8% 语速，回默认语速会掉到 269 s<280 s 门禁）：整段重写 topic 54 句／1,488 字，"
    "对证图 7-4／7-5 改「完整原图不裁切＋同屏局部放大窗（约 1.8×）」，下渗率 12.5 mm/h 与 24 h 排空拆第 35／36 两句两屏；"
    f"④ **token {tot_tok:,}**（脚本 {tok_sb:,}／decide {tok_dec:,}／codegen {tok_code:,}／重试修复 {tok_retry:,}／配音剪辑 0），"
    "逐段台账 `景观设计基础/视频课件_B3_token台账.md`；"
    f"⑤ **返工**：{REWORK}；"
    "⑥ 审片页 `http://199.68.217.229:8861/lsv3.html`（15 播放器＋每段 4 帧＋token 台账）；"
    f"⑦ 网盘 `103/景观设计基础/视频课件/B3/` 15 段×10 件＋根 batch_meta/manifest（{N_FILES} 件／{UP_BYTES/1e6:.1f} MB，SHA256 逐件核对 0 差异）；"
    "⑧ 交付摘要 `视频课件_B3_交付摘要.md`、返工记录 `_lsb3_repairs.md`；全课进度 **46/62＝74%**（B1 16＋B2 15＋B3 15），剩 B4 16 段（ch10—12） "
    "| 见本次提交，已 push `origin/main` |"
)
anchor = "> 后续每次更新必须在此表追加一行"
assert s.count(anchor) == 1
s = s.replace(anchor, row + "\n" + anchor)
p.write_text(s, encoding="utf-8")
print("md ok")

# ---------- 2. 台账 CSV ----------
cp = ROOT / "课程课件完成情况台账_v1.csv"
lines = cp.read_text(encoding="utf-8-sig").splitlines()
rows = list(csv.reader(lines))
hdr = rows[0]
idx = next(i for i, r in enumerate(rows) if r and r[0] == "景观设计基础")
r = rows[idx]
col = {name: i for i, name in enumerate(hdr)}
r[col["视频已出片"]] = (
    "视频 46（B1 十六段 2026-12-18：ls-00＋ls-1-01—1-05＋ls-2-01—2-05＋ls-3-01—3-05，293.96—309.21 s／316.8 MB；"
    "＋B2 十五段 2026-12-18：ls-4-01—4-05＋5-01—5-05＋6-01—6-05，286.62—307.67 s／278.5 MB，token 1,087,234；"
    f"＋B3 十五段 2026-12-18：ls-7-01—7-05＋8-01—8-05＋9-01—9-05（ls-7-03 为种子统一重做版），{dmin:.2f}—{dmax:.2f} s／{mb:.1f} MB，"
    f"token {tot_tok:,}，字数窗 1,460—1,520＋探针前置硬门禁）"
)
r[col["视频目标"]] = "62 段（分段方案 v1·2026-12-17 立项：绪论 1＋ch1—11 各 5＋ch12 6；B1 十六段＋B2 十五段＋B3 十五段已出＝46/62，剩 B4 16 段＝ch10—12）"
r[col["综合状态"]] = r[col["综合状态"]].replace(
    "视频线：种子 1＋B1 十六段已出并归档（2026-12-18，GPU NVENC 硬编码，token 1,004,335），剩 46 段",
    f"视频线：B1 十六段＋B2 十五段＋B3 十五段已出并归档（2026-12-18，GPU NVENC 硬编码，token 1,004,335＋1,087,234＋{tot_tok:,}；"
    "B3 字数窗 1,460—1,520＋文字探针前置硬门禁，含种子 ls-7-03 统一重做版），剩 B4 16 段（ch10—12）",
)
assert "B4 16 段" in r[col["综合状态"]]
r[col["网盘归档"]] = r[col["网盘归档"]].replace(
    "＋B2 十五段 152 件 292.3 MB）",
    f"＋B2 十五段 152 件 292.3 MB＋B3 十五段 {N_FILES} 件 {UP_BYTES/1e6:.1f} MB）",
)
assert "B3 十五段" in r[col["网盘归档"]]
r[col["网盘路径"]] = r[col["网盘路径"]] + "；/apps/ss2archive/103/景观设计基础/视频课件/B3/（15 段各 10 件＋根 batch_meta／manifest）"
r[col["最近更新"]] = "2026-12-18（B3 十五段批产出片＋种子 ls-7-03 统一重做＋归档＋审片页 /lsv3.html）"
lines[idx] = ",".join('"' + v.replace('"', '""') + '"' if ("," in v or '"' in v or "\n" in v) else v for v in r)
cp.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("csv ok")

# ---------- 3. 交接记录 §10 ----------
hp = ROOT / "交接记录_景观设计基础_v1.md"
h = hp.read_text(encoding="utf-8")
if "## 10. B3 批产交付" not in h:
    h = h.rstrip("\n") + "\n" + f"""
---

## 10. B3 批产交付（2026-12-18｜15 段：第 7—9 章；含种子 ls-7-03 统一重做版）

### 10.1 交付物与实测数字

- **15/15 出片**：ls-7-01—7-05（水体：理水与亲水）、ls-8-01—8-05（道路：园路与游线）、ls-9-01—9-05（环境设施：坐憩与小品）；`--model solapi --effort high`、`P103_VENC=nvenc`。
- 成片 {dmin:.2f}—{dmax:.2f} s（合计 {tot_dur:.2f} s）／{mb:.1f} MB；每段 54 句、单层 54 条 .ass；QA 15/15 PASS、空白帧 0；y≥930 字幕带墨迹 0.00%；正文墨迹 empty=0；VLM 审片 30/30 PASS。
- **token {tot_tok:,}**：脚本 {tok_sb:,}／decide {tok_dec:,}／codegen {tok_code:,}／重试·修复 {tok_retry:,}／配音剪辑 0；逐段表 `景观设计基础/视频课件_B3_token台账.md`。
- 审片页 `http://199.68.217.229:8861/lsv3.html`；网盘 `/apps/ss2archive/103/景观设计基础/视频课件/B3/`（{N_FILES} 件／{UP_BYTES/1e6:.1f} MB，SHA256 逐件核对）。
- 文档：`视频课件_B3_交付摘要.md`、`视频课件_B3_token台账.md`、`_lsb3_repairs.md`。

### 10.2 本批口径（沿用 B2＋用户「增加字数」）

- **字数窗**：1,420—1,490 → **1,460—1,520**（写作目标 1,470—1,500），实测 1,472—1,496 字 → 295.23—311.64 s。
- **语速**：TTS `P103_RATE_BASE=0`（默认语速）；**时长门禁 280—330 s**（下限靠字数保，不靠压语速）。
- **探针前置硬门禁**：`_ls_b3_run.py` 在 final 阶段开渲前跑 `_ls_b1_textprobe.mjs`，rc≠0 直接 `FAIL-TEXTPROBE`；抓到的运行错交 `_ls_b3_proberepair.py` 让 sol 定点修（最多 2 轮）。
- **模型与渲染**：不变，llmapi `gpt-6.2-sol` 高推理＋GPU `h264_nvenc`。

### 10.3 种子 ls-7-03 统一重做（用户 2026-12-18「2.统一」）

- 旧种子稿 1,464 字 @ `P103_RATE_BASE=-8%`（290.50 s）；回默认语速会掉到约 269 s < 280 s 门禁 → **整段重写 topic**（54 句／1,488 字）重产，旧稿整档留在 `runs/ls-7-03/seedv1/`。
- 两条修法写进 topic 硬约束：① 对证图 7-4／7-5 一律「完整原图不裁切＋同屏局部放大窗（约 1.8×，取文字最密处）」；② 下渗率 12.5 mm/h 与 24 h 排空（24 m³÷80 ㎡＝0.3 m）拆成第 35、36 两句、两屏，绝不并置。

### 10.4 本批返工（详见 `_lsb3_repairs.md`）

- {REWORK}

### 10.5 下一步

- 全课 **46/62＝74%**；剩 **B4 16 段**（ch10 表现形式 5＋ch11 方法与程序 5＋ch12 案例与表达 6），待用户排产口径。
"""
    hp.write_text(h, encoding="utf-8")
    print("handover ok")

# ---------- 4. 文件存储与网盘归档台账 ----------
fp = ROOT / "文件存储与网盘归档台账_v1.md"
f = fp.read_text(encoding="utf-8")
marker = "> **2026-12-18 增量（景观设计基础视频 B2 十五段出片归档）**"
assert f.count(marker) == 1
block = (
    "> **2026-12-18 增量（景观设计基础视频 B3 十五段出片归档，含种子 ls-7-03 重做）**：用户 2026-12-18 答复「1沿用。2.统一。3增加字数」→ "
    f"景观设计基础 B3 十五段（`ls-7-01`—`ls-7-05`＋`ls-8-01`—`ls-8-05`＋`ls-9-01`—`ls-9-05`）全部出片并归档到 `/apps/ss2archive/103/景观设计基础/视频课件/B3/`。\n"
    f"> - 归档件数：**{N_FILES} 件／{UP_BYTES:,} B（{UP_BYTES/1e6:.1f} MB）** —— 15 段目录各 10 件（`final_<seg>.mp4`／`final_<seg>.ass`／`poster.jpg`／`qa_sheet.jpg`／4 帧／`meta.json`／`manifest.json`）＋根 `batch_meta.json`、`manifest_B3_十五段.json`。mp4 计 15 件 {tot_bytes:,} B（{mb:.1f} MB）。\n"
    f"> - 规格与门禁：每段 54 句／单层 54 条字幕；成片 {dmin:.2f}—{dmax:.2f} s（合计 {tot_dur:.2f} s）；QA 15/15 PASS；空白帧 0；y≥930 字幕带墨迹 0.00%；正文墨迹 empty=0；VLM 审片 30/30 PASS；编码 `h264_nvenc` 无回退（无 `x264 - core` SEI）。\n"
    f"> - token：**{tot_tok:,}**（脚本 {tok_sb:,}／decide {tok_dec:,}／codegen {tok_code:,}／重试修复 {tok_retry:,}／配音剪辑 0），逐段台账 `景观设计基础/视频课件_B3_token台账.md`。\n"
    "> - 种子 ls-7-03 重做：旧种子 v1 产物整档移入 `runs/ls-7-03/seedv1/`（不入网盘 B3 目录）；新稿 54 句／1,488 字，对证图改「完整原图＋局部放大窗」、下渗率与排空拆两句两屏。\n"
    "> - 审片页：`http://199.68.217.229:8861/lsv3.html`（15 播放器＋每段 4 帧＋台账入口）；交付摘要 `景观设计基础/视频课件_B3_交付摘要.md`、返工记录 `_lsb3_repairs.md`、交接记录 §10。\n"
    "> - 本地留档：`runs/<seg>/`（final mp4／ass／video.mp4／storyboard／topic／usage_ledger）＋ `_archive_ls_b3_20261218/`（归档暂存，不入 Git）。\n"
    "\n"
)
f = f.replace(marker, block + marker)
fp.write_text(f, encoding="utf-8")
print("storage ledger ok")
print(f"N_FILES={N_FILES} UP_BYTES={UP_BYTES} tot_dur={tot_dur:.2f} mb={mb:.1f} tok={tot_tok}")
