# 交接说明 · 个人空间与人际距离：看不见的气泡

> 自主任务产出物交接。工作目录：`D:\qjcNetDiskDownload\deepseek-harness\project\103\seeds\envpsy2-6-1-tech`
> 唯一契约 `brief.md`；唯一课程材料 `source.md`。全部工作都在本目录内完成（隔离纪律见 brief）。

## 0. 交付物

| 文件 | 说明 |
| --- | --- |
| `final.mp4` | **成片**：1920×1080 / 24fps / H.264(yuv420p, CRF16 slow) / AAC 256k@48k，实测 **300.00s / 7200 帧**，1925MB（母版质量优先、不设码率上限），中文字幕按实际语音段时间轴烧录 |
| `讲稿.md` | 完整旁白讲稿（59 句，含成片实际时间戳，与字幕同源） |
| `build/timeline.json` | 全片唯一时间轴事实源（300.00s / 7200 帧 / 场景与句子起止） |
| `build/subs.srt`、`build/subs.ass` | 从实际语音段时间轴导出的字幕文件（证据件，与烧录字幕同源同窗） |
| `build/video.mp4` | 视频母版（纯视频流，无音轨，24 段 concat 产物） |
| `build/audio/final_mix.wav` | 混音母版（旁白+BGM+SFX，loudnorm I=-16 LUFS / TP=-1.5） |
| `build/audio/voice/s01–s59.wav` | 59 句逐句修剪后语音 |
| `build/segs/seg_*.mp4` | 24 个 300 帧分段（断点续跑产物，各自恰 12.500s） |
| `build/check_frames/` | 成片抽帧自检图（10 个均匀时间点 + 4 个中段动态抽帧） |
| `build/test_frames/` | 14 场景单帧视觉 QA 图 |
| `code/` | 全部生产代码（见下） |

## 成片验收记录（finalize.py 实测）

- 时长 **300.00s**（brief 硬性门 280–330s 命中 300.0）；帧数 **7200** = 24fps×300s 整。
- 流：video h264 1920×1080 24/1；audio aac 48000Hz（mux 视频流直拷零重编码）。
- 10 点抽帧数值自检（t=3.5/22/48/70/84/128/176/226/262/296）：亮度均值 226–232、黑块率 0.008–0.029，全过；字幕带墨量 0.006–0.125（t=226.00 恰落在两句显示窗的 0.28s 交界帧上，前后句分别在 226.28/226.03 生效，属设计内间隙）。
- 音频复查：mean −18.4dB / max −1.3dB（无削波）。
- 中途动态抽帧（t=14.5/102/…）经视觉模型+像素双检：无黑块、无乱纹、无豆腐块。
- 对视觉模型“边缘裁切/字幕遮挡”指控做了无字幕对照帧像素裁决：场景墨色最右列 1898 < 1900（无裁切，是页面 chrome 边框）；字幕带内场景元素仅页面边框（轴线在 y≈780 远离字幕带）。模型该类指控按既有记录判为幻觉。

## 1. 流水线（代码入口）

- `code/script_data.py` — 13 场景 / 59 句纯文本讲稿（~1449 字）
- `code/tts.py` — CosyVoice 合成+静音修剪+缓存（`audio._cosy_tts(text, path, 'cosyvoice-v2/longxiaochun_v2', 0)`，103 项目的 audio.py 经 `sys.path` 导入，仅用于语音）
- `code/timeline.py` — 由实测句子时长生成 300.00s 时间轴（atempo 1.10、场景间隙、片头 1.35s、尾卡 6.5s）
- `code/audio_build.py` — 旁白拼接 + 程序化 BGM/SFX + 双时间常数闪避(-7dB) + 软限幅 + loudnorm
- `code/viz/core.py`、`code/viz/fig.py`、`code/viz/scenes.py` — 2D 矢量“测绘图集”渲染引擎（3840×2160 超采样 → LANCZOS 降采样 1080p；纸纹+颗粒+暗角）
- `code/render_frames.py` — `test`：14 场景单帧；`full`：分段渲染（24 段×300 帧，`build/segs/`，支持断点续跑），6 进程池渲染，rgb24 管道喂 ffmpeg（libx264 slow CRF16）→ concat `build/video.mp4`；字幕按 timeline 实际语音段烧录
- `code/subs_export.py` — 从 timeline 导出 SRT/ASS
- `code/finalize.py` — 混流（视频直拷+AAC256k）、时长/帧数/流校验、10 点抽帧数值自检、响度复查 → `final.mp4`
- `code/auto_finish.py` — 守望进程：等渲染日志出现 concat 完成标记后自动执行 finalize.py（独立控制台运行）
- `code/frame_check.py`、`code/inspect_durs.py`、`code/export_script.py`、`code/smoke_late.py`、`code/check_gap.py`、`code/verify_claim.py`、`code/sub_band_dist.py` — QA/导出工具（单帧冒烟、字幕窗核查、指控像素裁决等）

## 2. 内容与目标对齐

source.md 的三个学习目标 → 成片落点：
1. **说出个人空间的概念与研究史** → title/concept 场景（Sommer 1959、>300 项研究、气泡形态：腰以上圆柱腰以下圆锥、随人移动随情境胀缩）
2. **说出霍尔四段距离的数值区间与各自交往特点** → hall_intro + intimate(0–0.45m 触觉/气味/辐射热/视觉失真、抚安慰争执格斗、“密切”不译“亲密”教材注) + personal(0.45–1.20m、一臂之长、促膝/握手/语调低) + social(1.20–3.60m、声音转正常、全身+周围环境、试衣 2.4m、营业员韩国商场、礼仪) + public(3.60–7.60m 演讲授课)
3. **用距离数值分析真实空间，用不适阈解释被冒犯** → stopdist(D1=1.15m 不适阈/D2=0.62m 止步距离、D1/D2 比值越小越敏感、Hayduk 1983) + reading/fountain/daily 三实验 + factors(情境联合作用、进退舞、剧院儿童 15cm、入侵者身份衣冠楚楚退出更快) + design(座椅 2.1m 间距/离心布置/L 形可进可退/洗衣机前排) + recap 三卡

所有数字（0.45/1.20/3.60/7.60/1.15/0.62/2.1/15cm/1.5m 等）与结论均按 source.md 原文。

## 3. 关键决策与教训

1. **ffmpeg 取自 103 项目工具目录**（`103\tools\ffmpeg\bin\ffmpeg.exe`，BtbN full build，含 libx264/aac；本机 PATH 无 ffmpeg）——brief 允许读 103 项目 audio.py 用于合成语音，ffmpeg 属于“本机未具备的库，自行设法获取”；复用已存在的 103 工具链比重下二进制更稳妥，未联网下载。
2. **TTS SSML 教训**：cosyvoice-v2 对长句 `<phoneme>` 会产生异常停顿（0.3–0.63s/字）。改用纯文本 + 措辞重写（调→挪、挨→靠、为对象→调查）后 0.202s/字正常。最终 59 句全部纯文本。
3. **RGBA+LANCZOS 黑块 bug（重要）**：画布为 RGBA 且 PIL ImageDraw 是替换式 alpha；LANCZOS 缩放按预乘 alpha 处理，任何 alpha<255 的区域缩放后变黑（曾致 design 场机械面板均值 4.2、早期“彩条”假象）。修复：`camera_finish` 先 `Image.alpha_composite(paper_base, im2x)` 压平再裁切缩放。
4. **Bahnschrift 中文豆腐块**：`p.dim()` 尺寸标注标签曾固定 `kind="bahn"`，含中文标签（“1.5 m 内有人”“促膝”）渲染成方框。修复：标签含 CJK 时自动切 Noto。Bahnschrift 自身覆盖 ≥ ≤ — · →，无豆腐。
5. **atempo 1.10**：龙小淳原始语速合计 292.6s 纯语音，按 1.10 倍速后 266s，加间隙+尾卡恰成 300.00s；语速仍在自然范围。
6. **字幕窗 [s0-0.02, s1+0.55]**，相邻截断不重叠；SRT/ASS 与烧录字幕同源同窗。
7. **视觉 QA 方法**：14 场景单帧先数值自检（黑块率/边缘裁切/字幕带），再用外部视觉模型逐场景转录核对；视觉模型对“边缘被裁”有幻觉（页码右缘 1864<1920、1899 为边框线），凡“被裁”结论一律回到像素数复核。
8. **渲染进程模型与两起中断**：Windows spawn 池 6 workers。中断一：基础设施服务中断杀死主进程（worker 全部 BrokenPipeError 级联，非代码 bug）。中断二：本会话 PTY 命令超时清理时把与 PTY 共控制台的渲染子进程一并带走（err 里是 KeyboardInterrupt）→ 之后渲染一律用 `Start-Process -WindowStyle Hidden` 独立控制台启动。渲染崩溃三：`core.dim` 的 `ext` 引出线分支条件式优先级 bug（`col + (150,) if len(col)==4 else col` 把 4 元组拼成 5 元组 → PIL TypeError），仅“促膝”标注走到该分支且只在动画后半出现，14 帧测试抽样未暴露；在 seg15（帧 4200+）崩溃。修复为固定 4 元组 `(col[0],col[1],col[2],150)`，并补 16 个晚段时间点冒烟测试全过。**分段渲染设计**（300 帧/段 × 24 段，完成段按时长校验跳过 → 断点续跑）使崩溃只损失 1 段而非全片：第一次渲染完成 15 段后崩溃，重启跳过 15 段续渲 9 段 + concat（40.8min）。ffmpeg `-nostats -loglevel error`，每段 stderr 落盘；`code/auto_finish.py` 守望渲染完成标记后自动执行 finalize。
9. **跨任务干扰事故（如实记录）**：2026-12-27 05:5x 清理"疑似残留渲染进程"时，误杀了兄弟种子任务 `envpsy2-6-1-2d` 的渲染进程（其命令行为 `render.py full`，工作产物指向 2d 目录 `out/video_noaudio.mp4`，进程层面无法与自家残留区分）。该任务的渲染被中断，本任务无法在不违反隔离纪律的前提下代为恢复。教训：清理进程前应先用 `Win32_Process.CommandLine` 完整核对输出路径归属。

## 4. 阶段计时与用量（可查证）

- TTS（最终轮，`build/audio/usage.json`）：59 调用 / 59 成功 / 0 失败；每句 1 次尝试；调用合计 261.9s；语音合计 292.6s；usage.characters 合计 2853。
- 另有一轮早期 SSML 探索性合成（`build/tts_stdout.log` 汇总：59 calls、1898 字、usage 3018），因长句异常停顿全部弃用重录。
- TTS token 用量：接口仅返回 usage.characters，**无 token 字段，不臆造**。
- 渲染吞吐：~1.1 帧/s（6 workers + libx264 slow，CPU 全饱和，瓶颈为总 CPU 而非管道）。第一次全量渲染进行到第 15 段（帧 4200+，约 64min）时因 dim-ext bug 崩溃；重启后跳过已完成的 15 段，续渲 9 段 + concat 共 40.8min。单帧成本 ≈1.6s（主进程无争用时）。混流+自检（finalize.py）约 2.5min。
- 其余各阶段墙钟时间未逐一记录的（脚本编写、视觉 QA 修复循环），不做虚构补充。

## 5. 使用方法

- 复看：直接播放 `final.mp4`。
- 重建：按第 1 节顺序执行 `tts.py → timeline.py → audio_build.py → render_frames.py test/full → subs_export.py → finalize.py`（均用 `D:\ComfyUI_windows_portable\python_embeded\python.exe -X utf8` 运行）。
- 改讲稿：改 `script_data.py` 后重跑 tts（有缓存，改动句才重合成）。

## 6. 已知限制

- 视觉为程序化 2D 矢量插图（非实景/3D），教学图解取向。
- 视觉模型复核仍报告若干“文字贴边框”级别的观感问题：面板标题与面板上边框净距 30px(2x)、chip 文字与框上沿净距 20px(2x)，逐项像素复核均无实际重叠或裁切，属低风险观感项（为不牺牲已渲染进度未再放宽）。
- 唯一硬数量要求 300s（280–330 门）按 300.00s 命中；其余数字均来自 source.md。
