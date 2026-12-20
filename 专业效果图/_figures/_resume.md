# 配图产线状态（专业效果图 / 14731）——已收官

- 画面规格：1600×1200；96 幅＝12 章×8，图号 `fig-01-01 … fig-12-08`。
- 状态（2026-12-20）：**SVG 96/96、PNG 96/96、`_figs_qa.py` 96/96 PASS、`_figs_layout_qa.py` 96/96 PASS**。
- 类配额：A 17／B 47／C 10／F 22（由读本《配图位规划》表冻结决定；对照 14733＝A25／B45／C12／F14）。
- 生成通道（两个都为 `gpt-6.3-astra`，effort=high）：
  1. **gpt 直连（codex 代理 8080，端点 `astra`）**：ch01—ch07 全 8 批 ＋ ch08 b0，共 15 批；五小时额度满后 503→401，停。
  2. **llmapi.pro 直连（端点 `astra_llmapi`）**：余 9 批（ch08 b1、ch09—ch12 各 2 批），用户令「换通道」；单批 142—305 s，2—3 并发。
- 复现命令（cwd = `专业效果图\`）：
  1. `python -X utf8 _figs_run_all.py 3`（跳过已存在 SVG）
  2. `python -X utf8 _figs_render.py`（Edge headless，失败自动走 playwright 兜底）
  3. `python -X utf8 _figs_qa.py` / `_figs_layout_qa.py`
  4. `python -X utf8 _figs_catalog.py` → `_figs_manifest.py`
- 本轮修过的坑：`_figs_qa.py` 忽略 `xmlns:xlink` 误报、`currentColor` 合法、C 类文字下限 5（其余 8）；`fig-11-02` 重复属性 `orient="auto"` 去重；llmapi 两批挂起（>10 min 无输出）→ kill 后重跑/`_figs_gen.py 11 1` 单批补齐。
- 产出：`_figures\svg\`、`_figures\png\`、`_figures\figure_catalog.md`、`_figures\_manifest_figs_v1.0.json`、`_figures\_gen_log.jsonl`。
- 注：`.gitignore` 含 `*.svg` `*.png`，图像本体不入库。
