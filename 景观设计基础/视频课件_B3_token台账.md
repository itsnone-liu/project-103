# 《景观设计基础》B3 十五段 token 台账（按阶段）

- 日期：2026-12-18｜模型：llmapi.pro `gpt-6.2-sol` 高推理（15 段，`--model solapi --effort high`）
- 口径：**脚本**＝topic 人工定稿＋storyboard 确定性机读封装（0 token）；**提示词**＝decide_stepA＋decide_stepB；**模型调用**＝codegen；**重试**＝codegen_retry_subtitle_gate（字幕带静态门禁就地重生成）＋probe_repair_N（渲染前文字探针报运行错后的定点修复）；**配音剪辑**＝CosyVoice v2 TTS＋本地渲染／NVENC 编码／mux，API token 0。
- 数据源：`runs/<sid>/usage_ledger.jsonl`（`pipeline.produce` 逐调用原账，含 cache／reasoning 明细字段）。
- 另计说明：B3 的 15 段 topic 草稿在制作用会话里由 subagent 起草＋人工校验，平台未回传 subagent token 用量，**不并入本表**；管道内 LLM 调用 100% 入账。

| 段 | 标题 | 脚本(storyboard) | 提示词(decide) | 模型调用(codegen) | 重试 | 配音剪辑 | 总计 |
|---|---|---:|---:|---:|---:|---:|---:|
| ls-7-01 | 三型水，三种表情，三笔账 | 0 | 12,212 | 31,945 | 72,034 | 0 | **116,191** |
| ls-7-02 | 亲水不是围起来：把危险藏进构造里 | 0 | 11,917 | 30,026 | 35,976 | 0 | **77,919** |
| ls-7-03 | 80 平方米接住 1200 平方米：雨水花园的三笔账 | 0 | 13,316 | 42,967 | 0 | 0 | **56,283** |
| ls-7-04 | 关闸账：水景能不能活下来，看停水以后 | 0 | 12,508 | 32,598 | 0 | 0 | **45,106** |
| ls-7-05 | 海绵不是吸水魔术：给每一滴水画一张去处图 | 0 | 12,293 | 37,540 | 0 | 0 | **49,833** |
| ls-8-01 | 路的四张身份证：路宽是一道三个人错身的算术题 | 0 | 12,755 | 33,594 | 32,389 | 0 | **78,738** |
| ls-8-02 | 直线管效率，曲线管场地：每个弯都要有理由 | 0 | 12,115 | 31,598 | 31,408 | 0 | **75,121** |
| ls-8-03 | 园路是线，游线是走完这一遍的全过程 | 0 | 11,903 | 29,099 | 31,275 | 0 | **72,277** |
| ls-8-04 | 铺装：脚底下的设计，先答脚再答眼 | 0 | 12,113 | 26,279 | 34,103 | 0 | **72,495** |
| ls-8-05 | 直角 20 米、斜边 14.4 米：那条泥线替你算清了改线账 | 0 | 11,736 | 25,768 | 0 | 0 | **37,504** |
| ls-9-01 | 六个花钵七千二百元，不如一张能坐的凳子 | 0 | 13,275 | 33,009 | 34,256 | 0 | **80,540** |
| ls-9-02 | 八十人乘百分之五十五：四十四座是一笔算出来的账 | 0 | 11,875 | 36,525 | 73,219 | 0 | **121,619** |
| ls-9-03 | 照明：问最暗的那一段够不够走 | 0 | 14,790 | 29,596 | 29,977 | 0 | **74,363** |
| ls-9-04 | 牌子立对了地方，人才找得到井台 | 0 | 20,077 | 33,169 | 33,739 | 0 | **86,985** |
| ls-9-05 | 旧井台不做雕塑，小品先能用再好看 | 0 | 12,428 | 25,886 | 34,964 | 0 | **73,278** |
| **合计（15 段）** | | **0** | **195,313** | **479,599** | **443,340** | **0** | **1,118,252** |

## 分阶段说明

- 脚本（storyboard）：0 tok —— 15 段 storyboard 全部由 `_ls_build_sb.py` 由定稿 topic 确定性生成（54 句逐句照抄，无 LLM 调用）
- 提示词 decide（stepA＋stepB）：30 次调用，195,313 tok
- 模型调用 codegen：15 次调用，479,599 tok
- 重试（字幕带门禁就地重生成／repair）：13 次调用，443,340 tok
- 配音剪辑：CosyVoice v2（`cosy:cosyvoice-v2/longxiaochun_v2`）＋Chrome 抓帧＋`h264_nvenc`＋mux 烧字幕，API token 0
- **本批合计 LLM token：1,118,252 tok**（均摊 74,550 tok/段）

## 逐段分阶段明细（原账）

- `ls-7-01` 三型水，三种表情，三笔账：codegen 31,945，decide_stepA 8,275，decide_stepB 3,937，probe_repair_1 35,794，probe_repair_2 36,240
- `ls-7-02` 亲水不是围起来：把危险藏进构造里：codegen 30,026，decide_stepA 8,155，decide_stepB 3,762，probe_repair_1 35,976
- `ls-7-03` 80 平方米接住 1200 平方米：雨水花园的三笔账：codegen 42,967，decide_stepA 9,083，decide_stepB 4,233
- `ls-7-04` 关闸账：水景能不能活下来，看停水以后：codegen 32,598，decide_stepA 8,307，decide_stepB 4,201
- `ls-7-05` 海绵不是吸水魔术：给每一滴水画一张去处图：codegen 37,540，decide_stepA 8,329，decide_stepB 3,964
- `ls-8-01` 路的四张身份证：路宽是一道三个人错身的算术题：codegen 33,594，codegen_retry_subtitle_gate 32,389，decide_stepA 8,977，decide_stepB 3,778
- `ls-8-02` 直线管效率，曲线管场地：每个弯都要有理由：codegen 31,598，decide_stepA 8,318，decide_stepB 3,797，probe_repair_1 31,408
- `ls-8-03` 园路是线，游线是走完这一遍的全过程：codegen 29,099，codegen_retry_subtitle_gate 31,275，decide_stepA 8,042，decide_stepB 3,861
- `ls-8-04` 铺装：脚底下的设计，先答脚再答眼：codegen 26,279，decide_stepA 8,296，decide_stepB 3,817，probe_repair_1 34,103
- `ls-8-05` 直角 20 米、斜边 14.4 米：那条泥线替你算清了改线账：codegen 25,768，decide_stepA 7,835，decide_stepB 3,901
- `ls-9-01` 六个花钵七千二百元，不如一张能坐的凳子：codegen 33,009，decide_stepA 8,219，decide_stepB 5,056，probe_repair_1 34,256
- `ls-9-02` 八十人乘百分之五十五：四十四座是一笔算出来的账：codegen 36,525，codegen_retry_subtitle_gate 31,573，decide_stepA 8,036，decide_stepB 3,839，repair 41,646
- `ls-9-03` 照明：问最暗的那一段够不够走：codegen 29,596，codegen_retry_subtitle_gate 29,977，decide_stepA 8,937，decide_stepB 5,853
- `ls-9-04` 牌子立对了地方，人才找得到井台：codegen 33,169，codegen_retry_subtitle_gate 33,739，decide_stepA 12,844，decide_stepB 7,233
- `ls-9-05` 旧井台不做雕塑，小品先能用再好看：codegen 25,886，codegen_retry_subtitle_gate 34,964，decide_stepA 8,239，decide_stepB 4,189

