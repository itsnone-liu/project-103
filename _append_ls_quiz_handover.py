# -*- coding: utf-8 -*-
"""_append_ls_quiz_handover.py — 给交接记录_景观设计基础_v1.md 追加 §12 随堂测验交付。"""
from pathlib import Path

P = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\交接记录_景观设计基础_v1.md")
ADD = """

## 12. 随堂测验交付（2026-12-18｜62 题＝全课 62 段每段 1 题）

### 12.1 交付物与实测数字

- **62/62 题**：与全课 62 段一一对应（绪论 1＋ch1—11 各 5＋ch12 6）；单选 38／简答 24（每 5 段 3 单选＋2 简答，由 `_quiz_lib.qtype_plan` 固定分配）。
- 正文 `景观设计基础/随堂测验题_v1.md` **57,058 B**，SHA256 `0e00f4f54fb203ba835bb938c7caaf1069c88bd14d4f43e35dee8258e1601125`；题源 `runs/_quiz_ls/<seg>.json` 62 件（`runs/` 不入 Git）。
- 每题含：题型／时间点（`audio/timing_<段>.json` 句级 starts–ends，MM:SS–MM:SS）／题干／选项或要点／答案／依据（复述答案句原文）。
- 门禁：`_quiz_lib` 全量校验 **62/62、0 问题**（时间点 34.6%—76.5%，句号 20—46，单选 4 个唯一选项、答案下标正确，简答 2—4 条要点，解析含原句前 10 字，数字逐字出自本段口播，零禁用语、零软件名）；索引表 62 行／正文 62 节，段号无缺无重。审计证据 `_quiz_ls_audit.json`。
- 网盘 `/apps/ss2archive/103/景观设计基础/随堂/` 2 件（`随堂测验题_v1.md`＋`manifest_suitang.json` 219 B，共 57,277 B），下载回比对 2/2 件 SHA256 一致（`_quiz_ls_archive_verify.json`）。

### 12.2 产线与脚本（可复跑）

- 规程 `runs/_quiz_ls/_BRIEF.md`（生成器 `_quiz_ls_brief.py`）＋自检 `_quiz_ls_check.py`＋质量复核 `_quiz_ls_qa.py`＋题干补修 `_quiz_ls_stemfix.py`。
- `_quiz_lib.COURSE` 已加 `"ls": "景观设计基础"`；`build("ls")` 装配 md；`_quiz_ls_audit.py` 出审计；`_quiz_ls_archive.py` 上传＋回验；`_quiz_stats_table_ls.py` 更新统计表；`_ledger_quiz_ls.py` 入账 CSV／归档台账／status_events。
- 统计表扩为六门 372 题（单选 228／简答 144）；课程台账归档件数按明细重算 498→652（原值漏计 B3 152 件）。

### 12.3 遗留

- 若后续重渲改动口播，须按新句级 timing 重跑 `_quiz_ls_check.py` 复核时间点与数字一致性。
"""
t = P.read_text(encoding="utf-8")
assert "## 12." not in t
P.write_text(t.rstrip("\n") + ADD, encoding="utf-8")
print("ok", P.stat().st_size)
