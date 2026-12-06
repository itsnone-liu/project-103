# 模型端点与调用方法（pipeline/llm.py 配套参考）

> **定位纪律（2026-12-07 用户定稿·二修）**：课件视频生产现役**双模型＝sol 与 m4，均高推理**——sol 为批产现行默认（B1—B5 传送带实跑 `--model sol --effort high`）；m4 为第二现役模型（2026-12-05 用户令「下面还没进行的视频用 M4 替换 sol high」）。**适用范围＝全部课件视频生产，含线上实践/章节测验等原 sol 承担的部分——两模型在该范围内等位可换**。opus 预留待接入。
>
> ⚠️ 注意：`produce.py` argparse 的 `--model` 技术缺省值历史为 `luna`——**批产从不依赖该缺省**（传送带显式传参），勿把 argparse 缺省当作生产默认（2026-12-07 曾误记，当日更正；同日二修：m4 由「替代方案」升为第二现役模型）。

## 选单（pipeline/llm.py `ENDPOINTS`）

| 键 | 端点 | Key（环境变量→HKCU 注册表兜底） | 模型 ID | 管线角色 |
|---|---|---|---|---|
| sol | `http://127.0.0.1:8080/v1/chat/completions`（codex 代理共用 key） | `CODEX_PROXY_API_KEY` | gpt-6.2-sol | **课件视频批产现行默认（高推理，`--model sol --effort high`）** |
| sol61 | 同上 | 同上 | gpt-6.1-sol | 旧版回滚口 |
| luna | 同上 | 同上 | gpt-6-luna | argparse 技术缺省（批产不用） |
| glm | `https://open.bigmodel.cn/api/coding/paas/v4/chat/completions` | `GLM_API_KEY` | glm-5.3 | 备用（KP-004/010 分相纪律） |
| ds | `http://127.0.0.1:17845/v1/chat/completions`（moderation-shim，仅流式） | `BAILIAN_TOKEN_PLAN_API_KEY` | deepseek-v4-pro | 备用 |
| grok | `http://127.0.0.1:17847/v1/chat/completions`（grok-gateway 流式透传） | `GROK_GATEWAY_TOKEN` | grok-4.7 | 备用 |
| **m4** | `https://api.minimax.chat/v1/chat/completions` | `MINIMAX_API_KEY` | MiniMax-M4 | **第二现役模型（与 sol 等位、均高推理；适用范围含线上实践等原 sol 部分）** |
| opus | （预留，2026-12-07 用户预告「后面可能还会加入 opus」） | — | — | 待接入 |

**管线调用入口**（produce.py `--model` choices 已含全部键）：

```text
python -m pipeline.produce <workdir> --topic <topic.md> --model sol --effort high   # 批产默认
python -m pipeline.produce <workdir> --topic <topic.md> --model m4                  # 第二现役（等位，含线上实践范围）
```

分相纪律不变：storyboard/decide 走 `think='on'`＋effort 档（m4 接受 `reasoning_effort`＝思考深度档）；codegen/repair 走低思考。超时/重试沿用 llm.py 通用纪律（2700s 超时；429/5xx 退避；空内容重试≤3）。

## MiniMax-M4 调用方法（2026-12-05 接入，B5 实战定稿）

### 基本形状
- **端点**：`https://api.minimax.chat/v1/chat/completions`（MiniMax 订阅 M Plan；OpenAI 兼容形状，三端点实测通）
- **鉴权**：`Authorization: Bearer <MINIMAX_API_KEY>`；`llm.py _key_for` 先取环境变量，缺失时 `HKCU\Environment` 注册表直读（harness pwsh 不继承 User env——空 Bearer 报的也是 401「令牌已过期」，勿误诊 key 失效）
- **请求体**：`{"model": "MiniMax-M4", "messages": [...], "max_tokens": 131072}`；`reasoning_effort` 字段接受；`thinking` 方言参数被静默忽略（无害）
- **响应**：标准 OpenAI 形状（choices/message/content/usage）；**reasoning_tokens 计入 completion 额度**

### 三条硬教训（不遵守就翻车，详见 KP-017/018）
1. **max_tokens 必须 ≥131072**（llm.py 已强制下限抬升）：M4 的 reasoning_tokens 与内容共享 max_tokens，codegen 21k 字符＋思考合计会顶穿 65536 → 响应截断（缺 `</html>`/缺 renderFrame）——ca1 首跑教训
2. **契约检查必须宽容正则**（produce.py 已内置两处放宽容错）：M4 代码风格与 sol 声明式不同——renderFrame 常写对象方法式 `renderFrame: function(x){...}`；P103 暴露常写 `setAlias('P103', API)` / `window['P103']`——按 sol 字面量检查会冤杀（两轮误判教训）
3. 接新模型先看其代码风格样本，再核契约检查里的字面量依赖（泛化纪律）

### 实战战绩（B5，2026-12-05/06，设计表达）
- ca1/ca2 以 M4 高推理重做出片（281.58s / 298.50s，双门禁过；ca2 二次修复后复验干净）
- 5 段 visual-repair 修复轮（11-03/11-04/12-01/12-03/12-05）全部干净复验、门禁复过
- M4 适配三补丁落位：llm.py m4 端点＋produce.py choices 增 m4＋max_tokens 131072＋契约宽容正则

## opus（预留，未接入）

2026-12-07 用户预告「后面可能还会加入 opus」。接入清单：①`ENDPOINTS` 加一行；②produce.py choices 加键；③本文档补 opus 调用方法节（端点/key/形状/方言参数/额度口径）；④首轮实测教训按 KP 流程入 known-pitfalls。
