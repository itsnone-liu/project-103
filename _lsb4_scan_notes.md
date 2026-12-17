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
