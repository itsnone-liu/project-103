# 《景观设计基础》B2 十五段 token 台账（按阶段）

- 日期：2026-12-18｜模型：llmapi.pro `gpt-6.2-sol` 高推理（15 段，`--model solapi --effort high`）
- 口径：**脚本**＝topic 人工定稿＋storyboard 确定性机读封装（0 token）；**提示词**＝decide_stepA＋decide_stepB；**模型调用**＝codegen；**重试**＝codegen_retry_subtitle_gate（字幕带静态门禁就地重生成）＋probe_repair_N（渲染前文字探针报运行错后的定点修复）；**配音剪辑**＝CosyVoice v2 TTS＋本地渲染／NVENC 编码／mux，API token 0。
- 数据源：`runs/<sid>/usage_ledger.jsonl`（`pipeline.produce` 逐调用原账，含 cache／reasoning 明细字段）。
- 另计说明：B2 的 15 段 topic 草稿在制作用会话里由 subagent 起草＋人工校验，平台未回传 subagent token 用量，**不并入本表**；管道内 LLM 调用 100% 入账。

| 段 | 标题 | 脚本(storyboard) | 提示词(decide) | 模型调用(codegen) | 重试 | 配音剪辑 | 总计 |
|---|---|---:|---:|---:|---:|---:|---:|
| ls-4-01 | 多摆三个雕塑之前，先问这块地原来什么样 | 0 | 11,445 | 30,429 | 74,174 | 0 | **116,048** |
| ls-4-02 | 给谁用、他怎么走：1.2 米高差的两个答案 | 0 | 14,765 | 36,212 | 42,052 | 0 | **93,029** |
| ls-4-03 | 一场 30 毫米的雨，落进 960 平方米以后往哪去 | 0 | 11,465 | 30,173 | 81,695 | 0 | **123,333** |
| ls-4-04 | 老井周围要能站人：20 平方米里的四笔账 | 0 | 11,638 | 27,414 | 38,863 | 0 | **77,915** |
| ls-4-05 | 四闸合璧：安全过不了，就别谈好看 | 0 | 12,184 | 32,292 | 0 | 0 | **44,476** |
| ls-5-01 | 东南 12.4、西北 11.2：先读高差，再画平面 | 0 | 12,599 | 36,577 | 0 | 0 | **49,176** |
| ls-5-02 | 平均 3% 掩着局部 15%：坡度这笔账要逐段算 | 0 | 12,167 | 26,797 | 0 | 0 | **38,964** |
| ls-5-03 | 平、坡、台：把水往低处走的路线先画出来 | 0 | 12,308 | 27,271 | 28,996 | 0 | **68,575** |
| ls-5-04 | 台阶答快，坡道答能：同一处高差的两张账 | 0 | 13,489 | 30,220 | 30,383 | 0 | **74,092** |
| ls-5-05 | 24 立方米土的两条路：外运 3,360 元，就地 300 元 | 0 | 12,585 | 29,823 | 32,370 | 0 | **74,778** |
| ls-6-01 | 树是唯一会长的设计：一棵树的五笔账 | 0 | 11,886 | 34,976 | 29,610 | 0 | **76,472** |
| ls-6-02 | 树要长在土上，不是长在图上：12 株银杏与地下旧管线 | 0 | 11,689 | 29,103 | 0 | 0 | **40,792** |
| ls-6-03 | 一棵树的四季：春花、夏荫、秋色、冬枝要排成班表 | 0 | 11,180 | 31,344 | 24,584 | 0 | **67,108** |
| ls-6-04 | 乔木、灌木、地被：109 立方米种植土怎么分 | 0 | 11,670 | 26,528 | 0 | 0 | **38,198** |
| ls-6-05 | 孤对列丛群：五种站队语法与 12 株银杏的十年账 | 0 | 12,027 | 28,593 | 63,658 | 0 | **104,278** |
| **合计（15 段）** | | **0** | **183,097** | **457,752** | **446,385** | **0** | **1,087,234** |

## 分阶段说明

- 脚本（storyboard）：0 tok —— 15 段 storyboard 全部由 `_ls_build_sb.py` 由定稿 topic 确定性生成（54 句逐句照抄，无 LLM 调用）
- 提示词 decide（stepA＋stepB）：30 次调用，183,097 tok
- 模型调用 codegen：15 次调用，457,752 tok
- 重试（字幕带门禁就地重生成／repair）：13 次调用，446,385 tok
- 配音剪辑：CosyVoice v2（`cosy:cosyvoice-v2/longxiaochun_v2`）＋Chrome 抓帧＋`h264_nvenc`＋mux 烧字幕，API token 0
- **本批合计 LLM token：1,087,234 tok**（均摊 72,482 tok/段）

## 逐段分阶段明细（原账）

- `ls-4-01` 多摆三个雕塑之前，先问这块地原来什么样：codegen 30,429，codegen_retry_subtitle_gate 74,174，decide_stepA 7,301，decide_stepB 4,144
- `ls-4-02` 给谁用、他怎么走：1.2 米高差的两个答案：codegen 36,212，decide_stepA 9,750，decide_stepB 5,015，probe_repair_1 42,052
- `ls-4-03` 一场 30 毫米的雨，落进 960 平方米以后往哪去：codegen 30,173，codegen_retry_subtitle_gate 34,815，decide_stepA 7,632，decide_stepB 3,833，probe_repair_1 46,880
- `ls-4-04` 老井周围要能站人：20 平方米里的四笔账：codegen 27,414，codegen_retry_subtitle_gate 38,863，decide_stepA 7,649，decide_stepB 3,989
- `ls-4-05` 四闸合璧：安全过不了，就别谈好看：codegen 32,292，decide_stepA 8,454，decide_stepB 3,730
- `ls-5-01` 东南 12.4、西北 11.2：先读高差，再画平面：codegen 36,577，decide_stepA 8,669，decide_stepB 3,930
- `ls-5-02` 平均 3% 掩着局部 15%：坡度这笔账要逐段算：codegen 26,797，decide_stepA 8,065，decide_stepB 4,102
- `ls-5-03` 平、坡、台：把水往低处走的路线先画出来：codegen 27,271，decide_stepA 8,386，decide_stepB 3,922，probe_repair_1 28,996
- `ls-5-04` 台阶答快，坡道答能：同一处高差的两张账：codegen 30,220，decide_stepA 8,674，decide_stepB 4,815，probe_repair_1 30,383
- `ls-5-05` 24 立方米土的两条路：外运 3,360 元，就地 300 元：codegen 29,823，codegen_retry_subtitle_gate 32,370，decide_stepA 8,484，decide_stepB 4,101
- `ls-6-01` 树是唯一会长的设计：一棵树的五笔账：codegen 34,976，codegen_retry_subtitle_gate 29,610，decide_stepA 7,985，decide_stepB 3,901
- `ls-6-02` 树要长在土上，不是长在图上：12 株银杏与地下旧管线：codegen 29,103，decide_stepA 7,879，decide_stepB 3,810
- `ls-6-03` 一棵树的四季：春花、夏荫、秋色、冬枝要排成班表：codegen 31,344，codegen_retry_subtitle_gate 24,584，decide_stepA 7,408，decide_stepB 3,772
- `ls-6-04` 乔木、灌木、地被：109 立方米种植土怎么分：codegen 26,528，decide_stepA 7,626，decide_stepB 4,044
- `ls-6-05` 孤对列丛群：五种站队语法与 12 株银杏的十年账：codegen 28,593，decide_stepA 8,366，decide_stepB 3,661，probe_repair_1 32,018，probe_repair_2 31,640

