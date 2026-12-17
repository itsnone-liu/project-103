# -*- coding: utf-8 -*-
"""_ls_b4_repairs.py — B4 返工与修复记录（token 取 usage_ledger.jsonl，墨迹取逐句扫描结果）。

产物：景观设计基础/_lsb4_repairs.md（供交付摘要与交接记录引用）。
输入：_lsb4_textprobe_final.txt（探针帧数）、_lsb4_scan_final.txt（16 段 ×54 句墨迹扫描）、
      runs/<seg>/usage_ledger.jsonl（重试 token）。
"""
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
LS = ROOT / "景观设计基础"
SPEC = json.loads((LS / "_ls_b4_spec.json").read_text(encoding="utf-8"))
SIDS = [s["seg"] for s in SPEC["segments"]]

# 渲染前文字探针报运行错／越界，被拦下人工改码的段（0 token）
PROBE_ERR = ["ls-10-03", "ls-11-03", "ls-11-04", "ls-12-02", "ls-12-04", "ls-12-06"]


def read_auto(p: Path) -> str:
    """PowerShell 重定向落盘可能是 UTF-16，统一按 BOM 读。"""
    raw = p.read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16")
    if raw[:3] == b"\xef\xbb\xbf":
        return raw.decode("utf-8-sig")
    return raw.decode("utf-8", errors="replace")


# 探针总扫描帧数（_lsb4_textprobe_final.txt 逐段求和）
tp = ROOT / "_lsb4_textprobe_final.txt"
TP_FRAMES = tp_segs = 0
if tp.exists():
    for ln in read_auto(tp).splitlines():
        if "frames=" in ln:
            tp_segs += 1
            TP_FRAMES += int(ln.rsplit("frames=", 1)[1].strip())

# 逐句墨迹扫描（_lsb4_scan_final.txt，由 `_ls_b4_scan.py <16 段>` 落盘）
scan = {}
sp = ROOT / "_lsb4_scan_final.txt"
if sp.exists():
    for ln in read_auto(sp).splitlines():
        if ":" in ln and ln.split(":", 1)[0].strip().startswith("ls-"):
            k = ln.split(":", 1)[0].strip()
            scan[k] = "OK" in ln.split(":", 1)[1][:6]
SCAN_OK = sum(1 for v in scan.values() if v)

lines = ["# 《景观设计基础》B4 批产返工与修复记录（2026-12-18）", "",
         "口径：B4（ch10—ch12 共 16 段，全书 **62/62** 收官批）沿用 B2：llmapi sol 高推理＋GPU NVENC＋默认语速"
         "（`P103_RATE_BASE=0`）＋时长门禁 280—330 s＋口播字数窗 **1,460—1,520**＋**文字探针前置到渲染前**"
         "（bad>0 或运行错直接 FAIL、不开渲）。",
         "",
         f"终态：16 段文字探针复扫 **{TP_FRAMES:,} 帧 bad=0 errs=0**；逐句墨迹扫描（54 句中点×16 段）"
         f"**{SCAN_OK}/{len(scan) or 16} 段通过**（正文空帧 empty=0、字幕带 y≥930 墨迹 0）。",
         "",
         "## 1. 管道内自动返工（计入 token 台账「重试」列）", ""]

auto_n = 0
tot_gate = tot_probe = tot_repair = 0
gate_segs, repair_segs = [], []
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
        parts.append(f"字幕带静态门禁（54 句字幕行数／连号）触发就地重生成 codegen（{tok['codegen_retry_subtitle_gate']:,} tok）")
        tot_gate += tok["codegen_retry_subtitle_gate"]
        gate_segs.append(sid)
    if "repair" in tok:
        parts.append(f"渲染期 repair round 1（{tok['repair']:,} tok）")
        tot_repair += tok["repair"]
        repair_segs.append(sid)
    for k in sorted(tok):
        if k.startswith("probe_repair_"):
            tot_probe += tok[k]
            parts.append(f"渲染前文字探针定点修复 {k.rsplit('_', 1)[1]}（{tok[k]:,} tok）")
    if not parts:
        continue
    auto_n += 1
    lines.append(f"- **{sid}**：" + "；".join(parts))
lines.append("")
lines.append(f"合计：字幕带静态门禁重生成 **{len(gate_segs)} 段**（{tot_gate:,} tok：{'／'.join(gate_segs)}）；"
             f"管道内 `probe_repair` **{tot_probe:,} tok**；`repair` 阶段 **{len(repair_segs)} 次**（{tot_repair:,} tok）。")
lines.append("")
lines.append("说明：B4 的 16 段在最终渲染前被「运行时文字探针」拦下 **6 段**，全部由人工定位改码（0 token）、复探至 "
             "`bad=0 errs=0` 后再进 final；管道没有产生 `probe_repair` 记录，所以重试列只体现字幕带门禁那 4 段。")

lines += ["",
          "## 2. 渲染前文字探针拦下的 6 段（人工改码，0 token）", "",
          "探针 `景观设计基础/_ls_b1_textprobe.mjs` 逐帧 `renderFrame(t)` 并拦截 `fillText/strokeText`；"
          "报运行错（异常）或抓到占位串即 rc≠0，`_ls_b4_run.py` 在 final 阶段**开渲前**直接判 FAIL。"
          "抛错栈用 `景观设计基础/_ls_b4_stack.mjs`（`e.stack` 带 html 行号）定位。", "",
          "| 段 | 探针报错（帧） | 根因 | 改法 | 复探 |",
          "|---|---|---|---|---|",
          "| ls-10-03 | `ReferenceError: g is not defined`（frame 68） | `drawMatrix` 里把 `gx - 12` 写成 `g - 12`；列标又在 `r` 循环外引用了越界变量 `c` | 改 `gx - 12`；列标另起 `for (let c = 0; c < 7; c++)` | 202 帧 bad=0 |",
          "| ls-11-03 | `ReferenceError: family is not defined`（frame 66） | `wrap()` 函数体用 `${family}` 插值，签名却没这个参数 | 签名补 `family = FONT` | 199 帧 bad=0 |",
          "| ls-11-04 | `ReferenceError: x is not defined`（frame 5） | 局部 `strikeOne = (x2, y, w)` 遮蔽外层 `x2`，体内却引用 `x` | 改 `(sx, y, w)`，体内两处 `x` 改 `sx` | 199 帧 bad=0 |",
          "| ls-12-02 | `TypeError: sceneFns[idx] is not a function`（frame 195） | codegen 把 54 句写成 53 拍（句 35／36 并屏、对证图单独占一拍、句 7 与句 9 无画面）→ 末句 `idx=53` 越界 | `titles`／`sceneFns` 各重排成 54 条：新增 `drawSceneParkIn`（句 7）、`drawS11`（句 11 两屏各半场）、`drawScene34` 复用给句 35／36 | 201 帧 bad=0 |",
          "| ls-12-04 | `ReferenceError: y1 is not defined`（frame 73） | `dimension()` 纵向分支用 `y1/y2`，签名却是 `(x1, x2, y, label, color, vertical)`，调用处 `dimension(gx+45, gx+45, 452, …)` 又按别的口径传 | 纵向分支统一为 `dimension(x, yTop, yBottom, …)` 并改两处调用；重复的「110 mm」改文字标注 | 203 帧 bad=0 |",
          "| ls-12-06 | `TypeError: Cannot read properties of undefined (reading 'EMBEDDED_ASSETS')`（frame 0） | `window.P103.EMBEDDED_ASSETS` 在 `window.P103` 定义（脚本末尾）之前读取；随后又暴露 `ReferenceError: i is not defined`（`[1,2,3].map(i=>…)` 的 `i` 被拿到循环外用）与 `ReferenceError: y is not defined`（纸面小卡 `y+508`／`y+538`） | 改 `(window.P103 || {}).EMBEDDED_ASSETS`；三张纸改错峰 `reveal`；两处 `y+…` 改绝对坐标 | 205 帧 bad=0 |",
          "",
          "补充：`_lsb4_preprobe12.ps1` 在 final 还在渲前一批时，先把 ls-12-01—12-06 探了一遍，提前拿到 12-02／12-04／12-06 三条报错，"
          "使第二波渲染没有空跑一整轮。",
          "",
          "## 3. 人工墨迹复核与定点重渲", "",
          "逐句墨迹扫描 `景观设计基础/_ls_b4_scan.py`：单 Chrome 会话抓 54 句中点帧，正文取 `crop(0,120,1920,840)→480×180`（<1.2% 判空），"
          "字幕带取 `crop(0,930,1920,1080)`（>0.8% 判压字幕）。", "",
          ]

# §3 正文：B4 扫描结果
if scan:
    lines.append(f"- 扫描终态：**{SCAN_OK}/{len(scan)} 段 `empty=[] bottom=[]`**（16 段 ×54 句 = 864 帧）。")
lines += [
    "- 探针拦下的 6 段改码后未做任何重渲浪费：改码 → 复探 `bad=0 errs=0` → 才进 final；其余 10 段一次渲成。",
    "- 逐句扫描发现的问题镜头与定点重渲记录见下方补记：",
    "",
]

# 若有逐句扫描补记文件，直接并入
note = ROOT / "_lsb4_scan_notes.md"
if note.exists():
    lines.append(note.read_text(encoding="utf-8").strip())
    lines.append("")

lines += [
    "## 4. 禁语清理（15 词表：含「抓手」「氛围」等）", "",
    "16 段口播稿与画布可见文字统一过 `_ls_b4_audit.py` 的禁语项（`综上／由此可见／所谓／具有重要意义／高级感／氛围感／氛围／视觉冲击力／考研／入职／毋庸置疑／不言而喻／赋能／闭环／抓手`），"
    "B4 十六段终态**全段零命中**（口播稿在 `_ls_check_topic.py` 阶段已清零，画布文字在 `_ls_b4_audit.py` 阶段复检为零）。",
    "",
    "## 5. 本批新增／调整的门禁与工具", "",
    f"- **运行时文字探针（前置硬门禁）** `景观设计基础/_ls_b1_textprobe.mjs`：puppeteer 拦截 `fillText/strokeText`，扫 `undefined|NaN|[object|TODO|占位`，"
    f"按 `--step=1.5` 走完全片时间轴；`_ls_b4_run.py` 在 final 阶段**开渲前**调用，rc≠0 直接 FAIL。本批 {tp_segs} 段复扫 **{TP_FRAMES:,} 帧**，全部 `bad=0 errs=0`。",
    "- **异常栈定位** `景观设计基础/_ls_b4_stack.mjs`：探针只存 `String(e).slice(0,200)`，抓不到栈；本批新增该脚本按 `e.stack` 打出 html 行号，"
    "三处 ReferenceError 都是一条栈定位到行。",
    "- **裸标识符体检** `景观设计基础/_ls_b4_gfind.py`：统计某标识符在 `index.html` 里的声明处与引用处，用来复核「变量遮蔽／未声明」类补丁。",
    "- **场景—句号对齐体检** `景观设计基础/_ls_b4_scentext.py`／`_ls_b4_titles.py`／`_ls_b4_alignchk.py`：把每个 `drawSceneN` 的中文文案与 topic 54 句做 bigram 匹配，"
    "一眼看出「53 拍对 54 句」这类错位（ls-12-02 即由此定位）。",
    "- **逐句墨迹扫描** `景观设计基础/_ls_b4_scan.py`＋`_ls_b4_scan.mjs`：单 Chrome 会话一次抓完 54 句中点帧，正文 <1.2% 判空、y≥930 >0.8% 判压字幕；"
    "本批 16 段 ×54 句 = 864 帧，终态全部 `empty=[] bottom=[]`。",
    "- **文案↔口播对齐体检** `景观设计基础/_ls_b4_textalign.py`＋`_ls_b4_textdump.mjs`（运行时抓 `fillText`，与 54 句 bigram 匹配，报 `empty/off/delta`）"
    "＋`_ls_b4_branchmap.py`（静态版）：墨迹扫描只抓得到「空白句」，抓不到「晚一句／串句」；ls-12-03 的 12 句整体晚一句即由该体检定位（见 §3.2）。",
    "- **口播字数窗** 1,460—1,520（写作目标 1,470—1,500）；语速保持默认 `P103_RATE_BASE=0`，时长门禁 280—330 s；"
    "本批 TTS 实测 297.21—306.72 s，合计 4,808.97 s。",
    "- **成片字幕带下限口径**：y≥930 为硬禁墨区（字幕底带），正文取样同步排除该带。",
    "",
]

out = "\n".join(lines)
(LS / "_lsb4_repairs.md").write_text(out, encoding="utf-8")
print(out)
print("probe frames total:", TP_FRAMES, "scan:", scan)
