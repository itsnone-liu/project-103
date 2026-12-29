# 线上实验室统一实现契约 v1（DRW / ISD 共用）

> 本契约是《设计制图》与《室内空间设计》两门课全部线上实验的**唯一硬约束**。
> 生成（sol 高推理）与门禁（qa_run）都以本文件为准；与课程读本冲突时以本契约为准，教学口径以读本为准。
> 沿革：ISD-L03/L04/L04K/L06P 与 DRW-L03/L06/L11 已验证的产线纪律，沉淀为此契约。

## 0. 产品定义

一个实验 = **一个单文件 HTML**，学生打开即用：左侧任务卡（教学语境＋本轮要做什么）＋中间工作区（Canvas 或 SVG/DOM 的确定性交互）＋右侧记录与反馈（三层面板）。无后端、无网络、无 AI 运行时；平台无关，`file://` 双击可开，也可静态托管（8861）。

## 1. 硬约束（违反即门禁 FAIL）

1. **单文件**：inline CSS + inline JS，最终文件 ≤ 160KB（UTF-8 字节）。禁止 `<script src>`、`<link href=http>`、`fetch(`、`XMLHttpRequest`、`import`、任何外链字体/图片/库。
2. **确定性**：禁止 `Math.random`（需要扰动用固定种子线性同余或哈希）；同一状态必须得到同一报告（纯函数规则引擎）。
3. **零 AI 运行时**：判定全部是确定性规则；任何"建议"都要能说出依据章节，不得出现模型调用。
4. **口径红线**：工程数值四分标注 —— 已核实 / 教学常用值 / 教学假设 / 须核验。国标只给查核入口，**不对真实工程下合规结论**；答辩、评图类不得给"合格/不合格"总分。
5. **三层反馈分列，不合成总分**：
   - 观察层：你做了什么（客观记录：点了几次、量了多少、哪一段超限）
   - 规则建议层：确定性检查结论（每条必须带"依据：第N章××方法"或"教学常用值/教学假设"标注）
   - 教师判断层：占位留白（`teacher_review` 字段，学生/教师手填，程序不填）
6. **反馈无沉默**：任何点击、拖拽、滑杆、开关、缩放都必须有双通道响应 —— 工作区闪标/高亮 + 右栏一行反馈文案。点空白也要有回应（"这里不是可操作对象"）。
7. **视觉语汇与课程片一致**：深色背景（#10151c 系）＋等宽数值；图纸类遵守墨线三阶（粗/中/细＝线型三岗）；教学层标注用蓝注、ERR 病灶圈、GHOST 残影。

## 2. 结构骨架（强制）

```
<header> 课程/实验编号 · 标题 · 进度环 · 导出按钮 · F9 自检
<main>
  <aside id=task>   任务卡：语境（1段）＋本轮目标（3-5条）＋操作提示＋口径声明
  <section id=stage> 工作区：Canvas 2D（图纸/3D/布局）或 SVG/DOM（表单/目录/卡池）
  <aside id=panel>  观察层 / 规则建议层 / 教师判断层（占位）＋记录列表
</main>
```

工作区尺寸自适应，最小 960×620 可用；窄屏（<1100px）改为上下堆叠。

## 3. `window.__LAB` 运行时 API（门禁与自检的唯一入口）

```js
window.__LAB = {
  id: 'DRW-L02',            // 实验编号，必须与目录名一致
  ver: '1.0',
  state,                    // 纯 JSON 可序列化状态（当前环/已记录/指标）
  selftest(),               // → {ok:bool, passed:int, failed:int, total:int, tests:[{name,pass,detail}]}
                            //   测试数 ≥ 12，必须覆盖：数据表完整、每条规则的正/反例、边界值、导出字段
  export(),                 // → {lab, ver, user, ts, stage_pass:[...], metrics:{...}, teacher_review:{...}, events:[...]}
                            //   + 本实验专属字段（见各实验设计任务书）；ts 允许变化，其余必须确定
  debug: {
    reset(),                // 回到初始态（重绘、清空记录）
    smoke(),                // → {ok:true, steps:{...每个 true}} 走**真实 DOM 事件路径**（click/dispatchEvent）
                            //   跑通一轮最小完整流程：进入任务→完成一处判定→导出。不得直接改 state 伪造
    extra(),                // → {checkName: bool, ...} ≥3 条本实验专属确定性断言（见设计任务书 §5）
    ...本实验专属纯函数（measure/zoomTo/layerCount/ruleX 等，设计任务书 §6 列明）
  }
};
```

- `debug.smoke()` 必须复用真实事件处理函数，禁止 `state.x = 1` 式伪造；smoke 内部可调用 `debug.reset()`。
- `export()` 的 `user` 取输入框或 `'匿名'`；`ts` 为 ISO 字符串；`stage_pass` 为布尔数组（各环）。
- 所有 `debug.*` 纯函数必须是**无副作用**的（除 `reset/completeRing/…` 这类显式状态操作）。

## 4. 门禁（qa_run 通用 8 项，全部绿才算 PASS）

| # | 检查 | 判据 |
|---|---|---|
| 1 | static | 体积≤160KB；无 fetch/XHR/import/外链/Math.random；含 `window.__LAB` |
| 2 | ready | iframe 载入后 `__LAB && __LAB.state` 存在，无早期异常 |
| 3 | consoleErrors | 页面 `error` 事件为 0，`console.error` 为 0 |
| 4 | selftest | `selftest().ok===true && passed>=12 && failed===0` |
| 5 | export_fields | `export()` 含必需字段（lab/ver/user/ts/stage_pass/metrics/teacher_review/events）＋专属字段 |
| 6 | determinism | 连续两次 `export()`（剔除 ts）JSON 完全一致 |
| 7 | smoke | `debug.smoke().ok===true` 且其 steps 全 true（真实 UI 路径） |
| 8 | extra | `debug.extra()` 键数≥3 且全 true |

另加：截图 `qa_initial.png`（1600×1000）+ 视觉审（工作区非空白、无文字溢出、三栏在位）。

## 5. 自检层面板（F9）

按 F9 弹出遮罩面板：显示 selftest 13 项左右的 pass/fail 表、当前 state 快照、导出预览前 400 字符。面板只读。

## 6. 代码工程约定（历史踩坑）

- 全文包在一个 IIFE 里（**只允许开一个**，结尾闭合）；状态用 `const X = {...}`。
- **括号配平**：上一项目因一个多余右括号导致整块脚本失效；生成后必须 `node --check` 通过。
- 事件驱动重绘：只在状态变化时重绘；禁止常驻 rAF 循环。闪标/提示用 `setTimeout` 短时消隐。
- 长输出容易被截断：实现上按"骨架→数据→交互→环逻辑→导出"顺序写，便于续写拼接。
- 中文文案：简体；数值带单位；教学值一律写"(教学常用值)"或"(教学假设)"。

## 7. 数据契约（导出 JSON）

```json
{ "lab":"DRW-L02", "ver":"1.0", "user":"匿名", "ts":"2026-11-05T…",
  "stage_pass":[false,true,false],
  "metrics":{ "...": 0 },
  "teacher_review":{ "comment":"", "score":null, "by":"" },
  "events":[ {"t":0,"type":"…","payload":{}} ] }
```
课程侧契约名：DRW = `drw-lab-v1`，ISD = `isd-design-v1`。`events` 为逻辑时钟（从 0 递增的 tick），不含真实时间戳。

## 8. 平台内嵌回传 `COURSE_PRACTICE_SUBMIT`（2026-11-26 起强制，新卡默认内置）

平台 iframe 嵌卡时 URL 带 `?parentOrigin=https://平台域名`。学生点「提交」时：

- 报告 HTML **只渲染一次**得到同一字符串 `resultHtml`：本地下载（Blob）与 `window.parent.postMessage({ type: 'COURSE_PRACTICE_SUBMIT', resultHtml }, targetOrigin)` 必须字节一致；
- `targetOrigin` 只取 URL 的 `parentOrigin` 参数，**禁止 `'*'`**（报告含学生姓名/学号）；
- 仅 `window.parent !== window` 且 `parentOrigin` 为 http(s) 时发送；整段 `try/catch`，回传失败不影响下载；
- QA 静默模式（`window.__DSB_QA__` 为真）早退：既不下载也不回传；
- 学生身份字段：卡片提供姓名与学号输入（`export().user` 与报告含两者），报告缺身份时写「该卡未提供」；
- 导出 JSON 中另存一份 `resultHtml` 的 SHA-256（`metrics.report_sha256`），供教师端对账。
