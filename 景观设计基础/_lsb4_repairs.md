# 《景观设计基础》B4 批产返工与修复记录（2026-12-18）

口径：B4（ch10—ch12 共 16 段，全书 **62/62** 收官批）沿用 B2：llmapi sol 高推理＋GPU NVENC＋默认语速（`P103_RATE_BASE=0`）＋时长门禁 280—330 s＋口播字数窗 **1,460—1,520**＋**文字探针前置到渲染前**（bad>0 或运行错直接 FAIL、不开渲）。

终态：16 段文字探针复扫 **3,214 帧 bad=0 errs=0**；逐句墨迹扫描（54 句中点×16 段）**16/16 段通过**（正文空帧 empty=0、字幕带 y≥930 墨迹 0）。

## 1. 管道内自动返工（计入 token 台账「重试」列）

- **ls-10-01**：字幕带静态门禁（54 句字幕行数／连号）触发就地重生成 codegen（28,019 tok）
- **ls-10-03**：字幕带静态门禁（54 句字幕行数／连号）触发就地重生成 codegen（30,516 tok）
- **ls-11-01**：字幕带静态门禁（54 句字幕行数／连号）触发就地重生成 codegen（32,494 tok）
- **ls-12-01**：字幕带静态门禁（54 句字幕行数／连号）触发就地重生成 codegen（40,681 tok）

合计：字幕带静态门禁重生成 **4 段**（131,710 tok：ls-10-01／ls-10-03／ls-11-01／ls-12-01）；管道内 `probe_repair` **0 tok**；`repair` 阶段 **0 次**（0 tok）。

说明：B4 的 16 段在最终渲染前被「运行时文字探针」拦下 **6 段**，全部由人工定位改码（0 token）、复探至 `bad=0 errs=0` 后再进 final；管道没有产生 `probe_repair` 记录，所以重试列只体现字幕带门禁那 4 段。

## 2. 渲染前文字探针拦下的 6 段（人工改码，0 token）

探针 `景观设计基础/_ls_b1_textprobe.mjs` 逐帧 `renderFrame(t)` 并拦截 `fillText/strokeText`；报运行错（异常）或抓到占位串即 rc≠0，`_ls_b4_run.py` 在 final 阶段**开渲前**直接判 FAIL。抛错栈用 `景观设计基础/_ls_b4_stack.mjs`（`e.stack` 带 html 行号）定位。

| 段 | 探针报错（帧） | 根因 | 改法 | 复探 |
|---|---|---|---|---|
| ls-10-03 | `ReferenceError: g is not defined`（frame 68） | `drawMatrix` 里把 `gx - 12` 写成 `g - 12`；列标又在 `r` 循环外引用了越界变量 `c` | 改 `gx - 12`；列标另起 `for (let c = 0; c < 7; c++)` | 202 帧 bad=0 |
| ls-11-03 | `ReferenceError: family is not defined`（frame 66） | `wrap()` 函数体用 `${family}` 插值，签名却没这个参数 | 签名补 `family = FONT` | 199 帧 bad=0 |
| ls-11-04 | `ReferenceError: x is not defined`（frame 5） | 局部 `strikeOne = (x2, y, w)` 遮蔽外层 `x2`，体内却引用 `x` | 改 `(sx, y, w)`，体内两处 `x` 改 `sx` | 199 帧 bad=0 |
| ls-12-02 | `TypeError: sceneFns[idx] is not a function`（frame 195） | codegen 把 54 句写成 53 拍（句 35／36 并屏、对证图单独占一拍、句 7 与句 9 无画面）→ 末句 `idx=53` 越界 | `titles`／`sceneFns` 各重排成 54 条：新增 `drawSceneParkIn`（句 7）、`drawS11`（句 11 两屏各半场）、`drawScene34` 复用给句 35／36 | 201 帧 bad=0 |
| ls-12-04 | `ReferenceError: y1 is not defined`（frame 73） | `dimension()` 纵向分支用 `y1/y2`，签名却是 `(x1, x2, y, label, color, vertical)`，调用处 `dimension(gx+45, gx+45, 452, …)` 又按别的口径传 | 纵向分支统一为 `dimension(x, yTop, yBottom, …)` 并改两处调用；重复的「110 mm」改文字标注 | 203 帧 bad=0 |
| ls-12-06 | `TypeError: Cannot read properties of undefined (reading 'EMBEDDED_ASSETS')`（frame 0） | `window.P103.EMBEDDED_ASSETS` 在 `window.P103` 定义（脚本末尾）之前读取；随后又暴露 `ReferenceError: i is not defined`（`[1,2,3].map(i=>…)` 的 `i` 被拿到循环外用）与 `ReferenceError: y is not defined`（纸面小卡 `y+508`／`y+538`） | 改 `(window.P103 || {}).EMBEDDED_ASSETS`；三张纸改错峰 `reveal`；两处 `y+…` 改绝对坐标 | 205 帧 bad=0 |

补充：`_lsb4_preprobe12.ps1` 在 final 还在渲前一批时，先把 ls-12-01—12-06 探了一遍，提前拿到 12-02／12-04／12-06 三条报错，使第二波渲染没有空跑一整轮。

## 3. 人工墨迹复核与定点重渲

逐句墨迹扫描 `景观设计基础/_ls_b4_scan.py`：单 Chrome 会话抓 54 句中点帧，正文取 `crop(0,120,1920,840)→480×180`（<1.2% 判空），字幕带取 `crop(0,930,1920,1080)`（>0.8% 判压字幕）。

- 扫描终态：**16/16 段 `empty=[] bottom=[]`**（16 段 ×54 句 = 864 帧）。
- 探针拦下的 6 段改码后未做任何重渲浪费：改码 → 复探 `bad=0 errs=0` → 才进 final；其余 10 段一次渲成。
- 逐句扫描发现的问题镜头与定点重渲记录见下方补记：

补记（final 后三道体检发现并修掉的 3 段缺陷）：16 段中 13 段一次通过；3 段各有一处 codegen 缺陷，均已修码 → 复探 → 定点重渲。
体检口径：`_lsb4_body_ink.txt`（正文 crop 空帧）、`_lsb4_bottom_ink.txt`（y≥930 墨迹）、`_lsb4_scan_final.txt`（54 句中点），外加新增的**文案↔口播对齐**体检 `_ls_b4_textalign.py`。

### 3.1 ls-12-01：死分支吞掉整句（句 48 空白）

- **现象**：句 48（t≈261.0）正文取样只有 0.76%（阈值 1.2%）→ 判 empty，画面上只剩页眉与进度条。
- **根因**：`drawScene5(t)` 里留了一句占位常量和空分支：

  ```js
  const NARR_STATIONS_UNDEFINED = Infinity;
  ...
  } else if (t < NARR_STATIONS_UNDEFINED) {
    // This branch is intentionally unreachable; the active corrected-plan branch follows.
  } else { … 修正版分支 … }
  ```

  `t < Infinity` 恒真，"删掉环线以后"的修正版分支**永远走不到**，句 48（以及句 47 的修正版平面）被空分支吃掉。
- **改法**：删掉该常量与空 `else if`；边界同步纠正为 `if (t < NARR_STARTS[46])`（句 47 讲"后来删掉环线，只留一块四平方米的平台"，就该出修正版平面）＋ `else if (t < NARR_STARTS[48])`（句 49 起换"第一笔账速查＋六行台账"，避免两套面板叠画）；句 48 起才叠"类型错了，越做越挤"与 clutter 标签。
- **复验**：`_ls_b4_textalign.py` 句 47/48 抓到"删掉环线以后／修正版／4 ㎡ 平台／一株小乔木／留白／院子才站得住／类型错了，越做越挤"；`_ls_b4_scan.py` 54/54 OK；重渲后探针 `bad=0 errs=0 frames=201`。

### 3.2 ls-12-03：整段 1-based 编号错位 ＋ `rr()` 半径不夹紧

**（a）场景整体晚一句（句 20、句 31 空白，句 42 错拿"先留白，再放东西"）**

- **现象**：墨迹扫描只报句 20 空白（0.00%）；但把画布文案逐句抓出来对齐，发现 12 个场景**整体晚一句**：句 21 出"住区三小"、句 22 出"家门口的一段生活"……句 43 出"先留白，再放东西"（本是句 50 的词）。
- **根因**：`renderFrame` 用 0-based `idx` 分派，但 `drawSection1/ownershipCard/sunWind/separation/alignment/maintenance/section2/section3/gardenScene/gardenQuestions/drawWrong/drawPositive/section5/section6` 的条件全按 **1-based 句号**写（`i===8` 想指第 8 句）；只有 `drawSection1` 里 `i===1…5` 是 0-based 写对的，所以前 5 句没错，从第 7 句起全歪。
- **改法**：47 处条件字面量统一 -1（`i===8||i===9`→`7||8` … `i===53`→`52`），三处边界同步：`if(i<=40)`→`i<=39`、`const k=i-28`→`i-27`、证据位守卫 `idx===43||idx===44`→`42||43`（＝对证位第 43—44 句）。
- **复验**：`_ls_b4_textalign.py` 逐句落位（句 19"住区不是小公园"、句 20"住区三小"、句 31"归属 = 参与"、句 41/42"庭院三问＋最怕只能看不能坐"、句 43/44"图 12-4＋谁维护/谁天天看"、句 50"先留白，再放东西"）；`delta` 剖面由 `+1` 峰值回到 `0` 峰值（0.512）；`_ls_b4_scan.py` 54/54 OK。

**（b）巨型薄荷色块盖住主体并溢到底栏（句 22 bottom 12.82%）**

- **现象**：句 22（t≈116.8）底部 150 px 墨迹 12.82%，且 body 27.80%（同类句 3—5 倍）。
- **根因**：`pill()` 调 `rr(x,y,w,h,999,fill)` 想画胶囊，但 `rr()` 不夹紧半径；`r=999` 时二次曲线控制点飞出画面，`quadraticCurveTo(x+w,y,x+w,y+999)` 拉出一块贯穿上下的色块，压住标题与主体。
- **改法**：`rr()` 首行加 `r=Math.min(r,w/2,h/2);`（一处改动同时修好全段 pill 与 `drawFigLabel`）。
- **复验**：同帧 `body 27.80%→5.08%`、`bottom 12.82%→0.00%`；文案恢复可读（"下楼能坐 十分钟 周慧兰"）。

### 3.3 ls-12-06：左缘竖带贯穿全高（全片 bottom 恒 1.04%）

- **现象**：`bottom_ink` 54 句全部 1.04%，与内容无关。
- **根因**：`drawBackground()` 的 `ctx.fillRect(0,0,18,H)` 是左侧书脊（18 px 青绿竖带），一路画到 y=1080，落进底部安全区（y≥930）。
- **改法**：改成 0—900 的垂直线性渐变（0.88 起淡出到全透明），保留书脊观感、不侵底栏。
- **复验**：`_ls_b4_scan.py` 54 句 `bottom=[]`（0.00%）。

### 3.4 复发原因与新增体检

1. codegen 在"场景数组／`idx` 分派"上反复 0-based 与 1-based 混写（`ls-12-02` 场景数组短于 54 句、`ls-12-03` 整段晚一句）。**墨迹扫描只能抓"空白"，抓不到"串句／晚一句"**——ls-12-03 晚一句的 12 句里只有 1 句恰好空白。
2. 新增**文案↔口播对齐**体检（无需额外接口，Chrome 无头抓 `fillText`）：
   - `景观设计基础/_ls_b4_textdump.mjs`：指定时刻画布全部文案；
   - `景观设计基础/_ls_b4_textalign.py`：逐句中点抓文案，与 `topic-<seg>.md` 54 句做 bigram 匹配，报 `empty`、`off`（每句最佳匹配句号）与 `delta` 位移剖面（`+1` 峰值＝整段晚一句）；
   - `景观设计基础/_ls_b4_branchmap.py`：静态版，不启浏览器，把 `i===N` 分支里的中文文案与 54 句比对，先定位哪条分支写歪。
3. 全 16 段跑 `delta` 剖面：**15 段峰值在 0**，无一例 `+1/+2` 峰值；ls-12-03 修后同为 0 峰值。
4. B4 之后各批建议固定为"final 后三道体检"：`textprobe`（占位字）→ `textalign`（串句／空句）→ `scan`（墨迹 empty/bottom）。

### 3.5 定点重渲记录

- 先把 `runs/<seg>/out/final_<seg>.mp4` 改名为 `prev_final_<seg>.mp4` 触发重渲，再 `_ls_b4_run.py --stage final --workers 3 ls-12-01 ls-12-03 ls-12-06`：渲染前文字探针硬门禁 3/3 通过，**3/3 OK（各 9.5—9.8 min）**。
- 重渲后复跑：`_ls_b4_textprobe_all.py` 三段 `bad=0 errs=0 frames=201/201/205`；`_ls_b4_scan.py` 三段 `OK n=54 empty=[] bottom=[]`；成片 18.3／16.9／15.8 MB。

## 4. 禁语清理（15 词表：含「抓手」「氛围」等）

16 段口播稿与画布可见文字统一过 `_ls_b4_audit.py` 的禁语项（`综上／由此可见／所谓／具有重要意义／高级感／氛围感／氛围／视觉冲击力／考研／入职／毋庸置疑／不言而喻／赋能／闭环／抓手`），B4 十六段终态**全段零命中**（口播稿在 `_ls_check_topic.py` 阶段已清零，画布文字在 `_ls_b4_audit.py` 阶段复检为零）。

## 5. 本批新增／调整的门禁与工具

- **运行时文字探针（前置硬门禁）** `景观设计基础/_ls_b1_textprobe.mjs`：puppeteer 拦截 `fillText/strokeText`，扫 `undefined|NaN|[object|TODO|占位`，按 `--step=1.5` 走完全片时间轴；`_ls_b4_run.py` 在 final 阶段**开渲前**调用，rc≠0 直接 FAIL。本批 16 段复扫 **3,214 帧**，全部 `bad=0 errs=0`。
- **异常栈定位** `景观设计基础/_ls_b4_stack.mjs`：探针只存 `String(e).slice(0,200)`，抓不到栈；本批新增该脚本按 `e.stack` 打出 html 行号，三处 ReferenceError 都是一条栈定位到行。
- **裸标识符体检** `景观设计基础/_ls_b4_gfind.py`：统计某标识符在 `index.html` 里的声明处与引用处，用来复核「变量遮蔽／未声明」类补丁。
- **场景—句号对齐体检** `景观设计基础/_ls_b4_scentext.py`／`_ls_b4_titles.py`／`_ls_b4_alignchk.py`：把每个 `drawSceneN` 的中文文案与 topic 54 句做 bigram 匹配，一眼看出「53 拍对 54 句」这类错位（ls-12-02 即由此定位）。
- **逐句墨迹扫描** `景观设计基础/_ls_b4_scan.py`＋`_ls_b4_scan.mjs`：单 Chrome 会话一次抓完 54 句中点帧，正文 <1.2% 判空、y≥930 >0.8% 判压字幕；本批 16 段 ×54 句 = 864 帧，终态全部 `empty=[] bottom=[]`。
- **文案↔口播对齐体检** `景观设计基础/_ls_b4_textalign.py`＋`_ls_b4_textdump.mjs`（运行时抓 `fillText`，与 54 句 bigram 匹配，报 `empty/off/delta`）＋`_ls_b4_branchmap.py`（静态版）：墨迹扫描只抓得到「空白句」，抓不到「晚一句／串句」；ls-12-03 的 12 句整体晚一句即由该体检定位（见 §3.2）。
- **口播字数窗** 1,460—1,520（写作目标 1,470—1,500）；语速保持默认 `P103_RATE_BASE=0`，时长门禁 280—330 s；本批 TTS 实测 297.21—306.72 s，合计 4,808.97 s。
- **成片字幕带下限口径**：y≥930 为硬禁墨区（字幕底带），正文取样同步排除该带。
