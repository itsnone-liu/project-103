# -*- coding: utf-8 -*-
"""_ls_b1_repairs.py — B1 返工与修复记录（token 从 usage_ledger.jsonl 取，成因取日志/人工复核）。

产物：景观设计基础/_lsb1_repairs.md（供交付摘要与交接记录引用）。
"""
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
LS = ROOT / "景观设计基础"
SPEC = json.loads((LS / "_ls_b1_spec.json").read_text(encoding="utf-8"))
SIDS = [s["seg"] for s in SPEC["segments"]]

# 人工复核确认的运行时缺陷成因（来自 _lsb1_final_<seg>.log 首轮报错行）
RUNTIME = {
    "ls-00": "首轮 `ReferenceError: tot is not defined`（全片 7,134 帧报错）",
    "ls-1-04": "`ReferenceError: y is not defined`（index.html:1035，t≈208.9 s 起）",
    "ls-2-01": "`TypeError: setLineDash 参数非法`（t≈291.4 s 起）",
    "ls-3-02": "`ReferenceError: Cannot access 'kind' before initialization`（t≈36.2 s 起）",
    "ls-3-03": "`TypeError: ctx is not a function`（t≈175.9 s 起）",
    "ls-3-05": "`TypeError: arcTo 需 5 个参数`（t=0 起，首帧即挂）",
}

lines = ["# 《景观设计基础》B1 批产返工与修复记录（2026-12-18）", "",
         "## 1. 管道内自动返工（计入 token 台账「重试」列）", ""]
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
    retry = {k: v for k, v in tok.items() if k in ("repair", "codegen_retry_subtitle_gate", "codegen_retry_static_gate")}
    if not retry:
        continue
    parts = []
    if "codegen_retry_subtitle_gate" in retry:
        parts.append(f"字幕带静态门禁触发就地重生成 codegen（{retry['codegen_retry_subtitle_gate']:,} tok）")
    if "codegen_retry_static_gate" in retry:
        parts.append(f"静态门禁触发就地重生成 codegen（{retry['codegen_retry_static_gate']:,} tok）")
    if "repair" in retry:
        cause = RUNTIME.get(sid, "渲染/QA 未过")
        parts.append(f"渲染期运行错 {cause} → repair round 1（{retry['repair']:,} tok）")
    lines.append(f"- **{sid}**：" + "；".join(parts))

lines += ["", "## 2. 人工复核后的定点修复（0 token，改码后重渲）", "",
          "- **ls-00**：repair 修好 `tot` 后，运行时文字探针查出两处 LLM 没动的画布缺陷："
          "① 页眉 `SECTION_NAMES[idx]` 拿句号（0—53）索引 6 项数组，第 8 句起右上角画出 `undefined`；"
          "② 第 53 句四张步骤卡里第三张只写了一个元素，`s[1]` 画出 `undefined`。各改 1—2 行后重渲（297.25 s）。",
          "- **ls-2-03**：18 点抽帧底部墨检出 1.25%——左脊竖条（x 0—20，全高 1080）和页脚 9 段短划＋两条宽条落在字幕带 y≥930。"
          "左脊截到 y=930、页脚装饰删去后重渲，复检 0.00%。",
          "- **ls-1-05**：正文墨检出第 24 句 1.18%（门禁 1.2%），对证为「六张 CP 卡 + 中下部整片留白」；"
          "按本段主题（全书流程地图：十二步与六次作业）补十二步章卡＋六条 CP 括号，并把句 24 的渐显由整句 5.5 s 收到 0.8 s；"
          "单帧复算正文墨迹 3.43%，再重渲。",
          "",
          "## 3. 新增门禁（本批起用）", "",
          "- **运行时文字探针** `景观设计基础/_ls_b1_textprobe.mjs`：puppeteer 拦截 `fillText/strokeText`，"
          "扫 `undefined|NaN|[object|TODO|占位`，并按 `--step` 走完全片时间轴。静态 `node --check` 与 VLM 抽帧都抓不到这类占位字，"
          "本批 16 段共扫 2,408 帧，修后全部 `bad=0`。",
          "- **单帧预览** `景观设计基础/_ls_shot.mjs`：改码后 5 秒内出单帧，避免「改完即渲 7 分钟」的盲赌。",
          ""]

out = "\n".join(lines)
(LS / "_lsb1_repairs.md").write_text(out, encoding="utf-8")
print(out[:3000])
