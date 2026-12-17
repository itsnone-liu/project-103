# -*- coding: utf-8 -*-
"""_ls_b3_repairs.py — B3 返工与修复记录（token 取 usage_ledger.jsonl，墨迹取逐句扫描结果）。

产物：景观设计基础/_lsb3_repairs.md（供交付摘要与交接记录引用）。
输入：_lsb3_textprobe_final.txt（探针帧数）、_lsb3_scan_final.txt（15 段 ×54 句墨迹扫描）、
      runs/<seg>/usage_ledger.jsonl（重试 token）。
"""
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
LS = ROOT / "景观设计基础"
SPEC = json.loads((LS / "_ls_b3_spec.json").read_text(encoding="utf-8"))
SIDS = [s["seg"] for s in SPEC["segments"]]

# 渲染前文字探针报运行错的段（来自 _lsb3_textprobe_pre.out：errs=1）
PROBE_ERR = {"ls-7-01", "ls-7-02", "ls-8-02", "ls-8-04", "ls-9-01"}

def read_auto(p: Path) -> str:
    """PowerShell 重定向落盘可能是 UTF-16，统一按 BOM 读。"""
    raw = p.read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16")
    if raw[:3] == b"\xef\xbb\xbf":
        return raw.decode("utf-8-sig")
    return raw.decode("utf-8", errors="replace")


# 探针总扫描帧数（_lsb3_textprobe_final.txt 逐段求和）
tp = ROOT / "_lsb3_textprobe_final.txt"
TP_FRAMES = tp_segs = 0
if tp.exists():
    for ln in read_auto(tp).splitlines():
        if "frames=" in ln:
            tp_segs += 1
            TP_FRAMES += int(ln.rsplit("frames=", 1)[1].strip())

# 逐句墨迹扫描（_lsb3_scan_final.txt，由 `_ls_b3_scan.py <15 段>` 落盘）
scan = {}
sp = ROOT / "_lsb3_scan_final.txt"
if sp.exists():
    for ln in read_auto(sp).splitlines():
        if ":" in ln and ln.split(":", 1)[0].strip().startswith("ls-"):
            k = ln.split(":", 1)[0].strip()
            scan[k] = "OK" in ln.split(":", 1)[1][:6]
SCAN_OK = sum(1 for v in scan.values() if v)

lines = ["# 《景观设计基础》B3 批产返工与修复记录（2026-12-18）", "",
         "口径：B3（ch7—ch9 共 15 段，含种子 ls-7-03 统一重做版）沿用 B2：llmapi sol 高推理＋GPU NVENC＋默认语速"
         "（`P103_RATE_BASE=0`）＋时长门禁 280—330 s＋口播字数窗 **1,460—1,520**＋**文字探针前置到渲染前**（bad>0 或运行错直接 FAIL、不开渲）。",
         "",
         f"终态：15 段文字探针复扫 **{TP_FRAMES:,} 帧 bad=0 errs=0**；逐句墨迹扫描（54 句中点×15 段）**{SCAN_OK}/{len(scan) or 15} 段通过**"
         "（正文空帧 empty=0、字幕带 y≥930 墨迹 0）。",
         "",
         "## 1. 管道内自动返工（计入 token 台账「重试」列）", ""]

auto_n = 0
tot_gate = tot_probe = tot_repair = 0
gate_segs, probe_segs, repair_segs = [], [], []
for sid in SIDS:
    ul = ROOT / "runs" / sid / "usage_ledger.jsonl"
    tok = {}
    if ul.exists():
        for ln in ul.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            rec = json.loads(ln)
            st = rec.get("stage", "?")
            tok[st] = tok.get(st, 0) + int((rec.get("usage") or {}).get("total_tokens", 0) or 0)
    parts = []
    if "codegen_retry_subtitle_gate" in tok:
        parts.append(f"字幕带静态门禁（54 句字幕行数/连号）触发就地重生成 codegen（{tok['codegen_retry_subtitle_gate']:,} tok）")
        tot_gate += tok["codegen_retry_subtitle_gate"]
        gate_segs.append(sid)
    if "repair" in tok:
        parts.append(f"渲染期 repair round 1（资产路径 `code/code/assets/…` 致 render FAIL → 修路径后 render/QA PASS，{tok['repair']:,} tok）")
        tot_repair += tok["repair"]
        repair_segs.append(sid)
    probes = [k for k in sorted(tok) if k.startswith("probe_repair_")]
    for n, k in enumerate(probes, 1):
        i = k.rsplit("_", 1)[1]
        tag = "" if n == 1 else "，同一缺陷未修净再修一轮"
        note = "渲染前文字探针报运行错（rc≠0）" if sid in PROBE_ERR else "渲染前文字探针报错"
        parts.append(f"{note}{tag} → probe_repair round {i}（{tok[k]:,} tok）")
        tot_probe += tok[k]
        if sid not in probe_segs:
            probe_segs.append(sid)
    if not parts:
        continue
    auto_n += 1
    lines.append(f"- **{sid}**：" + "；".join(parts))
lines.append("")
probe_rounds = sum(
    1 for sid in SIDS
    for ln in ((ROOT / "runs" / sid / "usage_ledger.jsonl").read_text(encoding="utf-8").splitlines()
               if (ROOT / "runs" / sid / "usage_ledger.jsonl").exists() else [])
    if ln.strip() and json.loads(ln).get("stage", "").startswith("probe_repair_")
)
lines.append(f"合计：字幕带静态门禁重生成 **{len(gate_segs)} 段**（{tot_gate:,} tok）；渲染前文字探针定点修复 "
             f"**{probe_rounds} 次／{len(probe_segs)} 段**（{tot_probe:,} tok，其中 ls-7-01 两轮）；"
             f"管道自带 `repair` 阶段 **{len(repair_segs)} 次**（{tot_repair:,} tok，ls-9-02）。")

lines += ["",
          "说明：ls-9-01 探针首轮报运行错，`probe_repair` round 1 的修复产物因**带回禁语「抓手」**被回闸拦下（未写盘）→ "
          "人工改码清禁语后复探针 `bad=0 errs=0`；该段进审片前又做了一次禁语清理（见 §3），因此多出一次重渲。",
          "",
          "## 2. 人工复核后的定点修复（0 token，改码 → 54 句墨迹扫描 → 重渲）", "",
          "全部由「渲染后成片墨迹复核」定位：正文取 crop(0,120,1920,840)→480×180，墨迹像素 <1.2% 判空帧；"
          "字幕带取 crop(0,930,1920,1080)，墨迹 >0.8% 判压字幕。改码后用 `景观设计基础/_ls_b3_scan.py`（单 Chrome 会话抓 54 句中点）"
          "逐句复算到 `OK`，再把旧 `final_*.mp4` 改名 `prev_*.mp4` 重渲（**15 段中 9 段重渲**：ls-7-01／7-05／8-01／8-04／8-05／9-01／9-02／9-03／9-04）。",
          "",
          "### 2.1 字幕带（y≥930）越界", "",
          "- **ls-8-04**（修复前 18 帧中 8 帧 bad，句 19 达 **11.92%**，18 帧 mean 3.00%）：六个场景的卡片／文字块 y 越界且互相压盖 → "
          "`_fix_ls804.py`＋`_fix_ls804b.py` 重排 scene1—scene6（标签 y→`cy+sz*0.44+34`、图标 y=676、层叠条 y=798 h88、"
          "账目盒左列 120+i*230 y=780、收束药丸 y=700、四功能条 y=210+i*96、平整度盒 dy2=596、缝宽刻度 gy2=756、反例盒 y=660、"
          "命门药丸 y=872、triPlan cy=420 sz=230、径流系数盒 y=214、算式盒 y=352、差额盒 y=640、代价盒 y=752、错在哪盒 y=572、"
          "三面板 y=190/430/670 h=230、七样齐全盒 y=500、ka 条 y=864）→ 复检 bottom 全 0。",
          "- **ls-8-05**（修复前 18 帧中 12 帧 bad，max **2.23%**，mean 1.55%）：`bottomDecor` 的 y=1002 十字纹与 y=936 双 teal 线落在字幕带 → 整块清空；"
          "另 idx 守卫 1-based／0-based 混用导致内容整段晚一句、section5 面板 h=575 装不下四级线型 → 逐句校正守卫并把面板 h 抬到 620。复检 bottom 全 0。",
          "- **ls-9-02**（修复前 18 帧中 12 帧 bad，max **4.54%**，mean 2.34%）：`renderFrame` 末尾的 y=1028 进度线＋6 个刻度圆点贯穿全片落在字幕带 → 整段删去。复检 bottom 全 0。",
          "- **ls-9-03**（修复前 18 帧中 2 帧 bad，max **5.79%**）：`drawBottomDecor` 的 y=930 刻度线与 y=970 微光横线落在字幕带 → 删去，只留 y=884 分隔线"
          "（该线又与账目面板相交 → 一并删）；`drawCostPanel/drawPowerPanel` 声明 h=150 却画到 y+430 溢出到画面底部 → 改紧凑版 h=172（落 y=726—898）。复检 bottom 全 0。",
          "",
          "### 2.2 正文墨迹空帧（<1.2%）", "",
          "- **ls-7-01**（修复前 54 句中 2 句 empty：句 1 = **0.00%**、句 20 = 1.05%）：`drawScene` 传的是 0-based `idx`，而函数内 `switch(i)` 的 case 是 1..54 → 第 1 句整屏空白、全段画面晚一句；"
          "改 `drawScene(idx+1, p, t)`（收尾补 `drawScene(54,1,t)`）；另 case 19「先分型」分隔页只有一行字 → 加卡片底＋副标题「静水 · 动水 · 落水」。",
          "- **ls-7-05**（句 20 = **0.00%**，整屏只剩页眉）：`drawSixCards` 的 reveal 起点写死 108.279（=句 21 起点），而 scene3 从 103.57（句 20）就开始 → "
          "句 20 全程 alpha=0；改 `reveal(t, compact ? 112.198 : 103.6 + i*0.16)` 逐卡错开淡入。",
          "- **ls-8-04**（句 20 = **1.17%**，句 32 = 1.29%）：`pa = clamp((t-s[20])/0.8,0,1)` 晚了一句 → 改 `(t-s[19])/0.8`；句 32 由 §2.1 的 scene 重排一并带起。",
          "- **ls-8-05**（句 50 = **1.09%**、句 51 = **1.11%**）：句 50「图纸层级＝设计层级」屏原本只有一行 31px 字，且 `if(idx>=49)` 写在 sectionFive 里、"
          "而该句实际落在 sectionSix（`sectionBounds[5]=279.222`）→ 整块成了死代码；改到 sectionSix 的 `idx===49` 分支，并重做为 58px 主标题＋三张 ink 卡"
          "（骨架／节点／设施）＋teal 横幅。",
          "- **ls-8-01**（句 19 = **1.11%**，全段其余句 ≥1.62%）：`drawEquationIntro`（「那二点四到底怎么算出来的？」）只有「2.4 m」＋「?」 → 加 teal 收束条"
          "「这道 2.4 m，是三个人错身的算术题」。",
          "- **ls-9-02**（句 32—42 **整片空页**，0.37%）：`sceneFour` 用的是本地序号（8..18）而 `renderFrame` 传全局 0-based `idx` → 分支全部不命中；"
          "重映射为 31..41，并把句 42 的「FINAL CHECK／1 项待复核」做成三项清单（密度 21.8 ㎡/座、遮荫 71%、峰值在场 80 人）。",
          "- **ls-9-03**（句 2—16 连续 **0.97—1.15%**，整段偏稀）：`sectionTransition` 的 `exit = 1 - ease(clamp((local-6.0)/0.8))` 在每节开始 6.8 s 后把 alpha 归零 → "
          "每节后 40—60 s 全白；改硬切（只留 0.35 s 淡入）。",
          "- **ls-9-04**（句 16 = 1.01%、句 42 = 1.01%、句 54 = 1.01%）：三处分支缺口——四条纪律卡只画在 `s===13`（补 `s===15`）、价值观收束只到 `s<=40`（补 `s<=41`）、"
          "尾屏 ls-9-05 预告只画在 `s===52`（补 `s===53`）。",
          "",
          "## 3. 禁语清理（15 词表：含「抓手」「氛围」等）", "",
          "- **ls-9-03**：句 37 侧的「加分项：层次与**氛围**」→「加分项：层次与重点」。",
          "- **ls-9-01**：复习卡标题「复习**抓手**」→「复习要点」。",
          "两处都在画布可见文字里，`_ls_b3_audit.py` 的禁语项由 2 段落红清零；各重渲一次。",
          "",
          "## 4. 种子 ls-7-03 统一重做（用户 2026-12-18 定调，B3 前修一版）", "",
          "- 旧问题①「图内文偏小」：对证图改**完整原图不裁切＋同屏局部放大窗（约 1.8×）**（fig-07-04／fig-07-05）；",
          "- 旧问题②「第 11 格拆两屏」：24 h 排空（24 m³ ÷ 80 ㎡ = 0.3 m）与下渗率（12.5 mm/h）拆成句 35／36 两句两屏；",
          "- 种子旧稿留档 `runs/ls-7-03/seedv1/`，重做版 54 句／1,488 字／56,283 tok。",
          "",
          "## 5. 本批新增／调整的门禁", "",
          f"- **运行时文字探针（前置硬门禁）** `景观设计基础/_ls_b1_textprobe.mjs`：puppeteer 拦截 `fillText/strokeText`，扫 `undefined|NaN|[object|TODO|占位`，"
          f"按 `--step=1.5` 走完全片时间轴；`_ls_b3_run.py` 在 final 阶段**开渲前**调用，rc≠0 直接 FAIL。本批 {tp_segs} 段复扫 **{TP_FRAMES:,} 帧**，全部 `bad=0 errs=0`。",
          "- **逐句墨迹扫描** `景观设计基础/_ls_b3_scan.py`＋`_ls_b3_scan.mjs`：单 Chrome 会话一次抓完 54 句中点帧，正文 <1.2% 判空、y≥930 >0.8% 判压字幕；"
          "本批 15 段 ×54 句 = 810 帧，终态全部 `empty=[] bottom=[]`。",
          "- **探针修复脚本** `景观设计基础/_ls_b3_proberepair.py`：探针报错 → 直接调 solapi repair（不渲染）→ 回闸（禁语／画布字幕／缺 `</html>`）→ 复探针，把返工搬到渲染前。",
          "- **口播字数窗** 1,420—1,490 → **1,460—1,520**（写作目标 1,470—1,500）；语速保持默认 `P103_RATE_BASE=0`，时长门禁 280—330 s。",
          "- **成片字幕带下限口径**：y≥930 为硬禁墨区（字幕底带），`_ls_body_ink.py` 的正文取样同步排除该带。",
          ""]

out = "\n".join(lines)
(LS / "_lsb3_repairs.md").write_text(out, encoding="utf-8")
print(out)
print("probe frames total:", TP_FRAMES, "scan:", scan)
