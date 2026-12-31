# 实验六：动作数据化（Kimodo 路线）

日期：2026-12-30 下午
背景：S4《还没坐下》用户验收否决（走路极不自然/歪头脸不对/耳朵不像耳朵），六轮代码修订后结论——**步态自然度不在代码路线收敛域内**（幅度原则、接触逻辑、IK 都可修，timing/重量感不可编）。调研三条动作数据路径：DWPose（视频提取）/ Kimodo（文本生成）/ Motion Match（库检索）。用户选 Kimodo 先试。

## Kimodo 概况
- NVIDIA 运动扩散模型，700h 商用友好动捕训练，Apache-2.0 代码
- 本机 GTX 1660 6GB / C 盘剩 20G → 不本地跑
- **在线入口：OzzyGT/Kimodo_SOMA HF Space（ZeroGPU）**，匿名可用（agents.md 警告匿名会限额，实测 4s/50steps 一次成功）
- API：POST /gradio_api/call/v2/generate {model,prompt,seed,seconds≤10,steps} → SSE 轮询 → NPZ
- 调用坑：①事件 ~15 分钟过期（404），尽快消费；②pwsh 里 curl.exe 传 JSON 体会被引号规则弄坏，用 requests/Invoke-WebRequest；③SSE 用 requests stream 逐行读

## NPZ 结构（SOMA 77 关节，30fps）
- posed_joints (T,77,3) 世界坐标 Y-up 前进+Z
- foot_contacts (T,6) [L_heel,L_toe,L_toeend,R_heel,R_toe,R_toeend]
- smooth_root_pos / root_positions / global_root_heading / local_rot_mats / global_rot_mats
- 关键关节索引：Hips=0 Spine1=1 Spine2=2 Chest=3 Neck1=4 Neck2=5 Head=6 HeadEnd=7
  LSho=11 LArm=12 LFore=13 LHand=14；RSho=39 RArm=40 RFore=41 RHand=42
  LLeg=67 LShin=68 LFoot=69 LToe=70；RLeg=72 RShin=73 RFoot=74 RToe=75

## 首个验证（4s walk, seed42, prompt: hesitant tired gait）
**数值验收全部通过（对比真人慢走生物力学）：**
- 接触期脚尖漂移 3.8–13mm（钉地）
- 髋高 23.5mm 双峰/步（教科书 COM 模式）；8 峰/4s
- 膝角：摆动 74°、支撑 5–20°（载荷吸收 20°=真人值）
- 摆动净空 10–12cm；支撑/摆动 0.8/0.4s（占空比 0.67）
- 视觉模型给火柴人 6/10 的"支撑腿偏直"恰是其风格化动画偏差——数值正确

预览产物（exp6-kimodo\）：stick_sheet.png（24格跟随镜头）、stick.mp4（30fps）、tracks.png（轨迹图，脚部线画太贴底被判读失败——以后轨迹图用时间轴非空间轴）

## 第一轮集成结果（exp6r1，2026-12-30 晚）
素材：shot1_walk_seed101.npz（7.00s，4.84m，0.69 m/s，9 步）
- 新增 studio/motion_data.py（重定向层），改 character.py / film.py / scene.py
- **数值忠实性通过**（s4/qc_v2.json）：支撑脚漂移 7.0-17.6mm＝源值；支撑膝角 158.7-175.2°（＝源 5-22°）；髋起伏 12.68px＝35mm×367.99px/m；帧间最大关节步 57.0px ≤ 数据包络 57.4px；镜头1 175 帧
- **构图缺陷（已确认，未修）**：固定机位 + 位移 1781px → 第150帧起走者从右侧出画（150-174 帧字节相同）。旧版 7 秒后停在长椅旁
- 根因：**数据与镜头设计的物理尺度冲突**。旧版 7s 只走约 700px（≈0.19 m/s，比真人慢 3.5 倍，这正是"原地表演走路"来源之一）；真实速度 0.69 m/s 在 1920 固定画幅里放不下 4.84m。修法是**跟拍镜头**，不是放慢数据
- 数据缺陷：手臂不是反相摆动（左右腕前摆相关 +0.445），是"双手扶背包带"姿态——prompt 里写了 "carrying weight on their back"。需重新生成
- 源数据无停步动作，末尾仍在迈步
- 视觉模型对重定向版仍给 5.5/10，抱怨"滑步/无起伏"——与数值矛盾（跟拍/固定机位下钉地的脚在画面里会后移，被误读为滑步）。**数值优先**
- 子进程在写报告阶段停滞 30 分钟（0 CPU），已 kill；交付物在磁盘上

## 第三轮结果（exp6r3，全新会话，2026-12-31 晨）
简报：`studio/brief_exp6r3.md`（自包含）。新会话 `session-3364e041`（旧会话 cbd1e29c 已 4.1MB 压缩态，每轮 LLM 交互约 20 分钟 → 弃用）。

**主持侧独立复核（不采信子任务自报）**
- 800 帧 / 32.00s / 1920×1080 / 25fps / h264 yuv420p；切点自动检出 250、450、625
- 镜头 3/4 与 `final.mp4` 第 350–699 帧逐帧像素哈希一致：**350/350**
- 镜头 1：走者 250 帧全部完整在画内（bbox x 103–1202、y 172–1077）；跟拍后中心占画宽 40.4%–52.4%；摄影机平移 1701.55 film px、帧间最大 13.76px、单调；far 层 250 帧 alpha 全 255、450 张 PNG 边框最暗 16（无黑边）
- 镜头 1 末帧：双脚 flat、末 1s 速度 0.041 m/s；走者 bbox 右缘 1025、读者左缘 1247 → 222px 空座完整在画内
- 镜头 1 步态：支撑漂移 3.31–19.97mm；膝角 115.7–176.1°（支撑 142.5–169.4°）；髋起伏 18.13 film px；帧间最大关节步 49.94 ≤ 源包络 50.15；rig 屏幕膝角 vs 源 3D 平均误差 0.18°
- 镜头 2：重定时 站立 0–0.67s→片 0–2.5s；下蹲 0.67–2.7s 按 0.8×→片 2.5–5.04s；保持→7.96s（末帧源 t=5.62s）。末帧髋沉 247.6 film px、膝屈 117°、双脚 flat；头 yaw 8.7–79.4°→rig 53–88°、pitch 0–74°→×0.54 封顶 40°；逐帧最大步 head_angle 2.42°/pitch 1.57°/torso 0.89°
- 画面兜底（外部视觉，仅查低级错误）：无断肢/反折/穿地/浮空/五官错位；遮挡正确；无黑边/图层断裂；风格与锚点保持

**已知不足**
- 镜头 2 下蹲过程双脚滑动 39–140mm（源数据自身；源整段后移约 0.08m）
- 镜头 2 脚被画幅下沿裁切（地面线在画外 151px，与旧版镜头 2 机位相同）
- "犹豫"靠拉伸站立段＋下蹲 0.8× 实现，非源数据自带
- 源数据手臂为下蹲前伸保持平衡，无握背带手势
- 可调旋钮：`motion_data_v3.py` 的 `HEAD_TURN` 映射、`HEAD_PITCH_GAIN`；改完重跑 `build_v3.py`＋`deliver_v3.py`

新代码：`motion_data_v3.py`、`planes_v3.py`、`film_v3.py`、`build_v3.py`、`deliver_v3.py`（`motion_data.py` 保持 v2 原样；`scene.py` 只加 `people(only=)`；`character.py` 只改 kimodo 分派）
交付：`s4/final_v3.mp4`、`qc_v3.json`、`compare_v3.png`、`dense_shot1_v3.png`、`dense_shot2_v3.png`（已发飞书待用户眼检）

## 阻塞项（已解决）
ZeroGPU 匿名配额用尽；用户提供 HF token（itsnone，fineGrained）后恢复正常。kimodo_gen.py 已加 `X-HF-Authorization: Bearer $HF_TOKEN` 头（token 只走环境变量，不落盘）。

## 新数据选型（2026-12-30 夜，token 后生成 6 段）
| 文件 | 内容 | 数值 | 结论 |
|---|---|---|---|
| walkstop_seed303 | 走→停 10s | 末 1s 速度 0.55 m/s，未停 | 弃 |
| **walkstop_seed404** | 走→停 10s | 5.46m；末 1s 0.076 m/s、双脚着地；摆臂 167/176mm，腕-腿相关 −0.25 | **镜头1 采用** |
| shot2_sit_seed505 | 站→看→半蹲保持 8s | 站立 0.67s→2s 渐降→保持 5s；髋降 454mm；膝 117°；头 yaw +9..+80°、pitch −2..+74°（有转头低头） | **镜头2 采用**（犹豫段不足→重定时：拉伸站立段＋下蹲 0.8×） |
| shot2_sit_seed606 | 同上 8s | 髋降 570mm、膝 148°＝坐到底 | 弃（违背"还没坐下"） |
| shot2_sit_seed707 | 强调久站犹豫 10s | 起始即半蹲（膝 113°），无站立段 | 弃 |
| shot2_sit_seed808 | 同上 10s | 0.3s 起蹲、1s 内完成 | 弃（下蹲过快） |

镜头1 的 7 秒时长与 10 秒数据冲突 → **改片长**：镜头1=10s（250 帧）、镜头2=8s（200 帧）、镜头3/4 各 7s 不变 → 全片 32s。走-停数据末段真实停住，与镜头2 起始站立衔接。
