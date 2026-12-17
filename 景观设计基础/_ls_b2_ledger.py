# -*- coding: utf-8 -*-
"""_ls_b2_ledger.py — B2 十五段交付后回填四本台账。

1. 课程课件完成情况台账_v1.md（头部日期＋§3 视频表 景观设计基础行＋§6 变更记录追加一行）
2. 课程课件完成情况台账_v1.csv（同口径一行）
3. 交接记录_景观设计基础_v1.md（新增 §9《B2 批产交付》）
4. 文件存储与网盘归档台账_v1.md（追加 2026-12-18 B2 增量段）
"""
import csv
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
LS = ROOT / "景观设计基础"
STAGE = ROOT / "_archive_ls_b2_20261218"
SPEC = json.loads((LS / "_ls_b2_spec.json").read_text(encoding="utf-8"))
SIDS = [s["seg"] for s in SPEC["segments"]]
AUD = {d["seg"]: d for d in json.loads((LS / "_ls_b2_audit.json").read_text(encoding="utf-8"))}
CARDS = json.loads((LS / "_ls_b2_cards.json").read_text(encoding="utf-8"))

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
for name in ("batch_meta.json", "manifest_B2_十五段.json"):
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

B2_BLOCK = (
    f"**B2 十五段 2026-12-18 出齐**（ch4—6：ls-4-01—4-05／5-01—5-05／6-01—6-05；llmapi.pro `gpt-6.2-sol` 高推理；"
    f"GPU 硬编码 h264_nvenc 无回退）：成片 {dmin:.2f}—{dmax:.2f} s（合计 {tot_dur:.2f} s）／{mb:.1f} MB；"
    f"每段 54 句、单层 54 条字幕、QA 15/15 PASS、0 空白帧、y≥930 字幕带 0 墨迹、正文墨迹 empty=0、VLM 审片 30/30 PASS；"
    f"token {tot_tok:,}（脚本 {tok_sb:,}／decide {tok_dec:,}／codegen {tok_code:,}／重试修复 {tok_retry:,}／配音剪辑 0）；"
    "**本批口径按用户 2026-12-18 答复落地**：TTS 默认语速 `P103_RATE_BASE=0`、成片时长下限 290→280 s、"
    "**文字探针前置进 final 渲染前作硬门禁**（15 段 2,998 帧 bad=0）；"
    "返工：6 段字幕带静态门禁就地重生成 codegen、5 段渲染前探针抓 JS 运行错→probe_repair 6 次（ls-6-05 两轮）、"
    "6 段人工复核定点改码重渲（ls-4-03 底部装饰＋细条带溢出／ls-5-05 路线卡越界／ls-6-04 页脚＋左脊／"
    "ls-4-05 `structure` 缓升空帧／ls-5-01 三处显晚与过稀／ls-6-01 sceneSix 空窗）；"
    "审片页 http://199.68.217.229:8861/lsv2.html ；网盘 `103/景观设计基础/视频课件/B2/`（15 段各 10 件＋根 batch_meta／manifest，"
    f"{N_FILES} 件／{UP_BYTES/1e6:.1f} MB）；逐段 token 台账 `视频课件_B2_token台账.md`＋交付摘要 `视频课件_B2_交付摘要.md`。"
)

# ---------- 1. 台账 MD ----------
p = ROOT / "课程课件完成情况台账_v1.md"
s = p.read_text(encoding="utf-8")
assert s.count("> 最近更新：2026-12-17") == 1
s = s.replace("> 最近更新：2026-12-17", "> 最近更新：2026-12-18")

old_head = ("| 景观设计基础 | **17** | **62 段（分段方案 v1，2026-12-17 立项：绪论 1＋ch1—11 各 5＋ch12 6）** | "
            "**27%（17/62＝种子 1＋B1 16 段）** | **B1 十六段 2026-12-18 出齐**")
new_head = ("| 景观设计基础 | **32** | **62 段（分段方案 v1，2026-12-17 立项：绪论 1＋ch1—11 各 5＋ch12 6）** | "
            "**52%（32/62＝种子 1＋B1 16＋B2 15）** | " + B2_BLOCK + "**B1 十六段 2026-12-18 出齐**")
assert s.count(old_head) == 1
s = s.replace(old_head, new_head)

old_tail = "B2—B4 46 段待排产（B1 16 段 2026-12-18 已出并归档）"
new_tail = "B3—B4 30 段待排产（B1 16 段＋B2 15 段 2026-12-18 已出并归档）"
assert s.count(old_tail) == 1
s = s.replace(old_tail, new_tail)

row = (
    "| 2026-12-18 | 景观设计基础（13898） | **视频课件 B2 十五段批产交付（第 4—6 章；默认语速＋探针前置硬门禁）** | "
    f"① **15/15 出齐**（ls-4-01—4-05、ls-5-01—5-05、ls-6-01—6-05，`--model solapi --effort high`，`P103_VENC=nvenc` 硬编码无回退）："
    f"成片 {dmin:.2f}—{dmax:.2f} s／合计 {tot_dur:.2f} s／{mb:.1f} MB；每段 54 句、单层 54 条 .ass、QA 15/15 PASS、空白帧 0、"
    "y≥930 字幕带墨迹 0.00%、正文墨迹 empty=0、VLM 审片 30/30 PASS；"
    "② **用户 2026-12-18 口径落地**：TTS 默认语速 `P103_RATE_BASE=0`（不再 −4 放慢）、成片时长下限 290→280 s、"
    "**运行时文字探针前置进 final 渲染前为硬门禁**（bad>0 或运行错直接 FAIL 不开渲）；"
    f"③ **token {tot_tok:,}**（脚本 {tok_sb:,}／decide {tok_dec:,}／codegen {tok_code:,}／重试修复 {tok_retry:,}／配音剪辑 0），"
    "逐段台账 `景观设计基础/视频课件_B2_token台账.md`；"
    "④ **返工**：6 段字幕带静态门禁就地重生成 codegen（4-01／4-03／4-04／5-05／6-01／6-03）；"
    "5 段渲染前探针抓 JS 运行错→`_ls_b2_proberepair.py` 定点修复 6 次（4-02 账本不一致+超时／4-03 `ci` 未定义／5-03 `c` 未定义／"
    "5-04 `toFixed` 空值／6-05 `ready` 属性写入 2 轮），修后复探针全 PASS；"
    "6 段人工复核定点改码重渲（ls-4-03 底部装饰 y>930＋细条带雨水花园溢出；ls-5-05 路线卡底 950 越界；"
    "ls-6-04 页脚＋左脊落字幕带；ls-4-05 `structure` 用 `between` 跨 16 s 缓升致句 20 近乎空白；"
    "ls-5-01 sceneFour／sceneFive 显晚＋sceneSix 过稀 0.88%；ls-6-01 sceneSix `smooth(283.4,285)` 落在句 51 之后致整屏空白）；"
    f"⑤ 审片页 `http://199.68.217.229:8861/lsv2.html`（15 播放器＋每段 4 帧＋token 台账）；"
    f"⑥ 网盘 `103/景观设计基础/视频课件/B2/` 15 段×10 件＋根 batch_meta/manifest（{N_FILES} 件／{UP_BYTES/1e6:.1f} MB，SHA256 逐件核对 0 差异）；"
    "⑦ 交付摘要 `视频课件_B2_交付摘要.md`、返工记录 `_lsb2_repairs.md`；全课进度 32/62＝52%，剩 B3 14／B4 16 共 30 段 "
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
    f"视频 32（种子 1 ls-7-03：290.50 s／25,413,757 B，2026-12-17；＋B1 十六段 2026-12-18：ls-00＋ls-1-01—1-05＋ls-2-01—2-05＋ls-3-01—3-05，"
    f"293.96—309.21 s／316.8 MB；＋B2 十五段 2026-12-18：ls-4-01—4-05＋5-01—5-05＋6-01—6-05，{dmin:.2f}—{dmax:.2f} s／{mb:.1f} MB，"
    f"token {tot_tok:,}，默认语速＋探针前置硬门禁）"
)
r[col["视频目标"]] = "62 段（分段方案 v1·2026-12-17 立项：绪论 1＋ch1—11 各 5＋ch12 6；种子 ls-7-03＋B1 十六段＋B2 十五段已出＝32/62，剩 B3 14／B4 16 共 30 段）"
r[col["网盘归档"]] = (
    f"已归档 336 件（2026-12-18：教材 5＋考务 10＋视频种子 6＋交接记录 1＋B1 十六段 162 件 331.1 MB＋B2 十五段 {N_FILES} 件 {UP_BYTES/1e6:.1f} MB）"
)
r[col["网盘路径"]] = r[col["网盘路径"]] + "；/apps/ss2archive/103/景观设计基础/视频课件/B2/（15 段各 10 件＋根 batch_meta／manifest）"
r[col["最近更新"]] = "2026-12-18（B2 十五段批产出片＋归档＋审片页 /lsv2.html）"
lines[idx] = ",".join('"' + v.replace('"', '""') + '"' if ("," in v or '"' in v or "\n" in v) else v for v in r)
cp.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("csv ok")

# ---------- 3. 交接记录 §9 ----------
hp = ROOT / "交接记录_景观设计基础_v1.md"
h = hp.read_text(encoding="utf-8")
if "## 9. B2 批产交付" not in h:
    h = h.rstrip("\n") + "\n" + f"""
---

## 9. B2 批产交付（2026-12-18｜15 段：第 4—6 章）

### 9.1 交付物与实测数字

- **15/15 出片**：ls-4-01—4-05（景观设计的原则）、ls-5-01—5-05（地形：竖向与骨架）、ls-6-01—6-05（植物：选配与种植）；`--model solapi --effort high`、`P103_VENC=nvenc`。
- 成片 {dmin:.2f}—{dmax:.2f} s（合计 {tot_dur:.2f} s）／{mb:.1f} MB；每段 54 句、单层 54 条 .ass；QA 15/15 PASS、空白帧 0；y≥930 字幕带墨迹 0.00%；正文墨迹 empty=0；VLM 审片 30/30 PASS。
- **token {tot_tok:,}**：脚本 {tok_sb:,}／decide {tok_dec:,}／codegen {tok_code:,}／重试·修复 {tok_retry:,}／配音剪辑 0；逐段表 `景观设计基础/视频课件_B2_token台账.md`。
- 审片页 `http://199.68.217.229:8861/lsv2.html`；网盘 `/apps/ss2archive/103/景观设计基础/视频课件/B2/`（{N_FILES} 件／{UP_BYTES/1e6:.1f} MB，SHA256 逐件核对）。
- 文档：`视频课件_B2_交付摘要.md`、`视频课件_B2_token台账.md`、`_lsb2_repairs.md`。

### 9.2 本批口径（用户 2026-12-18 答复）

- **语速**：TTS `P103_RATE_BASE=0`（默认语速，不再 −4 放慢）；同位字数下成片比 B1 短约 20 s。
- **时长门禁**：下限 290→280 s（`profiles/ls.profile.yaml`、`_ls_b2_audit.py` 同步）；上限仍 330 s。
- **探针前置硬门禁**：`_ls_b2_run.py` 在 final 阶段开渲前跑 `_ls_b1_textprobe.mjs`，rc≠0 直接 `FAIL-TEXTPROBE`；抓到的运行错交 `_ls_b2_proberepair.py` 让 sol 定点修（最多 2 轮）。
- **模型与渲染**：不变，llmapi `gpt-6.2-sol` 高推理＋GPU `h264_nvenc`。

### 9.3 本批返工（详见 `_lsb2_repairs.md`）

- 字幕带静态门禁就地重生成 codegen 6 段；渲染前探针抓 5 段 JS 运行错→probe_repair 6 次；管道 `repair` 0 次。
- 人工定点改码 6 段：ls-4-03（底部装饰＋细条带溢出）、ls-5-05（路线卡越界）、ls-6-04（页脚＋左脊）、ls-4-05（`between` 缓升空帧）、ls-5-01（显晚＋过稀）、ls-6-01（sceneSix 空窗）。

### 9.4 下一步

- 全课 32/62＝52%；剩 **B3 14 段**（ls-7-01/02/04/05＋ls-8-01—8-05＋ls-9-01—9-05，种子 ls-7-03 已在）＋**B4 16 段**（ch10—12）。
"""
    hp.write_text(h, encoding="utf-8")
    print("handover ok")

# ---------- 4. 文件存储与网盘归档台账 ----------
fp = ROOT / "文件存储与网盘归档台账_v1.md"
f = fp.read_text(encoding="utf-8")
marker = "> **2026-12-18 增量（景观设计基础视频 B1 十六段出片归档）**"
assert f.count(marker) == 1
block = (
    f"> **2026-12-18 增量（景观设计基础视频 B2 十五段出片归档）**：用户 2026-12-18 答复「语速可以放宽下限，其他都可以，仍用 llmapi 的 sol 高推理和 GPU」→ "
    f"景观设计基础 B2 十五段（`ls-4-01`—`ls-4-05`＋`ls-5-01`—`ls-5-05`＋`ls-6-01`—`ls-6-05`）全部出片并归档到 `/apps/ss2archive/103/景观设计基础/视频课件/B2/`。\n"
    f"> - 归档件数：**{N_FILES} 件／{UP_BYTES:,} B（{UP_BYTES/1e6:.1f} MB）** —— 15 段目录各 10 件（`final_<seg>.mp4`／`final_<seg>.ass`／`poster.jpg`／`qa_sheet.jpg`／4 帧／`meta.json`／`manifest.json`）＋根 `batch_meta.json`、`manifest_B2_十五段.json`。mp4 计 15 件 {tot_bytes:,} B（{mb:.1f} MB）。\n"
    f"> - 规格与门禁：每段 54 句／单层 54 条字幕；成片 {dmin:.2f}—{dmax:.2f} s（合计 {tot_dur:.2f} s）；QA 15/15 PASS；空白帧 0；y≥930 字幕带墨迹 0.00%；正文墨迹 empty=0；VLM 审片 30/30 PASS；编码 `h264_nvenc` 无回退（无 `x264 - core` SEI）。\n"
    f"> - token：**{tot_tok:,}**（脚本 {tok_sb:,}／decide {tok_dec:,}／codegen {tok_code:,}／重试修复 {tok_retry:,}／配音剪辑 0），逐段台账 `景观设计基础/视频课件_B2_token台账.md`。\n"
    "> - 返工：6 段字幕带静态门禁就地重生成 codegen；5 段渲染前文字探针抓 JS 运行错→probe_repair 6 次；6 段人工定点改码重渲（ls-4-03／ls-5-05／ls-6-04／ls-4-05／ls-5-01／ls-6-01）；管道 `repair` 0 次。\n"
    "> - 审片页：`http://199.68.217.229:8861/lsv2.html`（15 播放器＋每段 4 帧＋台账入口）；交付摘要 `景观设计基础/视频课件_B2_交付摘要.md`、返工记录 `_lsb2_repairs.md`、交接记录 §9。\n"
    "> - 本地留档：`runs/<seg>/`（final mp4／ass／video.mp4／storyboard／topic／usage_ledger）＋ `_archive_ls_b2_20261218/`（归档暂存，不入 Git）。\n"
    "\n"
)
f = f.replace(marker, block + marker)
fp.write_text(f, encoding="utf-8")
print("storage ledger ok")
print(f"N_FILES={N_FILES} UP_BYTES={UP_BYTES} tot_dur={tot_dur:.2f} mb={mb:.1f} tok={tot_tok}")
