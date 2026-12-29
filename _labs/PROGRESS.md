# 项目 103 · 交互教学网页（兜底进度台账）

> 更新时间：2026-11-05 02:05（第 2 次更新：确认 GPT 周额度耗尽，约 17 小时后重置 ≈ 今日 19:05）
> 管线：`_labs/labgen.py`（sol high 出设计任务书 → 出单文件 HTML → 自动门禁）+ `_labs/run_batch.py`（多线程、断点续跑）

## 一、已完成并上线（门禁全绿）

| 编号 | 实验 | 页面 | 路由 | 门禁 |
|---|---|---|---|---|
| DRW-L01 | 量你自己的房间（尺寸账·闭合检查） | liangfang_lab.html | `/drwlab/liangfang_lab.html` | ✅ 12/12 |
| DRW-L02 | 尺寸标注工作台★（四要素·三层） | biaozhu_lab.html | `/drwlab/biaozhu_lab.html` | ✅ 12/12，自检 24 项 |
| DRW-L04 | 形体拆解实验（爆炸拆解·三视图） | chaijie_lab.html | `/drwlab/chaijie_lab.html` | ✅ 12/12 |
| DRW-L05 | 轴测参数工作台（斜二测/正等测双窗） | zhouce_lab.html | `/drwlab/zhouce_lab.html` | ✅ 12/12（重生成 1 次） |
| DRW-L07 | 建施图寻宝（分层·三问·跨图对数） | xunbao_lab.html | `/drwlab/xunbao_lab.html` | ✅ 12/12（人工修 1 处空引用） |
| DRW-L08 | 平面布置工作台★（家具·动线净宽） | buju_lab.html | `/drwlab/buju_lab.html` | ✅ 12/12 |

门禁 12 项：static / ready / lab_id / consoleErrors=0 / selftest≥12 且 0 失败 / export_fields / determinism / smoke / smoke_state / extra≥3 / screenshot / visual。

目录页 `http://127.0.0.1:8861/labs.html` 已改为两门课双表：室内空间设计 14 行（L03/L04/L04K 可玩、L06P 预览）、设计制图 9 行（上述 6 个可玩，L09/L10/L12 规划中）。

## 二、未完成（13 个）

设计制图：DRW-L09 剖切位置选择器、DRW-L10 图纸目录拼装、DRW-L12 全套整合＋答辩导出
室内空间设计：ISD-L01 观察与问题标注、L02 人体尺度包络、L05 动线与通达、L06 空间围合与视线、L07 采光照明、L08 材料色彩、L09 家具收纳、L10 技术疑点、L11 A/B 评议、L12 作品包

**阻塞原因（2026-11-05 02:05 更新）**：GPT（ChatGPT/Codex sol 通道）**周额度已用完，约 17 小时后重置（≈ 19:05）**；此前代理账号 refresh_token 也已失效（`invalid_refresh_token` → 401）。GLM 另计（额度 429，02:41 后恢复），但按要求设计与编码均须用 sol。即：重置前还需先完成一次代理登录，登录与额度重置**两者都满足**后才能续跑。

**恢复办法**：①额度重置后，浏览器打开 `http://127.0.0.1:8080/` 用 ChatGPT 账号登录（或点开 OpenAI 授权页完成“继续/允许”）；②后台看守进程已续期（pid 8376，22 小时窗口，日志 `_labs/watch.log`），检测到登录成功会先跑 sol 探针，再自动续跑剩余 13 个实验、跑完自动重挂 8861 目录页。若 22 小时窗口错过，手动执行：

**续跑命令**（自动跳过已过门禁的实验，断点续跑）：

```powershell
cd D:\qjcNetDiskDownload\deepseek-harness\project\103
python _labs\run_batch.py --all --workers 3
```

跑完再执行挂载与验证：

```powershell
python _labs\mount_labs.py          # 补路由 + 更新目录页 + 重启 8861
python -X utf8 _labs\_check_labs_page.py
```

## 三、管线要点（便于交接）

- 合同：`_labs/contract.md`（单文件 ≤160KB、无外链/无 Math.random、三层反馈不合成总分、口径四分标注、`window.__LAB` 规范、导出口径 `drw-lab-v1` / `isd-design-v1`）。
- 队列：`_labs/queue.json`（19 个实验的 id/课程/目录/页面/章节来源/导出字段/min_extra/端口）。
- 单实验入口：`python _labs/labgen.py --id DRW-L09 --stage design|code|gate`；`--force` 强制重跑。
- 门禁实现：`qa_harness_tpl.html` 注入 iframe，Chrome headless `--dump-dom` 取 `QA_RESULT_JSON`，截图存 `qa_initial.png`。
- 已知坑：① Chrome 需 `taskkill /T` 兜底超时；② 相对路径截图会落到错误目录（已改 `.resolve()`）；③ 页面里 `data-action="ring"` 的次要按钮不含 `<em>`，渲染时必须判空；④ PowerShell 长 `Start-Sleep` 会重置 shell 并杀掉后台子进程，后台任务用 `Start-Process -WindowStyle Hidden` 且轮询间隔 <300s。