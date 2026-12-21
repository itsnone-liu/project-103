# -*- coding: utf-8 -*-
"""_quiz_mz_brief.py — 生成 runs/_quiz_mz/_BRIEF.md（《模型制作》62 段随堂题出题规程＋逐段任务表）。"""
import sys
from pathlib import Path

sys.path.insert(0, r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
from _quiz_lib import seg_list, qtype_plan, title, timing  # noqa: E402

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
P = ROOT / "runs" / "_quiz_mz" / "_BRIEF.md"
P.parent.mkdir(parents=True, exist_ok=True)

segs = seg_list("mz")
plan = qtype_plan("mz")
n_dan = sum(1 for s in segs if plan[s] == "单选")

HEAD = f"""# 《模型制作》随堂题出题规程（runs/_quiz_mz）

目标：给 {len(segs)} 段视频各出 **1 道随堂题**，写成 `runs/_quiz_mz/<seg>.json`，供 `_quiz_lib.py` 校验后装配成 `模型制作/随堂测验题_v1.md`。

## 一、输入（只读这两处，不许引入口播以外的事实）

1. `runs/<seg>/topic-<seg>.md` —— 末节「## 口播稿（逐句…）」是**该段 54 句口播原文**（编号 1—54），前面还有「逐节脚本要点」可看教学重点。
2. `audio/timing_<seg>.json` —— `texts[]`（54 句）、`starts[]`/`ends[]`（秒）、`total`。**以 texts[] 为准**（与 topic 口播稿一致）。

## 二、输出：`runs/_quiz_mz/<seg>.json`（UTF-8，无 BOM，JSON 对象）

单选（`qtype` = `"单选"`）：

```json
{{
  "seg": "mz-1-01",
  "qtype": "单选",
  "sent_no": 20,
  "stem": "……提问句……？",
  "options": ["选项A", "选项B", "选项C", "选项D"],
  "answer_index": 0,
  "answer_points": [],
  "analysis": "口播说：“<第 sent_no 句原文>”。……一两句解释为什么选它。"
}}
```

简答（`qtype` = `"简答"`）：

```json
{{
  "seg": "mz-1-03",
  "qtype": "简答",
  "sent_no": 26,
  "stem": "……提问句……？",
  "options": [],
  "answer_index": null,
  "answer_points": ["要点1", "要点2", "要点3"],
  "analysis": "口播说：“<第 sent_no 句原文>”。……一两句串起要点。"
}}
```

## 三、硬门禁（脚本会卡，任一不过就退回）

1. **题型**：必须等于本 brief 第四节表里给的那一格（全课 单选 {n_dan}／简答 {len(segs) - n_dan}，每 5 段 3 单选＋2 简答，不许自改）。
2. **句号 `sent_no`**：必须是**答案要点所在那一句**的编号，且落在该段「允许句号」区间内（表里已按 `starts/total ∈ [20%, 85%]` 算好，越界即 FAIL）。
3. **题干 `stem`**：8—80 字（中文按字符计），一句问话，末字用「？」；不得出现「以下哪项不是」这类绕弯否定堆叠，一题只问一件事。
4. **单选**：`options` 恰好 4 条、四条互不相同、每条 ≤42 字、`answer_index` 是 0—3 的整数；正确项必须被口播原文直接支持，三条干扰项必须能被本段口播证伪（常见错法：数字调包、主体对调、把 A 的职责安给 B、把结论反过来说）。不许「以上都对/都不对」。
5. **简答**：`answer_points` 2—4 条、每条 ≤46 字；要点必须在本段口播里说得出出处，按口播顺序列。
6. **解析 `analysis`**：**必须以 `口播说：“<第 sent_no 句原文>”。` 开头**（原文逐字复制，标点也照抄），后面再补 1—2 句为什么。校验会比对「该句原文前 10 个字必须在解析里出现」。
7. **数字**：题干、选项、要点、解析里出现的**任何阿拉伯数字 token**（如 25、300、45）都必须**逐字出现在本段 54 句口播里**。最稳的做法：只用你引用的那一句里出现过的数字，别自己算新数、别把「1.2 米」写成「1.2m」。
8. **禁用词**（题干、选项、要点、解析四处全查）：综上、由此可见、所谓。
9. **零软件名／零英文**：正文一律不许出现英文或软件名（CAD／PS／SU／SketchUp／Revit／Rhino／Blender／V-Ray 等），出现即 FAIL。中文字符串里的阿拉伯数字不算英文。**模型制作素材一律称「模型材料」「板材」「胶」「刀」「砂纸」**，不点名具体品牌。
10. **不报图号**：不许写「图 10-1」「图 12-4」这类对证位号（口播里没有）。
11. **只用本段口播**：不得引入口播没讲的教材知识、行业常识或外部数字（校验会拦数字，但不拦「编事实」——那属于质量事故）。
12. **一题只考本段核心教学点**：优先取该段中段（40%—70% 时间）讲「判据／数字／口诀／反例」的那一句，别考开场寒暄、别考片尾「下一段 mz-XX」。

## 四、逐段任务表（{len(segs)} 段）

| # | 段 | 题型 | 允许句号 | 段标题 |
|---|---|---|---|---|
"""

rows = ["| # | 段 | 题型 | 允许句号 | 段标题 |", "|---|---|---|---|---|"]
for i, seg in enumerate(segs, 1):
    tj = timing(seg)
    tot, st = tj["total"], tj["starts"]
    ok = [k + 1 for k in range(len(st)) if 0.20 <= st[k] / tot <= 0.85]
    rows.append(f"| {i} | {seg} | {plan[seg]} | {min(ok)}—{max(ok)} | {title(seg)} |")

TAIL = """
> 说明：**段标题只是索引**，一切以 `runs/<seg>/topic-<seg>.md` 的实际内容为准。

## 五、自检（写完必跑，必须 0 问题）

```
cd D:\\qjcNetDiskDownload\\deepseek-harness\\project\\103
python -X utf8 _quiz_validate.py mz <seg1> <seg2> ...
```

脚本会报：缺文件／JSON 解析失败／题型与配额不符／句号越界／时间点不在中段／题干长度／选项数／答案下标／要点数／解析未引用原句／数字越界／禁用套话。**报错就改到 0 条为止**，不要交带病文件。

## 六、回复格式（必须逐段一行，缺行视为未完成）

```
<seg> | <题型> | 第<sent_no>句 | <MM:SS–MM:SS> | <题干前 24 字>
```

末尾一行：`批次完成：<n>/<n>，校验 0 问题`
"""

P.write_text(HEAD + "\n".join(rows) + "\n" + TAIL, encoding="utf-8")
print("brief ok", P.stat().st_size, "B;", len(rows) - 2, "rows;", "单选", n_dan, "简答", len(segs) - n_dan)
print("\n".join(rows[:6]))
print("\n".join(rows[-3:]))
