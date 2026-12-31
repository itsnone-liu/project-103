# S2 记录｜实验五·代码角色系统（Astra 6.3 完全委托）

2026-12-30。run 目录：`exp5-2d/s2-run01/`（studio + control）。

## 启动机制

`node D:\dsh-021\node_modules\@deepseek-ai\dsh\lib\bin.js --profile headless --patch control\run.yml "任务句"`，WorkingDirectory=studio。必需环境变量：`CODEX_PROXY_API_KEY`（注册表注入）＋ `DSH_PERMISSION_MODE=danger-full-access`（否则子代理无审批通道直接弃案）。run.yml：llm-pi-ai codex-gpt/8080，模型 gpt-6.3-astra，**input [text,image]**（种子 run 时代没有的能力），xhigh。会话：`session-cbd1e29c-1357-4c95-8d9c-41b5aeb1b39a`，续跑用 `--session-id`＋stdin 传任务。

## 委托结构

brief.md：完全委托（定向视觉研发）——refs/ 锚点图（压缩 JPEG<1MB）＋ 锚点规范.md（唯一权威规格）＋「参考是方向，交付必须原创」条款＋机器事实（含 8080 视觉自检接口）。交付：character.py 参数化系统＋静帧网格＋qc.json＋note.md。

## 交付（三轮后）

- `character.py`：`render(role, angle, pose, mood, shot, bg, prop, gesture, seed, audit)` 一行调用；angle 0–180 连续插值；8 表情＝眉/眼/嘴参数；150 单位头高，6.5/7 头身；2× 超采样；投影 (+5,+5) 模糊 2.7 透明度 16%（收口轮从 22% 压低）。
- 7 张拼板 78 格：turn×2（四视角×三姿势）、face×2（正面/45°×8 表情）、gesture、yaw（22.5/60/112.5/150°）、contact（手-道具接触特写，第二轮新增）。
- `check.py`：384/384 参数组合过；眼镜 192/192（部件 ID＋墨色像素双重验证）；纸层 16–73/帧；投影方向全部右下；配色 hex 容差 ±10。

## 主持侧视觉验收循环（三轮）

| 轮 | 外部识图结论 | 回传缺陷 | 修订结果 |
|---|---|---|---|
| 初版 | 主角转面 8.0/10（风格 8.8）；配角 7.5/10（眼镜 9/10） | 手贴片/肩带断带/比例漂移/坐姿凳面穿帮/行走上身静/背面镜腿短/浮雕感 | 7 项全改＋新增 contact 板 |
| 二轮 | contact 6.5/10；转面：比例✓凳面✓45°基本收敛 | 三个接触节点（虎口夹带/指尖绕边/书底压掌）＋背面髋膝＋持书行走随动 | 三处局部改 |
| 三轮 | contact 7.0/10「已接近二维剪纸动画制作资产标准」 | —（收敛到 2D 剪纸语言固有极限，收口） | — |

## 主持侧结论

**S2 通过。** 身份一致性/配色/剪纸分层语言/参数化覆盖达验收线；手部接触从"贴片"进化到"可读抓握"（4→7/10），残余差距属 2D 剪纸语言的本征极限，S4 若有特写需求可按镜头再调。系统入口主持侧实测：`render('reader',45,'sit','好奇','bust')` → 720×800 RGBA 透明底 ✓；yaw 插值 ✓；audit 返回层计数 ✓。

## 意义（对照批产弱点清单）

S0 帧审列的批产弱点：人物重复素材无五官、无光源系统、无镜头语言、手部符号化。S2 直接解决前二：参数化五官（8 表情）＋统一投影方向（光源纪律）。手部从符号化升到结构化分层。镜头语言留 S3。
