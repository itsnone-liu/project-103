# -*- coding: utf-8 -*-
"""_ls_b4_ledger.py — B4 十六段交付后回填四本台账（全课 62/62 收官）。

1. 课程课件完成情况台账_v1.md（§3 视频表 景观设计基础行 46→62＋§6 变更记录追加一行）
2. 课程课件完成情况台账_v1.csv（同口径一行）
3. 交接记录_景观设计基础_v1.md（新增 §11《B4 批产交付》）
4. 文件存储与网盘归档台账_v1.md（追加 2026-12-18 B4 增量段）
"""
import csv
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
LS = ROOT / "景观设计基础"
STAGE = ROOT / "_archive_ls_b4_20261218"
SPEC = json.loads((LS / "_ls_b4_spec.json").read_text(encoding="utf-8"))
SIDS = [s["seg"] for s in SPEC["segments"]]
AUD = {d["seg"]: d for d in json.loads((LS / "_ls_b4_audit.json").read_text(encoding="utf-8"))}
CARDS = json.loads((LS / "_ls_b4_cards.json").read_text(encoding="utf-8"))

tot_dur = sum(AUD[s]["final_dur"] for s in SIDS)
tot_bytes = sum(AUD[s]["final_bytes"] for s in SIDS)
tot_tok = sum(AUD[s]["tokens_total"] for s in SIDS)
dmin = min(AUD[s]["final_dur"] for s in SIDS)
dmax = max(AUD[s]["final_dur"] for s in SIDS)
mb = tot_bytes / 1e6
chars = [AUD[s].get("narration_chars", 0) for s in SIDS]
cmin, cmax = min(chars), max(chars)

# 归档件数／字节（16 段各 10 件＋根 2 件）
up_files = []
for s in SIDS:
    d = STAGE / s
    for f in d.iterdir():
        up_files.append(f)
for name in ("batch_meta.json", "manifest_B4_十六段.json"):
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

# 探针总帧数
tp = ROOT / "_lsb4_textprobe_final.txt"
TP_FRAMES = 0
if tp.exists():
    raw = tp.read_bytes()
    txt = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8-sig", errors="replace")
    for ln in txt.splitlines():
        if "frames=" in ln:
            TP_FRAMES += int(ln.rsplit("frames=", 1)[1].strip())

# 返工一句话（按 _lsb4_repairs.md 收口）
REWORK = (
    "字幕带静态门禁就地重生成 4 段（ls-10-01／10-03／11-01／12-01，131,710 tok）；"
    "渲染前文字探针拦下 6 段并全部人工改码（0 token）：ls-10-03 `g` 未定义＋列标越界、ls-11-03 `family` 未声明、"
    "ls-11-04 参数遮蔽 `x`、ls-12-04 `dimension` 纵向口径错位 `y1`、ls-12-06 `window.P103` 未定义读 `EMBEDDED_ASSETS`＋`i`／`y` 未定义、"
    "ls-12-02 把 54 句写成 53 拍致末句 `sceneFns[53]` 越界（重排 titles／sceneFns 各 54 条），"
    f"改后复探针至 bad=0 errs=0 才开渲；final 后三道体检再修 3 段并定点重渲 3/3 OK（0 token）：ls-12-01 死分支"
    "（`NARR_STATIONS_UNDEFINED=Infinity`）吞掉句 48、ls-12-03 整段条件 1-based 错位（12 场景整体晚一句）＋`rr()` 半径 "
    f"999 不夹紧致色块溢到 y>930、ls-12-06 左缘 18 px 竖带贯穿全高（详见 `_lsb4_scan_notes.md`）；"
    f"终态 16 段×54 句墨迹扫描 empty=0／bottom=0、文字探针 {TP_FRAMES:,} 帧 bad=0 errs=0"
)

B4_BLOCK = (
    f"**B4 十六段 2026-12-18 出齐**（ch10—12：ls-10-01—10-05／11-01—11-05／12-01—12-06，其中 **ls-12-06 为全书收口**；"
    f"llmapi.pro `gpt-6.2-sol` 高推理；GPU 硬编码 h264_nvenc 无回退）：成片 {dmin:.2f}—{dmax:.2f} s（合计 {tot_dur:.2f} s）／{mb:.1f} MB；"
    f"每段 54 句、单层 54 条字幕、QA 16/16 PASS、0 空白帧、y≥930 字幕带 0 墨迹、正文墨迹 empty=0、VLM 审片 32/32 PASS；"
    f"token {tot_tok:,}（脚本 {tok_sb:,}／decide {tok_dec:,}／codegen {tok_code:,}／重试修复 {tok_retry:,}／配音剪辑 0）；"
    "**本批口径沿用 B2**：sol 高推理＋NVENC＋默认语速 `P103_RATE_BASE=0`＋时长门禁 280—330 s＋文字探针渲染前硬门禁；"
    f"字数窗 1,460—1,520（实测 {cmin:,}—{cmax:,} 字 → {dmin:.2f}—{dmax:.2f} s）；"
    f"返工：{REWORK}；"
    f"审片页 http://199.68.217.229:8861/lsv4.html ；网盘 `103/景观设计基础/视频课件/B4/`（16 段各 10 件＋根 batch_meta／manifest，"
    f"{N_FILES} 件／{UP_BYTES/1e6:.1f} MB）；逐段 token 台账 `视频课件_B4_token台账.md`＋交付摘要 `视频课件_B4_交付摘要.md`。"
)

# ---------- 1. 台账 MD ----------
p = ROOT / "课程课件完成情况台账_v1.md"
s = p.read_text(encoding="utf-8")
import re  # noqa: E402
assert s.count("> 最近更新：") == 1, s.count("> 最近更新：")
s = re.sub(r"> 最近更新：\d{4}-\d{2}-\d{2}", "> 最近更新：2026-12-18", s, count=1)

old_head = ("| 景观设计基础 | **46** | **62 段（分段方案 v1，2026-12-17 立项：绪论 1＋ch1—11 各 5＋ch12 6）** | "
            "**74%（46/62＝B1 16＋B2 15＋B3 15）** | **B3 十五段 2026-12-18 出齐**")
new_head = ("| 景观设计基础 | **62** | **62 段（分段方案 v1，2026-12-17 立项：绪论 1＋ch1—11 各 5＋ch12 6）** | "
            "**100%（62/62＝B1 16＋B2 15＋B3 15＋B4 16，全课收官）** | " + B4_BLOCK + "**B3 十五段 2026-12-18 出齐**")
assert s.count(old_head) == 1
s = s.replace(old_head, new_head)

old_tail = "B4 16 段待排产（B1 16＋B2 15＋B3 15＝46/62 已出并归档）"
new_tail = "全课 **62/62 收官**（B1 16＋B2 15＋B3 15＋B4 16＝62）；B4 末段 ls-12-06 为全书收口（第 54 句收口句，无下一段）"
assert s.count(old_tail) == 1
s = s.replace(old_tail, new_tail)

row = (
    "| 2026-12-18 | 景观设计基础（13898） | **视频课件 B4 十六段批产交付（第 10—12 章；全书 62/62 收官；字数窗 1,460—1,520＋探针前置硬门禁）** | "
    "① **16/16 出齐**（ls-10-01—10-05、ls-11-01—11-05、ls-12-01—12-06，`--model solapi --effort high`，`P103_VENC=nvenc` 硬编码无回退）："
    f"成片 {dmin:.2f}—{dmax:.2f} s／合计 {tot_dur:.2f} s／{mb:.1f} MB；每段 54 句、单层 54 条 .ass、QA 16/16 PASS、空白帧 0、"
    "y≥930 字幕带墨迹 0.00%、正文墨迹 empty=0、VLM 审片 32/32 PASS；"
    "② **口径**：沿用 B2（sol 高推理＋NVENC＋默认语速 `P103_RATE_BASE=0`＋时长门禁 280—330 s＋文字探针渲染前硬门禁）；"
    f"字数窗 1,460—1,520（写作目标 1,470—1,500，实测 {cmin:,}—{cmax:,} 字→{dmin:.2f}—{dmax:.2f} s）；"
    f"③ **token {tot_tok:,}**（脚本 {tok_sb:,}／decide {tok_dec:,}／codegen {tok_code:,}／重试修复 {tok_retry:,}／配音剪辑 0），"
    "逐段台账 `景观设计基础/视频课件_B4_token台账.md`；"
    f"④ **返工**：{REWORK}；"
    "⑤ 审片页 `http://199.68.217.229:8861/lsv4.html`（16 播放器＋每段 4 帧＋token 台账）；"
    f"⑥ 网盘 `103/景观设计基础/视频课件/B4/` 16 段×10 件＋根 batch_meta/manifest（{N_FILES} 件／{UP_BYTES/1e6:.1f} MB，SHA256 逐件核对 0 差异）；"
    "⑦ 交付摘要 `视频课件_B4_交付摘要.md`、返工记录 `_lsb4_repairs.md`；全课进度 **62/62＝100%**（B1 16＋B2 15＋B3 15＋B4 16） "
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
old_video = "＋B3 十五段 2026-12-18：ls-7-01—7-05＋8-01—8-05＋9-01—9-05（ls-7-03 为种子统一重做版），295.21—311.62 s／259.9 MB，token 1,118,252，字数窗 1,460—1,520＋探针前置硬门禁）"
assert r[col["视频已出片"]].endswith(old_video), r[col["视频已出片"]][-120:]
r[col["视频已出片"]] = r[col["视频已出片"]][: -len(old_video)] + (
    "＋B3 十五段 2026-12-18：ls-7-01—7-05＋8-01—8-05＋9-01—9-05（ls-7-03 为种子统一重做版），295.21—311.62 s／259.9 MB，token 1,118,252，字数窗 1,460—1,520＋探针前置硬门禁；"
    f"＋B4 十六段 2026-12-18：ls-10-01—10-05＋11-01—11-05＋12-01—12-06（ls-12-06 为全书收口），{dmin:.2f}—{dmax:.2f} s／{mb:.1f} MB，"
    f"token {tot_tok:,}，VLM 32/32 PASS）"
)
r[col["视频已出片"]] = r[col["视频已出片"]].replace("视频 46（", "视频 62（", 1)
r[col["视频目标"]] = ("62 段（分段方案 v1·2026-12-17 立项：绪论 1＋ch1—11 各 5＋ch12 6；B1 十六段＋B2 十五段＋B3 十五段＋B4 十六段已出＝**62/62，全课收官**）")
r[col["综合状态"]] = r[col["综合状态"]].replace(
    "视频线：B1 十六段＋B2 十五段＋B3 十五段已出并归档（2026-12-18，GPU NVENC 硬编码，token 1,004,335＋1,087,234＋1,118,252；B3 字数窗 1,460—1,520＋文字探针前置硬门禁，含种子 ls-7-03 统一重做版），剩 B4 16 段（ch10—12）",
    f"视频线：**全课 62/62 收官**（B1 十六段＋B2 十五段＋B3 十五段＋B4 十六段，2026-12-18，GPU NVENC 硬编码，"
    f"token 1,004,335＋1,087,234＋1,118,252＋{tot_tok:,}；字数窗 1,460—1,520＋文字探针前置硬门禁，含种子 ls-7-03 统一重做版）",
)
assert "62/62 收官" in r[col["综合状态"]]
old_pan = "＋B3 十五段 152 件 273.5 MB）"
assert old_pan in r[col["网盘归档"]]
r[col["网盘归档"]] = r[col["网盘归档"]].replace(
    old_pan, f"＋B3 十五段 152 件 273.5 MB＋B4 十六段 {N_FILES} 件 {UP_BYTES/1e6:.1f} MB）"
).replace("已归档 336 件", f"已归档 {336 + N_FILES} 件", 1)
r[col["网盘路径"]] = r[col["网盘路径"]] + "；/apps/ss2archive/103/景观设计基础/视频课件/B4/（16 段各 10 件＋根 batch_meta／manifest）"
r[col["最近更新"]] = "2026-12-18（B4 十六段批产出片＝全课 62/62 收官＋归档＋审片页 /lsv4.html）"
lines[idx] = ",".join('"' + v.replace('"', '""') + '"' if ("," in v or '"' in v or "\n" in v) else v for v in r)
cp.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("csv ok")

# ---------- 3. 交接记录 §11 ----------
hp = ROOT / "交接记录_景观设计基础_v1.md"
h = hp.read_text(encoding="utf-8")
if "## 11. B4 批产交付" not in h:
    h = h.rstrip("\n") + "\n" + f"""
---

## 11. B4 批产交付（2026-12-18｜16 段：第 10—12 章；**全书 62/62 收官**）

### 11.1 交付物与实测数字

- **16/16 出片**：ls-10-01—10-05（第 10 章 表现形式）、ls-11-01—11-05（第 11 章 方法与程序）、ls-12-01—12-06（第 12 章 案例与表达，**ls-12-06 为全书收口**）；`--model solapi --effort high`、`P103_VENC=nvenc`。
- 成片 {dmin:.2f}—{dmax:.2f} s（合计 {tot_dur:.2f} s）／{mb:.1f} MB；每段 54 句、单层 54 条 .ass；QA 16/16 PASS、空白帧 0；y≥930 字幕带墨迹 0.00%；正文墨迹 empty=0；VLM 审片 32/32 PASS。
- **token {tot_tok:,}**：脚本 {tok_sb:,}／decide {tok_dec:,}／codegen {tok_code:,}／重试·修复 {tok_retry:,}／配音剪辑 0；逐段表 `景观设计基础/视频课件_B4_token台账.md`。
- 审片页 `http://199.68.217.229:8861/lsv4.html`；网盘 `/apps/ss2archive/103/景观设计基础/视频课件/B4/`（{N_FILES} 件／{UP_BYTES/1e6:.1f} MB，SHA256 逐件核对）。
- 文档：`视频课件_B4_交付摘要.md`、`视频课件_B4_token台账.md`、`_lsb4_repairs.md`。

### 11.2 本批口径（沿用 B2）

- **字数窗** 1,460—1,520（写作目标 1,470—1,500），实测 {cmin:,}—{cmax:,} 字 → {dmin:.2f}—{dmax:.2f} s；**语速** TTS `P103_RATE_BASE=0`；**时长门禁 280—330 s**。
- **探针前置硬门禁**：`_ls_b4_run.py` 在 final 阶段开渲前跑 `_ls_b1_textprobe.mjs`，rc≠0 直接 `FAIL-TEXTPROBE`（本批拦下 6 段，人工改码 0 token）。
- **模型与渲染**：不变，llmapi `gpt-6.2-sol` 高推理＋GPU `h264_nvenc`。

### 11.3 本批返工（详见 `_lsb4_repairs.md`）

- {REWORK}
- 新增工具：`_ls_b4_stack.mjs`（异常栈＋html 行号）、`_ls_b4_scentext.py`／`_ls_b4_titles.py`／`_ls_b4_alignchk.py`（场景—句号对齐体检）、`_lsb4_preprobe12.ps1`（下一波渲染前预探）、`_ls_b4_textalign.py`＋`_ls_b4_textdump.mjs`＋`_ls_b4_branchmap.py`（运行时/静态文案↔口播对齐体检，抓「晚一句／串句」；B4 由此定位 ls-12-03 整段错位）。

### 11.4 全课收官状态

- **62/62 段＝100%**：绪论 1（ls-00）＋ch1—11 各 5＋ch12 6；B1 16（293.96—309.21 s／316.8 MB）＋B2 15（286.62—307.67 s／278.5 MB）＋B3 15（295.21—311.62 s／259.9 MB）＋B4 16（{dmin:.2f}—{dmax:.2f} s／{mb:.1f} MB）。
- 四批审片页：`/lsv.html`（B1）、`/lsv2.html`（B2）、`/lsv3.html`（B3）、`/lsv4.html`（B4）；首页 `index.html` 已挂四条入口。
- 全课视频 token 合计 **{1004335 + 1087234 + 1118252 + tot_tok:,}**（B1 1,004,335／B2 1,087,234／B3 1,118,252／B4 {tot_tok:,}）。
- 遗留：无未完成段；后续为口径调整／单段返修类按需指令。
"""
    hp.write_text(h, encoding="utf-8")
    print("handover ok")

# ---------- 4. 文件存储与网盘归档台账 ----------
fp = ROOT / "文件存储与网盘归档台账_v1.md"
f = fp.read_text(encoding="utf-8")
marker = "> **2026-12-18 增量（景观设计基础视频 B3 十五段出片归档，含种子 ls-7-03 重做）**"
assert f.count(marker) == 1
block = (
    "> **2026-12-18 增量（景观设计基础视频 B4 十六段出片归档，全课 62/62 收官）**：景观设计基础 B4 十六段"
    "（`ls-10-01`—`ls-10-05`＋`ls-11-01`—`ls-11-05`＋`ls-12-01`—`ls-12-06`，ls-12-06 为全书收口）全部出片并归档到 "
    "`/apps/ss2archive/103/景观设计基础/视频课件/B4/`。\n"
    f"> - 归档件数：**{N_FILES} 件／{UP_BYTES:,} B（{UP_BYTES/1e6:.1f} MB）** —— 16 段目录各 10 件（`final_<seg>.mp4`／`final_<seg>.ass`／`poster.jpg`／`qa_sheet.jpg`／4 帧／`meta.json`／`manifest.json`）＋根 `batch_meta.json`、`manifest_B4_十六段.json`。mp4 计 16 件 {tot_bytes:,} B（{mb:.1f} MB）。\n"
    f"> - 规格与门禁：每段 54 句／单层 54 条字幕；成片 {dmin:.2f}—{dmax:.2f} s（合计 {tot_dur:.2f} s）；QA 16/16 PASS；空白帧 0；y≥930 字幕带墨迹 0.00%；正文墨迹 empty=0；VLM 审片 32/32 PASS；编码 `h264_nvenc` 无回退（无 `x264 - core` SEI）。\n"
    f"> - token：**{tot_tok:,}**（脚本 {tok_sb:,}／decide {tok_dec:,}／codegen {tok_code:,}／重试修复 {tok_retry:,}／配音剪辑 0），逐段台账 `景观设计基础/视频课件_B4_token台账.md`。\n"
    "> - 全课进度：**62/62＝100%**（B1 16＋B2 15＋B3 15＋B4 16）。\n"
    "> - 审片页：`http://199.68.217.229:8861/lsv4.html`（16 播放器＋每段 4 帧＋台账入口）；交付摘要 `景观设计基础/视频课件_B4_交付摘要.md`、返工记录 `_lsb4_repairs.md`、交接记录 §11。\n"
    "> - 本地留档：`runs/<seg>/`（final mp4／ass／video.mp4／storyboard／topic／usage_ledger）＋ `_archive_ls_b4_20261218/`（归档暂存，不入 Git）。\n"
    "\n"
)
f = f.replace(marker, block + marker)
fp.write_text(f, encoding="utf-8")
print("storage ledger ok")
print(f"N_FILES={N_FILES} UP_BYTES={UP_BYTES} tot_dur={tot_dur:.2f} mb={mb:.1f} tok={tot_tok}")
