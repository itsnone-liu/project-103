# z-method-migration —— z 方法论在 103 项目的迁移实验库

三媒介六件作品 ＋ 三条对照轴（作者轴：我/astra/sol；模型轴：astra vs sol；内容域轴：历史讲解 vs 空间设计）的完整实验记录。全部产出走同一骨架：**严谨规格 → 单轮生成 → 外部审计链 → 诚实台账 → 双通道交付**，物理层（web2d 渲染契约、audio.py 时钟链、字幕铁律）复用 103 产线，没有重造轮子。

## 读法

1. 先读 `报告_103方法迁移总结_v2.md`（全量总结：过程/结果/技术方法/数据/终评），v1 是作品 1–4 的当日首篇细节。
2. 想复现某件作品：进对应目录，从 prompt（design_prompt.md 或 prompt_stage1.md＋prompt_contract.md）→ storyboard.md → generate_*.py → code/index.html 顺读。
3. `src_<stage>_<HHMMSS>.html` 是过程快照，命名即修复演进证据：`src_codegen` 首版 → `src_repair_*` 各修复轮 → `src_handpatch` 手补后。code/index.html 是终版。
4. token 消耗全为 usage=null（代理不回传），台账如实记 0；TTS（dashscope cosyvoice）是唯一付费 API，按字符数记账。

## 目录

```
报告_103方法迁移总结_v1.md / _v2.md   总结报告（v2 为准）
sources/                              教材原文提取（唯一事实来源）
works/                                互动课件 ×2（单文件离线 HTML）
  isd3-餐桌的涟漪/                    《室内空间设计》3.1–3.2 ｜生活场景平面＋真实几何计算
  dh2-十四号椅/                        《现代设计史》2.4 ｜爆炸拆解目录图
videos/                               叙事视频 ×4（1080p24 MP4，成片在网盘）
  dhz-c2-05/   A 版 ｜§2.5 ｜内容作者=我（54 句逐字教材原文）｜1 修复轮＋3 手补
  dhzb-c2-05/  B 版 ｜§2.5 ｜astra 全权｜1 修复轮 0 手补（含 2 起事故教训→文件传参＋快照）
  dhzc-c2-05/  C 版 ｜§2.5 ｜sol 全权｜3 修复轮＋1 手补｜人类观感终评最差（对照轴价值所在）
  isd-c6-06/    内容域版｜§6.6 空间设计｜astra 全权｜0 修复轮 0 手补｜运动密度 3.2× 于历史域
```

## 依赖（复现需要）

- 103 产线根：`pipeline/`（llm.py 注册 astra/sol → codex-proxy:8080 effort=high；adapters/web2d 渲染）＋根目录 `audio.py`（TTS/门禁/审计/mux，scene json 须无 BOM UTF-8）
- 渲染：`D:\ComfyUI_windows_portable\python_embeded\python.exe -X utf8`，`P103_RENDER_SHARDS=4`，契约 `window.P103 = {duration, fps:24, 1920×1080, renderFrame(t)}`，纯 F(t)
- 声音：dashscope cosyvoice `cosy:cosyvoice-v2/longxiaochun_v2`，gap 0.25 / tail 1.5；时长门禁 280–330s
- TTS 为唯一计费 API；识图 QA 走本地 gpt-6.1-sol

## 核心数据速查

| 版本 | 作者/模型 | 域 | 时长 | 修复轮 | 手补 | 运动密度 |
|---|---|---|---|---|---|---|
| dhz A | 我 | 历史 | 308.67s | 1 | 3 | — |
| dhzb B | astra | 历史 | 330.33s | 1 | 0 | 0.0249 |
| dhzc C | sol | 历史 | 321.38s | 3 | 1 | 0.0375 |
| isd | astra | 空间 | 327.35s | 0 | 0 | **0.0789** |

人类观感终评：C 最差（短黑线/静止贴图/板正），A/B 各有千秋。诚实轴与观感轴正交——审计全过 ≠ 好看；QA 链必须带观感维度（v2 新增三条：观感问题、运动密度量化、按句对帧复核防接图采样伪影）。
