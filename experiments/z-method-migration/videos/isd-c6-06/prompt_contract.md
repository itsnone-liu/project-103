# 技术契约：isd-c6-06 视频课件渲染代码

你为自己的口播稿与分镜（附后）实现一支 1920×1080、24fps、`__TOTAL__` 秒的教学动画视频渲染代码。技术上必须严格遵守下列硬约束，画面与叙事设计则由你自己的分镜决定。

## 硬约束（违反即废）

1. 单文件 `index.html`，无网络依赖、无外链资源、无字体下载。画布：`<canvas id="stage" width="1920" height="1080">`，全帧 1920×1080。中文用系统字体。
2. 页面加载后立即可用，全局对象：
   ```js
   window.P103 = { duration, fps: 24, width: 1920, height: 1080, renderFrame(t) }
   ```
   - `duration` 必须逐字等于 `__TOTAL__`（含小数，禁止取整）。
   - `renderFrame(t)` 接收秒，纯函数式整帧重绘（先 clearRect 再画），返回 `true`。同一 t 渲染结果完全一致。
   - 禁止任何自驱动动画（requestAnimationFrame/setInterval/setTimeout 反复重绘）、禁止 Date.now()/performance.now() 驱动画面、禁止未种子化的 Math.random（随机需求用固定种子 PRNG）。
3. 页面脚本顶部自检：`narr_starts` 长度 = 句数+1、单调递增、末项等于 duration；任何一项失败 throw（错误消息以 P103_ERROR 开头）。
4. **字幕带铁律**：画布上禁止绘制旁白句子、字幕条、字幕背景；`y >= 860` 区域不得出现任何文字、数字、注记（后期会在该区域烧入字幕）。`narr_starts` 只用于驱动画面事件，不得把旁白文本画上画布。
5. 每一幕开场瞬间画面已有完整可读构图（禁止空屏渐显）；旁白句起点（下方 narr_starts，n+1 项含终点）是画面事件的锚。
6. 你分镜 Parameters 节里列的关键数值与事实，画面呈现必须诚实：涉及数值的图形（房间净尺寸、家具占用、通道净宽、面积对比、切换动作的位移）要真按数值画（比例、距离、面积不得示意化失真），代码内用 Object.freeze 常量表固化口径并在加载时自检，越界即 throw（P103_ERROR 前缀）。
7. 只输出一个代码块：完整 `<!doctype html>` 到 `</html>` 的单文件，无解释。

```js
const narr_starts = __NARR_STARTS__;
const duration = __TOTAL__;
```
