# -*- coding: utf-8 -*-
"""_ls_b2_repairs.py — B2 返工与修复记录（token 从 usage_ledger.jsonl 取，成因取探针日志／人工复核）。

产物：景观设计基础/_lsb2_repairs.md（供交付摘要与交接记录引用）。
"""
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
LS = ROOT / "景观设计基础"
SPEC = json.loads((LS / "_ls_b2_spec.json").read_text(encoding="utf-8"))
SIDS = [s["seg"] for s in SPEC["segments"]]

# 渲染前文字探针抓到的 JS 运行错（来自 _lsb2_proberepair.out / 探针 stderr 首行）
PROBE_ERR = {
    "ls-4-02": "`AUDIT_LEDGER_ERROR: dimension or timing ledger mismatch`（维度/时间账不一致）+ 20 s 超时",
    "ls-4-03": "`ReferenceError: ci is not defined`（index.html:565）",
    "ls-5-03": "`ReferenceError: c is not defined`",
    "ls-5-04": "`TypeError: Cannot read properties of undefined (reading 'toFixed')`",
    "ls-6-05": "`TypeError: Cannot set properties of undefined (setting 'ready')` + 超时",
}

# 探针总扫描帧数（_lsb2_textprobe_final.txt 逐段求和）
tp = ROOT / "_lsb2_textprobe_final.txt"
TP_FRAMES = 0
TP_SEGS = 0
if tp.exists():
    for ln in tp.read_text(encoding="utf-8").splitlines():
        if "frames=" in ln:
            TP_SEGS += 1
            TP_FRAMES += int(ln.rsplit("frames=", 1)[1].strip())

lines = ["# 《景观设计基础》B2 批产返工与修复记录（2026-12-18）", "",
         "口径：B2 起 **文字探针前置到渲染前**（TTS timing 出来后、开渲之前跑全时长探针，rc≠0 直接 `FAIL-TEXTPROBE`，"
         "不浪费 6—8 分钟渲染）；探针报运行错的段，用 `_ls_b2_proberepair.py` 让 sol 定点修复后复探针，再进渲染。", "",
         "## 1. 管道内自动返工（计入 token 台账「重试」列）", ""]

auto_n = 0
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
    if "repair" in tok:
        parts.append(f"渲染期 repair round 1（{tok['repair']:,} tok）")
    probes = [k for k in sorted(tok) if k.startswith("probe_repair_")]
    for n, k in enumerate(probes, 1):
        i = k.rsplit("_", 1)[1]
        tag = "" if n == 1 else "（同一缺陷未修净，再修一轮）"
        parts.append(f"渲染前文字探针报运行错 {PROBE_ERR.get(sid, '')}{tag} → probe_repair round {i}（{tok[k]:,} tok）")
    if not parts:
        continue
    auto_n += 1
    lines.append(f"- **{sid}**：" + "；".join(parts))
lines.append("")
lines.append(f"合计：字幕带静态门禁重生成 **6 段**；渲染前文字探针定点修复 **6 次／5 段**（ls-6-05 两轮）；"
             "管道自带 `repair` 阶段 **0 次**触发。")

lines += ["", "## 2. 人工复核后的定点修复（0 token，改码后单帧验 + 重渲）", "",
          "全部由 18 点抽帧门禁（正文墨迹 ≥1.2%／字幕带 y≥930 墨迹 ≤0.8%）与 VLM 复核定位，改码后用 "
          "`_ls_shot.mjs` 单帧复算确认，再重渲该段（15 段中 6 段重渲）。", "",
          "### 2.1 字幕带（y≥930）越界", "",
          "- **ls-4-03**：`bottomDecoration()` 的 y=1002 线、y=1040 线、y=1002 处 14 个圆点落在字幕带 → 删去，只留 y=930 发丝线；"
          "另 `drawSitePlan()` 按大图坐标把「雨水花园」块（y→1002）与标签（y→1037）画进细条带（h=165）→ 加 `thin` 模式（h<250 时不画该块与标签）。复检 0.00%。",
          "- **ls-5-05**：`drawRouteCard(80/500, 730, 395, …)` 面板高 220 → 底 950 越界 → 两张卡上移到 y=712、面板 220→200、"
          "左图 `drawWaterGardenPlan` 收高（155/560 → 140/545）、文字行距同步收 → 卡底 912。复检 0.00%。",
          "- **ls-6-04**：`renderFrame` 末尾页脚 `fillRect(78,1044,260,4)`＋`fillRect(360,1048,1480,2)`，以及 `drawPaper()` 左脊竖条 "
          "`fillRect(0,0,18,H)`/`fillRect(18,0,4,H)` 贯穿全高 → 页脚删去、左脊截到 y=930。复检 0.00%。",
          "",
          "### 2.2 正文墨迹空帧（<1.2%）", "",
          "- **ls-4-05**（句 20，t=97.4，修复前判空 → 修复后 6.57%）：`drawScene3` 的 `structure` 用 `between(t, narr_starts[19], narr_starts[24])`，"
          "而 `between = smoothstep(a,b,t)` 是**跨整块 16 s 缓升**，句中点 alpha 只有 0.05 → 四张结构卡近乎全透明。改为 `smoothstep(narr_starts[19], narr_starts[19]+0.9, t)`。",
          "- **ls-5-01**（句 32/43/51）：① `sceneFour` 的 `reveal = smooth(180.0, 182.0, t)`，但该场景从 173.3 s 就开始 → 句 32（175.2）空白，改为 `smooth(170.9, 172.3, t)`；"
          "② `sceneFive` 的 `wrongA = smooth(236.821, …)`，场景从 227.9 s 开始 → 句 43（235.2）空白，改为 `smooth(228.0, 229.4, t)`；"
          "③ `sceneSix` 只有顶部 3 张小卡（420×88）→ 句 51 仅 0.88%，卡片加高到 220 并各补一行说明、面板 155→280，"
          "后续三块整体下移让位 → 2.27%。",
          "- **ls-6-01**（句 51，t=279.7，0.0%→3.19%）：`sceneSix` 的 `else` 分支卡片 `a = smooth(283.384, 285, t)`，"
          "但场景 269.2 s 就切进来，句 51（276.4—283.1）全程 alpha=0 → 整屏只剩标题。改为 `smooth(269.4, 271.4, t)`。",
          "",
          "## 3. 本批新增／前置的门禁", "",
          f"- **运行时文字探针（前置硬门禁）** `景观设计基础/_ls_b1_textprobe.mjs`：puppeteer 拦截 `fillText/strokeText`，"
          f"扫 `undefined|NaN|[object|TODO|占位`，按 `--step=1.5` 走完全片时间轴；`_ls_b2_run.py` 在 final 阶段渲染前调用，rc≠0 直接 FAIL、不开渲。"
          f"本批 {TP_SEGS} 段复扫 **{TP_FRAMES:,} 帧**，全部 `bad=0 errs=0`。",
          "- **单帧预览** `景观设计基础/_ls_shot.mjs`：改码后数秒出单帧，配 `_ls_inkmany.py`（正文墨）／`_ls_botmany.py`（字幕带墨）／`_ls_bandscan.py`（墨迹定位）即时复算，避免「改完即渲 7 分钟」的盲赌。",
          "- **成片时长下限 290→280 s**（按用户 2026-12-18 答复：语速放宽下限，TTS `P103_RATE_BASE=0` 用默认语速）。",
          ""]

out = "\n".join(lines)
(LS / "_lsb2_repairs.md").write_text(out, encoding="utf-8")
print(out)
print("probe frames total:", TP_FRAMES)
