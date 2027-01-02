# 《拥挤》Part C · 空镜

Part C 独立运行，只从 Part B 引用 `park.py` 和 `atelier.py`。运行路径不加载 `people.py`、`acting.py`、`camera.py`、`render.py`，不读取 Part A/B 的影像。湖上只有船身、两片帆和倒影，不绘制乘员。画面唯一的活动动物是一只小鸟。

## 复现

从 `D:\AI-Teaching-Assistant\groups\g1\exp7-diffusion` 运行：

```powershell
$py = 'D:\ComfyUI_windows_portable\python_embeded\python.exe'
& $py -X utf8 .\codeB\renderC.py trial
& $py -X utf8 .\codeB\renderC.py final --out .\codeB\replayC
```

需 Python 3.12、NumPy、OpenCV、pycairo、Pillow、含 libx264 的 PyAV。`trial` 选 48 个姿态，覆盖进出画、着陆与起飞两侧，在 `_workC\trial` 留下抽样片和检验记录。抽样片按 24 fps 播放，不是正式的 10 秒时间轴。`final` 启动前核对试渲结果及六个源码的 SHA-256，逐帧绘制 0–239，在 `_workC\final` 内完成全部检查后发布。不加 `--out` 时默认发布至项目 `out`，遇到已有同名文件则拒绝覆盖。

## 绘制与时间

- `still_life.py`：原版三张长椅及支撑、木结、叠好的炭灰外套和米白帆布包。物品只画一次，固定在中椅。金属件和木板光斑不跟随草地云影。
- `lakeside.py`：原公园的天空画法、树冠色板、树干位置、日照方向、地砖和水彩材质。新增远岸、湖面、白帆和水光；三层草地错相摆动，云影自右向左。
- `visitor.py`：单片叶子飘入后落至地砖，210 帧起停稳；小鸟从左飞入，144 帧着落在中椅，144–179 帧双足固定在靠背上，180 帧起飞向右离场。以从 0 起算的帧号为准。
- `renderC.py`：合成、编码、回读、QC 和交付。接触表 4 列 5 行，每 12 帧一格，帧号与时码在格外，细金线标记停栖时段。关键帧 000、132、162、239 均从最终视频直接解码。

## QC 说明

- `trajectory` 记录每帧湖帆、云影、叶子和鸟的源绘制数据，以及解码后的亮度、固定区域差值、椅脚配准和局部颜色证据。框坐标为左上角原点的像素坐标，边界含端点。
- `props` 在两件物品实心部分向内收缩 4 像素，避开透明处、提手内空隙与轮廓渗色。原始画面逐帧核验像素哈希；另报有损编码后与首帧的最大平均绝对差。
- `fixed_camera` 对实木内部取样，同时在解码成片里用椅脚模板测位移。靠背缝内可见摆动的草，不属于静物。
- `bird` 和 `leaf` 的时序来自绘制层，分别以解码后停栖区暗色像素和落地处橙色像素辅助核验。`environment` 在草地左、中、右测最暗帧，验证云影移动方向。没有人物的依据是独立、封闭的绘制层和导入记录，不是用识别模型给出的结论。
