# 《装饰材料与构造》B3 视频课件 v1

## 范围

B3 共 15 段：

`zsg-6-01`—`zsg-6-05`、`zsg-7-01`—`zsg-7-05`、`zsg-8-01`—`zsg-8-05`

对应第 6 章金属、第 7 章装修涂料、第 8 章无机胶凝材料。每段 54 句口播，成片时长 298.177—319.633 s，全部落在 280—320 s 内。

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
- `token_ledger_B3.md` / `.csv`：按阶段记录的真实 token 用量
- `B3_成片抽帧.jpg`：15 段约 55% 处抽帧拼图（3 列 × 5 行）
- `manifest.json`：文件大小与 SHA256
- `manifest.sha256`：逐文件 SHA256 校验清单

## Token

按 `runs/<seg>/usage_ledger.jsonl` 的真实返回值汇总：

- Prompt：787,234
- Completion：1,900,232
- Total：2,687,466

阶段总计：

| 阶段 | Total |
|---|---:|
| Topic 脚本 | 466,238 |
| Topic 压稿/修稿 | 798,116 |
| Storyboard | 0 |
| Decide 步A | 126,286 |
| Decide 步B | 58,803 |
| Codegen | 694,463 |
| Codegen 重试 | 317,738 |
| Render/QA 修复 | 225,822 |
| TTS/剪辑（非 LLM） | 0 |
| **总计** | **2,687,466** |

TTS 与 ffmpeg 不计 token。明细见 `token_ledger_B3.md`。

## 校验

- 15/15 段 `qa: PASS`
- 15/15 段 `subs=band(54)`，每段 54 条 ASS 对白
- 15/15 段中央内容区抽帧审计无长段空白（每 2 s 采样，中央 ROI）
- 15/15 段 H.264 / 1920×1080 / AAC，时长均 ≤ 319.633 s
- 文件大小与 SHA256 以 `manifest.json` 为准

## 本轮修正记录

- `zsg-6-01`、`zsg-6-04`：TTS 实测超出 320 s，压稿到 1346/1354 字后重录、重生成时间轴与画面。
- `zsg-7-03`、`zsg-8-03`、`zsg-8-04`、`zsg-8-05`：TTS 实测 322.2—335.2 s，压稿到 1299—1310 字后重录，最终均 ≤ 319.633 s。
- `zsg-6-01`：`y1` 未定义导致渲染中断，图生修复后重渲染。
- `zsg-7-01`：`ctx.fillRound` 不存在，修复为兼容的圆角绘制后重渲染。
- `zsg-7-04`：`EMBEDDED_ASSETS` 读取未定义，修复资源引用后重渲染。
- `zsg-8-01`：首版资源与场景分发数组不完整，重新 codegen 后通过。
- `zsg-8-03`：首版图片后缀与实际资源不符，修复为矢量/正确资源后重渲染。
- 以上修复均按实际调用记入 token 台账；TTS/ffmpeg 不计 token。
