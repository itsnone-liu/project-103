# 《装饰材料与构造》B5 视频课件 v1

## 范围

B5 共 10 段：

`zsg-11-01`—`zsg-11-05`、`zsg-12-01`—`zsg-12-05`

对应第 11 章顶棚装饰装修构造、第 12 章墙柱面与部品部件装饰装修构造。每段 54 句口播，成片时长 306.333—317.917 s，全部落在 280—320 s 内。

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
- `token_ledger_B5.md` / `.csv`：按阶段记录的真实 token 用量
- `B5_成片抽帧.jpg`：10 段约 55% 处抽帧拼图（5 列 × 2 行）
- `manifest.json`：文件大小与 SHA256
- `manifest.sha256`：逐文件 SHA256 校验清单

## Token

按 `runs/<seg>/usage_ledger.jsonl` 的真实返回值汇总：

- Prompt：444,696
- Completion：875,765
- Total：1,320,461

阶段总计：

| 阶段 | Total |
|---|---:|
| Topic 脚本 | 255,124 |
| Topic 压稿/修稿 | 410,504 |
| Storyboard | 0 |
| Decide 步A | 86,637 |
| Decide 步B | 39,626 |
| Codegen | 353,548 |
| Codegen 重试 | 25,115 |
| Render/QA 修复 | 149,907 |
| TTS/剪辑（非 LLM） | 0 |
| **总计** | **1,320,461** |

TTS 与 ffmpeg 不计 token。明细见 `token_ledger_B5.md`。

## 校验

- 10/10 段 `qa: PASS`
- 10/10 段 `subs=band(54)`，每段 54 条 ASS 对白
- 10/10 段中央内容区抽帧审计无长段空白（每 2 s 采样，中央 ROI）
- 10/10 段 H.264 / 1920×1080 / AAC / 24 fps，时长均在 306.333—317.917 s
- 文件大小与 SHA256 以 `manifest.json` 为准

## 本轮修正记录

- `zsg-11-03`：渲染 `setLineDash` 报错，自动修复 1 轮后通过。
- `zsg-11-04`：TTS HTTP 400（口播开头含“☆”），改为“看三枚星标”后重录，最终 306.333 s。
- `zsg-11-05`：渲染 `rectOutline is not defined` 自动修复 1 轮；复渲后暴露 `SCENE_META` 少 1 条（场景 33 起标题错位、场景 53 越界），手工补入“第零查｜封板区成品保护”后重渲染通过。
- `zsg-12-01`：TTS 实测 322.518 s，压稿 1381→1352 字后重录，最终 317.542 s。
- `zsg-12-02`：渲染 `c is not defined` 自动修复 1 轮；复渲后暴露 `line()` 的 `dash` 收到非数组，手工加 `Array.isArray` 守卫后重渲染通过。
- `zsg-12-05`：首版 codegen 未过字幕带静态门禁，自动重生成 1 轮后通过。
