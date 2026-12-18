# 《模型制作》B1 十六段 token 台账（按阶段）

- 日期：2026-12-18｜模型：llmapi.pro `gpt-6.2-sol` 高推理（16 段，`--model solapi --effort high`，llmapi 直连，codex 代理禁用）
- 口径：**脚本**＝topic 人工定稿＋storyboard 确定性机读封装（0 token）；**提示词**＝decide_stepA＋decide_stepB；**模型调用**＝codegen；**重试**＝codegen_retry_subtitle_gate／repair；**配音剪辑**＝CosyVoice v2 TTS＋本地渲染／NVENC 编码／mux，API token 0。
- 数据源：`runs/<sid>/usage_ledger.jsonl`（`pipeline.produce` 逐调用原账，含 cache／reasoning 明细字段）。
- 另计说明：B1 的 16 段 topic 由主会话人工撰写＋`_mz_topic_check.py` 校验（54 句/字数窗 1,440—1,470/禁语零/对证图齐），无 subagent 参与，脚本侧 0 token；管道内 LLM 调用 100% 入账。
- 修复记录：`mz-3-03` 对证窗分支缺陷（i=47/48 误落片尾分支，图 3-3 只露 6 s）由人工两行确定性补丁修复后重渲（0 token）；`mz-1-05` TTS 句首轻噪声裁剪＋`mz-00` 语速 −2% 为音频侧处理（0 token）。

| 段 | 标题 | 脚本(storyboard) | 提示词(decide) | 模型调用(codegen) | 重试 | 配音剪辑 | 总计 |
|---|---|---:|---:|---:|---:|---:|---:|
| mz-00 | 图纸说不清的，模型替你说：一门手艺课的地图 | 0 | 11,365 | 31,877 | 0 | 0 | **43,242** |
| mz-1-01 | 图纸说不清的事，模型能说清吗 | 0 | 11,357 | 25,787 | 31,059 | 0 | **68,203** |
| mz-1-02 | 设计师在什么时候做模型 | 0 | 13,545 | 38,604 | 0 | 0 | **52,149** |
| mz-1-03 | 模型在设计与施工之间管什么 | 0 | 11,936 | 30,134 | 0 | 0 | **42,070** |
| mz-1-04 | 一台模型值多少钱工多少时 | 0 | 11,613 | 34,429 | 66,514 | 0 | **112,556** |
| mz-1-05 | 线上怎么学一门手艺课 | 0 | 11,758 | 29,566 | 0 | 0 | **41,324** |
| mz-2-01 | 先问给谁看、看完做什么 | 0 | 11,071 | 28,469 | 0 | 0 | **39,540** |
| mz-2-02 | 三档深度：草模、研究、表现 | 0 | 12,200 | 34,434 | 0 | 0 | **46,634** |
| mz-2-03 | 四类对象：建筑、室内、景观、规划 | 0 | 11,805 | 31,088 | 92,645 | 0 | **135,538** |
| mz-2-04 | 深度四定：用途、比例、工时、预算 | 0 | 16,959 | 37,599 | 0 | 0 | **54,558** |
| mz-2-05 | 一案三模与错配的代价 | 0 | 12,233 | 32,512 | 31,937 | 0 | **76,682** |
| mz-3-01 | 比例是一个除法，两种读法 | 0 | 11,944 | 29,430 | 0 | 0 | **41,374** |
| mz-3-02 | 三档常用比例的手感 | 0 | 12,281 | 34,238 | 0 | 0 | **46,519** |
| mz-3-03 | 换算不出错的三道防线 | 0 | 11,898 | 32,999 | 30,800 | 0 | **75,697** |
| mz-3-04 | 比例决定材料厚度 | 0 | 11,966 | 30,605 | 0 | 0 | **42,571** |
| mz-3-05 | 尺度感与连坐事故 | 0 | 12,035 | 33,304 | 0 | 0 | **45,339** |
| **合计（16 段）** | | **0** | **195,966** | **515,075** | **252,955** | **0** | **963,996** |

## 分阶段说明

- 脚本（storyboard）：0 tok —— 16 段 storyboard 全部由 `_mz_build_sb.py` 由定稿 topic 确定性生成（54 句逐句照抄，无 LLM 调用）
- 提示词 decide（stepA＋stepB）：32 次调用，195,966 tok
- 模型调用 codegen：16 次调用，515,075 tok
- 重试（字幕带门禁就地重生成 7 次＋repair 1 次）：8 次调用，252,955 tok
- 配音剪辑：CosyVoice v2（`cosy:cosyvoice-v2/longxiaochun_v2`，默认语速 rate_base=0）＋Chrome 抓帧＋`h264_nvenc`＋mux 烧字幕，API token 0
- **本批合计 LLM token：963,996 tok**（均摊 60,250 tok/段）

## 逐段分阶段明细（原账）

- `mz-00` 图纸说不清的，模型替你说：一门手艺课的地图：codegen 31,877，decide_stepA 7,370，decide_stepB 3,995
- `mz-1-01` 图纸说不清的事，模型能说清吗：codegen 25,787，decide_stepA 7,556，decide_stepB 3,801，repair＋retry 31,059
- `mz-1-02` 设计师在什么时候做模型：codegen 38,604，decide_stepA 9,175，decide_stepB 4,370
- `mz-1-03` 模型在设计与施工之间管什么：codegen 30,134，decide_stepA 7,985，decide_stepB 3,951
- `mz-1-04` 一台模型值多少钱工多少时：codegen 34,429，decide_stepA 7,902，decide_stepB 3,711，repair＋retry 66,514
- `mz-1-05` 线上怎么学一门手艺课：codegen 29,566，decide_stepA 7,708，decide_stepB 4,050
- `mz-2-01` 先问给谁看、看完做什么：codegen 28,469，decide_stepA 7,344，decide_stepB 3,727
- `mz-2-02` 三档深度：草模、研究、表现：codegen 34,434，decide_stepA 7,761，decide_stepB 4,439
- `mz-2-03` 四类对象：建筑、室内、景观、规划：codegen 31,088，decide_stepA 7,939，decide_stepB 3,866，repair＋retry 92,645
- `mz-2-04` 深度四定：用途、比例、工时、预算：codegen 37,599，decide_stepA 11,677，decide_stepB 5,282
- `mz-2-05` 一案三模与错配的代价：codegen 32,512，decide_stepA 8,507，decide_stepB 3,726，repair＋retry 31,937
- `mz-3-01` 比例是一个除法，两种读法：codegen 29,430，decide_stepA 7,983，decide_stepB 3,961
- `mz-3-02` 三档常用比例的手感：codegen 34,238，decide_stepA 8,197，decide_stepB 4,084
- `mz-3-03` 换算不出错的三道防线：codegen 32,999，decide_stepA 7,894，decide_stepB 4,004，repair＋retry 30,800（另：对证窗分支人工补丁 2 行＋重渲，0 token）
- `mz-3-04` 比例决定材料厚度：codegen 30,605，decide_stepA 8,214，decide_stepB 3,752
- `mz-3-05` 尺度感与连坐事故：codegen 33,304，decide_stepA 8,127，decide_stepB 3,908

## 成片规格核验（2026-12-18 全批）

- 时长：282.3—297.5 s（16/16 落在 280—330 s 门禁）；QA 帧活力：空帧 0（16/16）
- 编码：`h264_nvenc`（Lavc63.20.100）×16，1920×1080@24fps，音轨 1（BGM＋旁白 mux，字幕 54 句烧录）
- 对证位：13 张配图段逐段抽帧目检通过（含图 1-1/1-2/1-3/1-8、2-1/2-2/2-4/2-5、3-1/3-2/3-3/3-4/3-6，角标「图 N-M · X类」齐全，完整原图＋局部放大窗口径）
- 文件：`runs/mz-*/out/final_mz-*.mp4`（12.4—49.9 MB/段）
