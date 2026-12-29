# note.md｜《看不见的气泡》交接说明

- 委托：brief.md（隔离工作区 `seeds/envpsy2-6-1-2d` 内独立完成 300s 中文线上教学 MP4）
- 交付物：`final.mp4`（1920×1080 / 24fps / H.264+AAC / 中文字幕烧录 / CosyVoice 龙小淳旁白）
- 唯一资料源：`source.md`；讲稿与分镜见 `work/script.md`；TTS 时间轴 `work/timeline.json`

## 1. 产物清单（路径）

| 文件 | 说明 |
|---|---|
| `final.mp4` | 成片（根目录）。时长见 §2 实测；两遍 loudnorm（I=-16, TP=-1.5）后封装 |
| `final_28m.mp4` | 可选轻量版（≤28 MiB，crf23+preset medium+AAC 128k，便于网传） |
| `work/render/engine.py` | 视觉引擎（画布/制图小人/尺寸标注/药丸 chip/虚线系统，2x 超采样） |
| `work/render/scenes.py` | S01–S20 全部场景（20 场景 ↔ 31 句） |
| `work/render/render.py` | 帧循环、0.5s 交叉淡化+丁字尺扫线转场、字幕烧录；`stills/seg/full` 三模式 |
| `work/render/montage.py` | QC 抽帧拼贴 |
| `work/audio.py` | 旁白拼接 + numpy 合成配乐床（六幕和弦行进+拨弦点） |
| `work/mux.py` | 两遍 loudnorm + 封装 final.mp4 |
| `work/tts.py` | CosyVoice 客户端（longxiaochun_v2） |
| `work/voice/s00–s30.wav` | 31 句旁白（44.1kHz 立体声） |
| `work/timeline.json` | 实测语音时间轴（总长 300.012s） |
| `work/logs/tts_usage.jsonl` | TTS usage 自记（每次调用一行） |
| `work/out/stills/` | QC 抽帧 30 张 + 8 张 2×2 拼贴 sheet + 复验 spot 帧 |
| `work/out/final_qc*/` | 成片交付抽帧 12 帧 + 6 张两帧表（自检证据） |
| `work/out/video_noaudio.mp4` | 纯视频母版（libx264 slow crf16） |

## 2. 实测规格

- 时长：**300.00 s**（ffprobe/ffmpeg 实测 Duration 00:05:00.00；门禁 280—330 s ✓）
- 分辨率/帧率：1920×1080 @ 24 fps；H.264 High yuv420p（crf16 slow，984 kb/s）+ AAC-LC 256k 44.1 kHz 立体声（实测 227 kb/s）
- 文件大小：**43.6 MiB**（45,686,798 B；父终检更正，原记 44,316,576 B 为笔误）
- 自检结论：
  - 成片抽帧 12 帧（t=5/16.4/25/60/90/120/148.2/180/210/240/270/299）→ 拼成 6 张 2 帧表，inspect_image 全部「通过」：字幕药丸完整、无黑块/撕裂/错位，转场帧正常；
  - 音频实测：整片综合响度 **-16.02 LUFS**（目标 -16），真峰值 -1.42 dBTP（目标 -1.5，偏差 0.08 属 AAC 编码位移）；四个抽样窗（10/66/150/291 s）RMS -18.2—-19.7 dB，旁白与配乐均在位；
  - 帧数 7200 = 300.000 s，音轨 300.000 s，`-shortest` 封装无漂移。

## 3. 阶段耗时与调用统计（时间为本机墙上时钟）

- 起始：2026-12-27 00:20:59
- 剧本/讲稿（31 句 1550 字，source.md 事实核全部对齐）：约 25 min
- TTS（37 次调用，0 失败；31 句成品 + 重试/校验）：约 40 min
- 视觉系统搭建 + 20 场景实现：约 3.5 h
- QC 迭代（stills 抽帧 30 张 × 3 轮 + inspect_image 复验 + 修订）：约 2 h
  - inspect_image 调用约 25 次（含拼贴复验与单帧定位）；render stills 全量重跑 3 次
- 全片渲染：**59.3 min**（7200 帧，约 1.9 fps，2x 超采样；产物 35.3 MiB）
- 音频合成/混音/封装：约 5 min（含两遍 loudnorm 测量）
- 会话中断 1 次（基础设施侧服务中断），parent 确认产物完好后接续；恢复后无返工

工具调用失败数（本任务全程）：
- TTS 0 次失败：`tts_usage.jsonl` 共 45 条记录（含早期探测/试音与重试），最终采用 31 句；计费字符合计 3871
- 图片质检 read_image 不可用（运行时环境限制），改用 inspect_image，0 失败
- edit 工具 2 次"file has not been read"拒绝（重读文件后重发成功）；1 次大范围 old_string 不匹配（read 后修正）
- PowerShell 作业管道 1 次隐性中断全片渲染（帧本身无错，换 Start-Process 重启后正常；详见 §5）
- 本会话无网络检索调用（web_search/web_fetch 0 次）

## 4. 文本与字符统计

- 旁白 31 句、1550 字（含标点）＝实际配音与烧录字幕文本，script.md 已与 timeline.json 逐句对齐
- 字幕烧录字号 46→38 逐级自适应，药丸底+墨边，孤字行自动并入上一行（render.py `_wrap_sub`）
- tokens 用量：不可得（运行时未提供 token 计量接口，如实记录）
- TTS usage：见 `work/logs/tts_usage.jsonl`（含每次调用的字符数与产出时长；密钥不落盘）

## 5. 关键技术决定与踩坑（复刻要点）

1. **字体回退**：尺寸标注 `dim()` 原用 Bahnschrift，中文（“起/宜/紧挨/远不过”）渲染为方框——按字符检测回退 Noto Sans SC（engine.py `dim`）。QC 靠放大裁剪图才定位到。
2. **字幕孤字行**：贪心折行后末行 <96px（如“感。”）自动并回上一行，宁可微超 max_w。
3. **渲染中断根因更正（父终检补记）**：当时记录为"`Start-Job` 管道重定向下渲染进程静默终止"——归因不成立。经兄弟任务 envpsy2-6-1-tech note.md §3.9 交叉证实：实际原因是 05:5x 兄弟任务清理"疑似残留渲染进程"时误杀本任务进程（其记录的命令行 `render.py full`、产物指向本目录 out/video_noaudio.mp4）。改 `Start-Process` 后稳定只是恰好未再被误杀。真实教训：同机并行任务清理进程前，必须先用 Win32_Process.CommandLine 的输出路径核对归属。
4. **read_image 运行时不可用**：QC 改 inspect_image（file 传绝对路径）；拼接 2×2 sheet（montage.py）控制单图 token。
5. **2x 超采样**：3840×2160 绘制 → BOX 降采样 1080p；still 约 0.35s/帧，全片约 1.8 fps。
6. **音频链**：`audio.py`（wave+numpy）拼旁白、合成配乐床（-23dB 电平级差、片头渐入/285s 起渐弱）；`mux.py` 两遍 loudnorm 线性模式 + AAC 256k。
7. **库安装**：全程未安装新库（numpy/PIL/opencv/imageio-ffmpeg 均为环境自带）；ffmpeg 用 imageio-ffmpeg 自带 7.1（含 libx264/aac/loudnorm）。

## 6. 质量红线核对（对 source.md）

- Sommer 1959 命名「个人空间」；形态腰上圆柱/腰下圆锥；研究 300+ 项 ✓（S01–S02）
- Hayduk 1983 止步距离范式：3m 起点、D1 不适阈、D2 止步距离、<D1 即个人空间、比值越小越敏感 ✓（S03；D1/D2 只上屏不口播）
- 阅览室 70% vs 13%、桌/空椅隔离、防卫五式序 ✓（S04）
- 饮水器 1.5m（Baum et al., 1974 屏幕引文）、拥挤不受影响 ✓（S05）
- 四段 0—0.45 / 0.45—1.20 / 1.20—3.60 / 3.6—7.6 ✓（S06 总尺）；每段细分特征按原文口径（含“故而不译为亲密距离”原句保留）✓（S07–S10）
- 穿越交谈两人（尤其一男一女）三反应；默立影响小；>1.2m 穿越者多 ✓（S12）
- 群体更远；衣冠楚楚/才气外露→逃得更快；剧院 15cm 三年龄 ✓（S13）
- 文化进退舞 ✓（S14）；向心/离心（外滩太阳伞）✓（S15）；L 形可进可退 ✓（S16）
- 促膝 0.75—1.2m 起远不过 2.1m ✓（S17）；排队利益相关缩距 ✓（S18）
- ATM>充值机>TVM（Shu Li & Yan-Mei Li, 2007 屏幕引文）✓（S19）
- 旁白数字用阿拉伯数字（“1.5 米”口播与字幕一致）；外文人名转中文 ✓

## 7. 后续可复刻路径

```
cd work
python render/render.py stills     # 30 张 QC 帧
python render/render.py full       # out/video_noaudio.mp4（~1.8fps）
python audio.py                    # nar/bed/mix.wav
python mux.py                      # ../final.mp4
```

- 环境依赖：`D:\ComfyUI_windows_portable\python_embeded\python.exe`（3.12.7，numpy/PIL/cv2/imageio-ffmpeg）
- 系统字体：Noto Sans SC（Medium）、Bahnschrift（数字）、宋体/楷体（引文卡）
