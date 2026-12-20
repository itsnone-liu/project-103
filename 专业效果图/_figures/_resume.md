# 配图产线续跑状态（专业效果图 / 14731）

- 画面规格：1600×1200，类配额按 bible（B≈40%／A≈30%／C≈15%／F≈15%），96 幅＝12 章×8。
- 生成通道：**gpt 直连（codex 代理 8080）astra 6.3**（`pipeline/llm.py` 端点名 `astra`，`effort=high`，`max_tokens=65536`）。
- 状态（2026-12-20 停点）：**SVG 60/96，PNG 60/96，`_figs_qa.py` 60/60 PASS，`_figs_layout_qa.py` 60/60 PASS**。
  - 已完成：ch01—ch07 全 8 幅（fig-01-01…fig-07-08）＋ ch08 前 4 幅（fig-08-01…04）。
  - 待生成（9 批 36 幅）：ch08 b1（fig-08-05…08）、ch09—ch12 各 2 批。
- 停机原因：gpt 5 小时额度耗尽（先 503「No available accounts」，后 401 invalid_api_key），用户口径＝2 小时后再继续。
- 续跑命令（在 `专业效果图\` 下设 cwd）：
  1. `python -X utf8 _figs_run_all.py 2`  # 自动跳过已存在 SVG，只跑缺的 9 批；单批约 5—8 分钟，2 并发
  2. `python -X utf8 _figs_render.py`     # SVG→PNG（Edge headless；失败自动走 playwright 兜底）
  3. `python -X utf8 _figs_qa.py`         # 结构/配色/禁语/尺寸/非空白/图号水印
  4. `python -X utf8 _figs_layout_qa.py`  # 版面几何（越界/文本互压/字号<15）
  5. `python -X utf8 _figs_catalog.py` → `python -X utf8 _figs_manifest.py`
- 已知修正（已进脚本）：`_figs_qa.py` —— 忽略 `xmlns:xlink` 的 http 误报；`currentColor` 视为合法值；C 类图版文字下限 5（其余 8）。
- 产出位置：`_figures\svg\`（源）、`_figures\png\`（1600×1200 栅格）、`_figures\_gen_log.jsonl`（每批模型/耗时/token）。
- 注：`.gitignore` 含 `*.svg` `*.png`，图像本体不入库；脚本、catalog、manifest 入库。
