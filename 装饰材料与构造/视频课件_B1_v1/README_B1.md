# 《装饰材料与构造》B1 视频课件 v1

## 范围

B1 共 11 段：

`zsg-00`、`zsg-1-01`—`zsg-1-05`、`zsg-2-01`—`zsg-2-05`

每段 54 句口播，成片时长 308.875—319.042 s；目标区间 280—320 s，全部落在上限内。

## 生产口径

- 模型：`llmapi.pro / gpt-6.2-sol`，`reasoning_effort=high`
- 语音：CosyVoice v2 · 龙小淳，`speech_rate=0.92`（`P103_RATE_BASE=-8`）
- 画面：WEB_2D canvas，1920×1080
- 字幕：硬字幕，画面内容缩放到 1920×1008，底部 72 px 深色字幕带；每段 54 条，来自 `## Narration`
- 编码：H.264 + AAC，25 fps

## 文件

- `final_zsg-*.mp4`：11 段审核母版（硬字幕）
- `subs/final_zsg-*.ass`：对应字幕文件
- `token_ledger_B1.md` / `.csv`：按阶段记录的真实 token 用量
- `B1_成片抽帧.jpg`：11 段约 200 s 处抽帧拼图
- `manifest.json`：文件大小与 SHA256

## Token

按 `runs/<seg>/usage_ledger.jsonl` 的真实返回值汇总：

- Prompt：344,047
- Completion：617,939
- Total：961,986

TTS 与 ffmpeg 不计 token。明细见 `token_ledger_B1.md`。

## 校验

- 11/11 段 `qa: PASS`，`blank_frames=0`
- 11/11 段 `subs=band(54)`
- 11/11 段 H.264 / 1920×1080 / AAC
- 文件大小与 SHA256 以 `manifest.json` 为准
