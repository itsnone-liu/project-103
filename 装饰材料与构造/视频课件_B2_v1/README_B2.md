# 《装饰材料与构造》B2 视频课件 v1

## 范围

B2 共 15 段：

`zsg-3-01`—`zsg-3-05`、`zsg-4-01`—`zsg-4-05`、`zsg-5-01`—`zsg-5-05`

对应第 3 章陶瓷、第 4 章玻璃、第 5 章塑料。每段 54 句口播，成片时长 301.375—319.167 s，全部落在 280—320 s 内。

## 生产口径

- 模型：`llmapi.pro / gpt-6.2-sol`，`reasoning_effort=high`
- 语音：CosyVoice v2 · 龙小淳，`speech_rate=0.92`（`P103_RATE_BASE=-8`）
- 画面：WEB_2D canvas，1920×1080
- 字幕：硬字幕，画面内容缩放到 1920×1008，底部 72 px 深色字幕带；每段 54 条，来自 `## Narration`
- 编码：H.264 + AAC，25 fps
- 课程主线：材料是名词，构造是动词；每段收口到性能、制品规格、安装界面三问

## 文件

- `final_zsg-*.mp4`：15 段审核母版（硬字幕）
- `subs/final_zsg-*.ass`：对应字幕文件
- `token_ledger_B2.md` / `.csv`：按阶段记录的真实 token 用量
- `B2_成片抽帧.jpg`：15 段约 200 s 处抽帧拼图（3 列 × 5 行）
- `manifest.json`：文件大小与 SHA256
- `manifest.sha256`：逐文件 SHA256 校验清单

## Token

按 `runs/<seg>/usage_ledger.jsonl` 的真实返回值汇总：

- Prompt：715,747
- Completion：1,367,239
- Total：2,082,986

TTS 与 ffmpeg 不计 token。明细见 `token_ledger_B2.md`。

## 校验

- 15/15 段 `qa: PASS`
- 15/15 段 `subs=band(54)`，每段 54 条 ASS 对白
- 15/15 段中央内容区抽帧审计无长段空白
- 15/15 段 H.264 / 1920×1080 / AAC，时长均 ≤ 319.17 s
- 文件大小与 SHA256 以 `manifest.json` 为准

## 本轮修正记录

- `zsg-4-03`：codegen 长请求两次超时；第三次限制单次输出上限后完成，并手工修复 `y` 未定义。
- `zsg-3-04`：`reveal()` 形参错位导致整个内容层透明；修正后重渲染，主体图解恢复。
- `zsg-4-01`：转场遮罩未按时间门控，导致 47.96—52.58 s 画面被纸色盖住；修正后重渲染。
- 以上修正均只重渲染，不新增 LLM token；台账仍按实际调用记录。
