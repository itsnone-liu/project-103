# brief.md｜种子 1 委托（2026-12-27 重启，按 12/23 实验结论配方）

独立制作一部可独立学习的 300 秒（门禁 280—330 秒）中文线上教学 MP4，主题"个人空间与人际距离：看不见的气泡"。唯一课程资料 source.md。面向环境艺术设计专科自考学生，看完能做到 source.md 所列三件事。教材案例是例子，不是硬性数值、视觉处方或配音稿。专业事实准确（数字与结论以 source.md 为准），追求你最高水平的原创视觉和声音，画面文字仅辅助。总时长 300 秒是唯一硬性数量要求；旁白字数自定（配音为 CosyVoice 龙小淳，语速约 4.7—5 字/秒，供预算参考）。
不得使用其他作品或模板。

只在当前独立目录工作，禁止查看上级/其他工作目录、调用记忆、派生子代理、向用户发文件。允许读系统字体/库及 103 项目 audio.py 仅用于合成语音。Win 本地 python（D:\ComfyUI_windows_portable\python_embeded\python.exe，-X utf8）有 numpy scipy PIL moderngl GTX1660S cv2 soundfile imageio_ffmpeg.get_ffmpeg_exe()。D:\qjcNetDiskDownload\deepseek-harness\project\103\audio.py 用 sys.path.insert 后 import audio; audio._cosy_tts(text, Path('...mp3'), 'cosyvoice-v2/longxiaochun_v2', 0) 24k mp3；语音用此音色，单路逐句缓存。可用其 _tts_key() 和 COSY_URL 同款请求自行记返回 usage，禁止输出密钥。同步记阶段耗时、调用/失败数、文本及字符、可得的 tokens，未知不编造。注意嵌入式 Python 要显式加 import 路径。
收口：1920x1080 24fps H264 AAC，完整烧录中文字幕（字幕从实际语音段时间轴生成），final.mp4（母版质量优先，不设码率上限；若飞书直发需要可另出 ≤28MB 压缩版，可选）。独立实现所有画面、音频、剪辑、验收，保留代码、讲稿、字幕和阶段证据，交接 note.md 写明步骤顺序、决策、起止时间、用量、局限。自己实测抽帧，必要时修订；无需等任何审核，尽早启动长任务，完成后回报。不要向其他目录读写，若初始 cwd 异常先核对。
