# 《景观设计基础》B1 十六段 token 台账（按阶段）

- 日期：2026-12-18｜模型：llmapi.pro `gpt-6.2-sol` 高推理（16 段，`--model solapi --effort high`）
- 口径：**脚本**＝topic 人工定稿＋storyboard 确定性机读封装（0 token）；**提示词**＝decide_stepA＋decide_stepB；**模型调用**＝codegen；**重试**＝codegen_retry_subtitle_gate／repair；**配音剪辑**＝CosyVoice v2 TTS＋本地渲染／NVENC 编码／mux，API token 0。
- 数据源：`runs/<sid>/usage_ledger.jsonl`（`pipeline.produce` 逐调用原账，含 cache／reasoning 明细字段）。
- 另计说明：B1 的 16 段 topic 草稿在制作用会话里由 subagent 起草＋人工校验，平台未回传 subagent token 用量，**不并入本表**；管道内 LLM 调用 100% 入账。

| 段 | 标题 | 脚本(storyboard) | 提示词(decide) | 模型调用(codegen) | 重试 | 配音剪辑 | 总计 |
|---|---|---:|---:|---:|---:|---:|---:|
| ls-00 | 三页"有仪式感的入口"，答不上"这块地给谁用" | 0 | 10,693 | 26,310 | 28,553 | 0 | **65,556** |
| ls-1-01 | 景观这个词的三层意思：景象、土地、场所 | 0 | 10,760 | 25,920 | 0 | 0 | **36,680** |
| ls-1-02 | 景观设计：安排人与土地的关系 | 0 | 10,278 | 37,707 | 0 | 0 | **47,985** |
| ls-1-03 | 谁在旁边：八个学科与一个接口 | 0 | 10,986 | 34,929 | 0 | 0 | **45,915** |
| ls-1-04 | 先看人，再画图：四类人群与一张记录单 | 0 | 11,369 | 34,295 | 43,073 | 0 | **88,737** |
| ls-1-05 | 从一块空地到一座公园：全书流程地图 | 0 | 11,004 | 30,321 | 0 | 0 | **41,325** |
| ls-2-01 | 西方古典园林的三张面孔：山、原、牧场，三份答卷 | 0 | 10,933 | 27,318 | 73,249 | 0 | **111,500** |
| ls-2-02 | 方寸里的山水骨架：虽由人作，宛自天开 | 0 | 11,189 | 24,347 | 36,622 | 0 | **72,158** |
| ls-2-03 | 工业城市的病，公园的药 | 0 | 10,752 | 28,455 | 0 | 0 | **39,207** |
| ls-2-04 | 从造园到造城：三个转向 | 0 | 10,675 | 28,428 | 0 | 0 | **39,103** |
| ls-2-05 | 一棵树和一口井：三角地的三代史 | 0 | 11,267 | 26,496 | 30,745 | 0 | **68,508** |
| ls-3-01 | 为什么需要分类：类型是任务书的第一句 | 0 | 10,540 | 27,086 | 0 | 0 | **37,626** |
| ls-3-02 | 六类绿地：一张任务对照表 | 0 | 11,252 | 24,652 | 27,838 | 0 | **63,742** |
| ls-3-03 | 服务半径：走五分钟就能坐下来的绿 | 0 | 11,459 | 53,230 | 34,142 | 0 | **98,831** |
| ls-3-04 | 三角地归档：一次完整的归类演示 | 0 | 10,462 | 26,289 | 30,257 | 0 | **67,008** |
| ls-3-05 | 专类与特殊类型：别把特例当通例 | 0 | 10,732 | 32,295 | 37,427 | 0 | **80,454** |
| **合计（16 段）** | | **0** | **174,351** | **488,078** | **341,906** | **0** | **1,004,335** |

## 分阶段说明

- 脚本（storyboard）：0 tok —— 16 段 storyboard 全部由 `_ls_build_sb.py` 由定稿 topic 确定性生成（54 句逐句照抄，无 LLM 调用）
- 提示词 decide（stepA＋stepB）：32 次调用，174,351 tok
- 模型调用 codegen：16 次调用，488,078 tok
- 重试（字幕带门禁就地重生成／repair）：10 次调用，341,906 tok
- 配音剪辑：CosyVoice v2（`cosy:cosyvoice-v2/longxiaochun_v2`）＋Chrome 抓帧＋`h264_nvenc`＋mux 烧字幕，API token 0
- **本批合计 LLM token：1,004,335 tok**（均摊 62,770 tok/段）

## 逐段分阶段明细（原账）

- `ls-00` 三页"有仪式感的入口"，答不上"这块地给谁用"：codegen 26,310，decide_stepA 6,921，decide_stepB 3,772，repair 28,553
- `ls-1-01` 景观这个词的三层意思：景象、土地、场所：codegen 25,920，decide_stepA 6,873，decide_stepB 3,887
- `ls-1-02` 景观设计：安排人与土地的关系：codegen 37,707，decide_stepA 6,585，decide_stepB 3,693
- `ls-1-03` 谁在旁边：八个学科与一个接口：codegen 34,929，decide_stepA 7,016，decide_stepB 3,970
- `ls-1-04` 先看人，再画图：四类人群与一张记录单：codegen 34,295，decide_stepA 7,422，decide_stepB 3,947，repair 43,073
- `ls-1-05` 从一块空地到一座公园：全书流程地图：codegen 30,321，decide_stepA 7,229，decide_stepB 3,775
- `ls-2-01` 西方古典园林的三张面孔：山、原、牧场，三份答卷：codegen 27,318，codegen_retry_subtitle_gate 32,673，decide_stepA 7,103，decide_stepB 3,830，repair 40,576
- `ls-2-02` 方寸里的山水骨架：虽由人作，宛自天开：codegen 24,347，codegen_retry_subtitle_gate 36,622，decide_stepA 7,447，decide_stepB 3,742
- `ls-2-03` 工业城市的病，公园的药：codegen 28,455，decide_stepA 6,923，decide_stepB 3,829
- `ls-2-04` 从造园到造城：三个转向：codegen 28,428，decide_stepA 6,889，decide_stepB 3,786
- `ls-2-05` 一棵树和一口井：三角地的三代史：codegen 26,496，codegen_retry_subtitle_gate 30,745，decide_stepA 7,514，decide_stepB 3,753
- `ls-3-01` 为什么需要分类：类型是任务书的第一句：codegen 27,086，decide_stepA 6,852，decide_stepB 3,688
- `ls-3-02` 六类绿地：一张任务对照表：codegen 24,652，decide_stepA 7,491，decide_stepB 3,761，repair 27,838
- `ls-3-03` 服务半径：走五分钟就能坐下来的绿：codegen 53,230，decide_stepA 7,692，decide_stepB 3,767，repair 34,142
- `ls-3-04` 三角地归档：一次完整的归类演示：codegen 26,289，codegen_retry_subtitle_gate 30,257，decide_stepA 6,688，decide_stepB 3,774
- `ls-3-05` 专类与特殊类型：别把特例当通例：codegen 32,295，decide_stepA 6,985，decide_stepB 3,747，repair 37,427

