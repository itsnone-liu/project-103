# 交接记录 · GNM 路线A 人脸多角度复原 v1

日期：2026-12-26
项目：Couple30 C2《再睡五分钟》人物图/视频管线 · canonical_v6 身份链
工作目录：`D:\AI-Teaching-Assistant\output\sfw-gen\gnm-lab`（实验/脚本）+ `103\gnm`（交付/画廊）
网盘：`/apps/ss2archive/gnm-routecA/`（含 manifest.json SHA256 台账）
画廊：`http://127.0.0.1:8861/gnm/gallery.html` ⑪-1~⑪-7 节（服务 `_serve_t1.py` 端口 8861）

## 1. 任务与用户裁决链

- 目标：同一人物（她的 v6 身份）多角度照片级复原；质量地板 = route ①（Klein 盘+ReActor）"一个底子出来的，能认得出"。
- 路线 B（早期）已弃。路线 C（SDXL-Lightning 全生成像素）被否："色彩不是照片，锐化不似真人"。
- 用户对路线 A 初版（A5–A8，纯生成）裁决："比刚才好很多，但一致性差。两个原因：① 骨相还原到完整面部要加软组织，一加就偏离；② depth 会损失细节 ⇒ 没找到骨相×原图的融合办法。"
- 本轮成果：**两段式融合机成立并 13 角量产通过**（用户已认可"这次比较好"，指令：做13角批量 → 已完成）。

## 2. 用户诊断的数据验证（为什么纯生成不行）

- A5–A8 四次独立生成（同骨相线）互相 GMR cos = 0.728–0.846：同骨相、四套不同软组织（"近亲不像同人"）= 原因①的量化。
- PuLID = 语义相貌级身份（眼鼻唇特征像她），非骨相级，GMR 天花板 ~0.5，无法通过换身份源/权重/深度对比度突破（A6/A7/A8 全部 0.47–0.55）。
- depth CN 只锁头姿+体积，五官几何细节靠 PuLID 近似 = 原因②。双 Union CN（canny 补边缘）尝试 = 平台输出管道直接死（见 §5）。

## 3. 最终机器（两段式，均已量产验证）

**段1 底子生成**：RunningHub workflow `1895850863892561922`（pose_strong_flux）
- FLUX.1-dev-fp8（非 GGUF）+ LoRA AWPortraitCN 0.85 + Flux手部稳定器 0.4
- Union-Pro-2.0 CN（type=depth，strength 0.9/end 0.85）吃 **GNM 真深度图**（z-buffer 猴补捕获，2–98 分位鲁棒归一 + gamma 0.75 + medianBlur 7 + bilateral）
- PuLID 嫁接节点 200–204（pulid_flux_v0.9.1，image=ref03，weight 0.9），32/61/89 三个 KSampler 的 model ← 203
- 种子固定 20260321/22/23；姿态词随角（正面/四分之三/全侧）；129=身份 ID 文本；136=false（关 Joy_caption 旁路）
- 产出 1536×1536 照片级姿态锁定底子（out_00 = 节点 67 保存）

**段2 贴脸**：`_reactor_single.json`（820\data\api_format）
- inswapper_128 + retinaface_resnet50，**source = ref03 真照片**（不能用正典脸，A13 反例 GMR 降到 0.6489）
- GFPGANv1.4 0.4（route①同款，补最后 ~0.03 GMR）
- 1 分钟/张，稳定

**GNM 深度图批量渲染**：`work\routec_depth.py`（13 角 AZ=[0,±15..±90]，frames 累积猴补，19 秒全出）

**批量机**：`work\routec_batch13.py`（双并发、逐角落盘可续跑、429 配额即停、`run_env.ps1` 包装运行）

## 4. 成果数字（az 系列全部对 v6 中心）

- 单角 az+45 融合（A12b）：GMR **0.7999 PASS** / SFace 0.7735 / 鼻偏移 −0.389 / 残差 0.0522（优于 route① 0.107）/ expr 0.014 / 色调 8.2；GPT 盲读"整体像真人照片、无贴图证据、眼裂偏长回归"。
- **13 角批量**：47 分钟 13/13 零失败；**GMR 12/13 PASS，均值 0.8718，最低 0.7732（az−75 贴线）**；鼻偏移单调 0.006→−0.429 / +0.241→+0.423（与渲染轨迹一致，姿态引擎全程有效）；SFace 0.65–0.81（±90 全侧脸 SFace 嵌入失效属度量边界，GMR 0.83 在扛）。
- 低分角（−60 首发仅 0.234、+60/−45/−75 0.74–0.755）**换种子重跑全部回升过线或贴线**（0.837/0.897/0.846/0.773）⇒ 低分 = 底子采样运气（unlucky roll）非机器缺陷；量产用 **QC+重播种闭环** 兜底。
- GPT 整板（batch13_montage）判读：无崩脸/无换脸痕迹/无肢体错误；跨图不统一项 = **服装/碎发型/色调冷暖**（+75 暖橙、−90 灰白雾为色调离群）——身份无虞，是造型问题。

## 5. 失败模式与工程结论（勿重复踩）

- **multiview_sheet 机器 API 全黑**：5 连全黑输出，已判死，弃。
- **单图嫁接不稳**：A9-full/A9a(canny)/A10(换脸前置重排) 均 SUCCESS-but-零输出。**双 Union CN（第二个 20b ControlNetApplyAdvanced）是管道杀手**；重排采样链（新 VAEEncode 喂 KSampler）也会触发。可编程嫁接只对"追加模型节点/换图输入"稳（PuLID graft、83.image←205 这种单点替换）。
- **平台 803 坑**：api dict 顶层塞非节点键（如字符串 `_r_url`）→ `Not a JSON Object` 拒单。非节点数据一律走函数参数。
- **A9b 疑云已解**：单文件返回（nodeId 67，1536）内容 = 换脸后像素但 ID 归属乱（平台文件关联不可信）；A11 复现（换种子 GMR 0.6411）证明 A9b 的 0.7969 是部分运气。两段式才是稳定解。
- **GMR 低分≠视觉坏**：az−60 首发 GMR 0.234 但 GPT+SFace(0.81) 双确认正常——近侧脸角度 GMR 提取偶发失效，用视觉+多度量交叉裁决。
- 同种子不同 worker = 位级不同结果（硬件非确定性），不要期待跨任务像素一致。
- 本地坑：`820\data\swap\` 下的文件偶发被网盘同步客户端占位驱逐（cv2.imread None）——用 103 分台副本。

## 6. 产物地图

本地：
- 终图：`820\data\swap\routec_batch13\final_az{+00..-90}.png` ×13（含 4 张 `*_old_seed.png` 重播种前版本）
- 底子：同目录 `base_az*.png`；QC：`batch13_qc.json`
- 拼图：`103\gnm\routecA\batch13_montage.png`（ref03+13角整板）、`fusion_montage.png`（融合六联）、`routeA_montage.png`（A5–A8 四联）
- 报告：`103\gnm\routecA\routeA_report.json`（fusion_round + batch13 全数字）
- 深度：`gnm-lab\routec_c\depth_az{±}.png` ×13 + `depth_face_az+45.png`
- 脚本：`gnm-lab\work\routec_*.py`（depth/batch13/qc_batch13/probeA5-A13/montage13/reseed_low3 等），统一用 `run_env.ps1` 跑

网盘（`/apps/ss2archive/gnm-routecA/`，manifest 带 SHA256）：
- 16 文件：final_az×13 + batch13_montage + batch13_qc.json + routeA_report.json
- 早前 8 文件：routeA_montage、A5–A8、depth×2、（旧 manifest）

画廊：⑪-5 路线A初版 → ⑪-6 融合轮（A12b）→ ⑪-7 13角批量（数字表+拼图）

## 7. 下一杠杆（按优先级，用户未裁决）

1. **造型锁**：服装/碎发/背景写进 ID 词统一全组（现在服装在黑圆领/细肩带/针织间漂移）。
2. **全组色调对齐**：白平衡/色调统一 pass，收掉 +75 暖橙、−90 灰雾两个离群（可本地 LUT 或全组重跑统一 lighting 词）。
3. **极侧角（±90）换侧脸参考照**强化 inswapper 落位（SFace 全侧失效，可用侧脸 ref）。
4. **表情维度**：fitted_params.npz 有 expression(1,4,1,383) 系数——表情复原轮（换表情重渲染深度+段1段2，机器不动）。
5. 后手（未启用）：fitted_params.npz 的逐照片相机（rotations/translation）照片投影纹理贴 GNM 网格。

## 8. 关键路径速查

- ref03：`821\examples\couple30_v1\identity\refs_extra\ref03.jpg`（换脸唯一正确源）
- canonical：`821\examples\couple30_v1\identity\canonical_v6\front.png`
- GNM 拟合：`gnm-lab\fit_c30v6_large\fitted_params.npz`（identity 253 / expression / rotations / translation）
- 渲染：`gnm-lab\bake1c\big_az{±}.png` ×13
- RunningHub：`820\experiments\rh_task.py`（run_workflow_json / wait_task / upload_file / collect_file_urls）
- 画廊服务：`103\_serve_t1.py`（8861；改路由后 kill 所有 serve_t1 python 再重启，用 Get-CimInstance Win32_Process 过滤）
