# 《拥挤》Part B / 代码绘制与交付

在 `D:\AI-Teaching-Assistant\groups\g1\exp7-diffusion` 下运行。所有画面由这些源码绘制，不用外部贴图、扩散模型或 Part A 的像素。制作时参考了 G1 末帧的构图和色彩统计，复现不需要 G1。目标是静态正面全景，镜头中没有字幕、计数器或音轨。

## 复现

```powershell
$py = 'D:\ComfyUI_windows_portable\python_embeded\python.exe'
& $py -X utf8 .\codeB\render.py trial
& $py -X utf8 .\codeB\render.py final --out .\codeB\replay
```

- 依赖：Python 3.12、NumPy、OpenCV、pycairo、Pillow、PyAV（内含 libx264）。不需要运行 ComfyUI 服务。
- 先在 `_work\trial` 试渲 48 个姿态，等距覆盖第 0–239 帧。**trial.mp4 是 2 秒加速抽样，仅用来调试**，不是交付片。`final` 才按 24 fps 连续绘制满 10 秒。中间文件位于 `_work\final`。
- 初次交付时不加 `--out`，默认使用项目 `out\`。发布目标有任何同名文件则停止，复现时需指定新的目录。中间缓存由本项目管理。

## 画面与时间表

- `atelier.py`：绘图、纸纤维、含水色斑、笔缘积色。水彩背景与角色轮廓的渗化幅度不同。
- `park.py`：固定种子的公园、远景房屋、树冠、草地、石板地、午后光斑和三张长椅。
- `people.py`：八位邻座的面部、服装、报纸、耳机、包袋和鞋。每次渲染只绘一次人物底层。
- `acting.py`：主角逐帧造型。`Acting` 中的曲线按秒编辑；第 0–47 帧收步，第 48–143 帧低头、看两边、收包；第 144–239 帧分脚转身、收肩、下沉、回弹和双手落膝。`joints` 控制手肘、手腕，`draw_actor` 控制手臂遮挡。
- `camera.py`：固定机位合成。保留背景的纸纹坐标，人物衣服上的颜料跟随动作；脚底投影、邻座接触阴影和少数飘叶单独算。
- `render.py`：试渲、正式渲染、BT.709 转换、H.264 编码、回读和导出。关键帧为 000、121、196、239。接触表 4 列 × 5 行，按行排列，每隔 12 帧取样。格子下方标注源帧号和 24 fps 时码。

## QC 字段

`codeB_qc.json` 中 `trajectory` 每项对应一个解码帧，帧号从 0 开始。`mustard`、`teal`、`chestnut`、`leather` 分别为开衫、长裙、头发和托特包。`cx/cy` 为色块像素重心，`bbox_xyxy` 为含端点的包围框，原点在左上。为排除邻座的同色区域，先用主角透明度和部位窗口限定范围，再统计解码后的 HSV 颜色。`silhouette` 是源绘制遮罩；`rig` 是动画控制点，两者不是从视频反推的姿态。

`checks` 核验流格式、帧数、逐帧 PTS、时长、黑帧、轨迹、落座连续性、轮廓连通性及固定区域亮度差。CRF 从 x264 写入码流的 SEI 读取。`descent` 给出落座区间发色重心的垂向变化。`texture_samples` 是地面及树冠的局部数值，不是对风格一致性的主观评分。请结合关键帧、接触表和正常速度的成片复核画面。
