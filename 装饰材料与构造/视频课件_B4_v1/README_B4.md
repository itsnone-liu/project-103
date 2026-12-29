# 《装饰材料与构造》B4 视频课件 v1

## 范围

B4 共 10 段：

`zsg-9-01`—`zsg-9-05`、`zsg-10-01`—`zsg-10-05`

对应第 9 章装饰装修织物与卷材、第 10 章地面装饰装修构造。每段 54 句口播，成片时长 308.028—317.636 s，全部落在 280—320 s 内。

## 生产口径

- 模型：`llmapi.pro / gpt-6.2-sol`，`reasoning_effort=high`
- 语音：CosyVoice v2 · 龙小淳，`speech_rate=0.92`（`P103_RATE_BASE=-8`）
- 画面：WEB_2D canvas，1920×1080
- 字幕：硬字幕，画面内容缩放到 1920×1008，底部 72 px 深色字幕带；每段 54 条，来自 `## Narration`
- 编码：H.264 + AAC，24 fps
- 课程主线：材料是名词，构造是动词；每段收口到性能、制品规格、安装界面三问

## 文件

- `final_zsg-*.mp4`：10 段审核母版（硬字幕）
- `subs/final_zsg-*.ass`：对应字幕文件
- `token_ledger_B4.md` / `.csv`：按阶段记录的真实 token 用量
- `B4_成片抽帧.jpg`：10 段约 55% 处抽帧拼图（5 列 × 2 行）
- `manifest.json`：文件大小与 SHA256
- `manifest.sha256`：逐文件 SHA256 校验清单

## Token

按 `runs/<seg>/usage_ledger.jsonl` 的真实返回值汇总：

- Prompt：475,700
- Completion：955,823
- Total：1,431,523

阶段总计：

| 阶段 | Total |
|---|---:|
| Topic 脚本 | 301,649 |
| Topic 压稿/修稿 | 407,623 |
| Storyboard | 0 |
| Decide 步A | 83,354 |
| Decide 步B | 39,045 |
| Codegen | 317,034 |
| Codegen 重试 | 71,334 |
| Render/QA 修复 | 211,484 |
| TTS/剪辑（非 LLM） | 0 |
| **总计** | **1,431,523** |

TTS 与 ffmpeg 不计 token。明细见 `token_ledger_B4.md`。

## 校验

- 10/10 段 `qa: PASS`
- 10/10 段 `subs=band(54)`，每段 54 条 ASS 对白
- 10/10 段中央内容区抽帧审计无长段空白（每 2 s 采样，中央 ROI）
- 10/10 段 H.264 / 1920×1080 / AAC / 24 fps，时长均在 308.028—317.636 s
- 文件大小与 SHA256 以 `manifest.json` 为准

## 本轮修正记录

- `zsg-9-04`：TTS 实测 320.846 s，压稿 1382→1352 字后重录，最终 316.222 s。
- `zsg-9-01`：TTS 实测 317.636 s，未超 320 s 门禁，保留。
- `zsg-9-02`：首版 codegen 语法错误，自动重生成后通过。
- `zsg-10-01`：清理与种子稿同名的旧音频缓存，按新稿重录（308.530 s）；渲染 `routes is not defined` 自动修复 1 轮后通过。
- `zsg-10-04`：渲染 `scene53 is not defined` 自动修复 1 轮后通过。
- `zsg-10-05`：渲染 `setLineDash` 报错 → 自动修复 1 轮后暴露 `dimensionV` 内 `y` 未定义；自动修复第 2 轮未命中，手工改为 `y2-20` 后重渲染通过。
