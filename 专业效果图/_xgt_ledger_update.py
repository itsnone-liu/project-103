# -*- coding: utf-8 -*-
"""14731 视频线一期（种子 xgt-3-03）——六处台账同步脚本。每处替换断言唯一命中。"""
import json
from pathlib import Path

ROOT = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
ok = []


def sub1(text, old, new, tag):
    n = text.count(old)
    assert n == 1, f'[{tag}] 命中 {n} 次（应为 1）'
    ok.append(tag)
    return text.replace(old, new)


# ---------- 1. 课程课件完成情况台账_v1.md ----------
p = ROOT / '课程课件完成情况台账_v1.md'
t = p.read_text(encoding='utf-8')

NEW4 = ('◐ **一期进行中（2026-12-20）**：分段方案 v1（61 段＝xgt-00 绪论＋12 章×5，R 系八型，批产 B1—B4）'
        '＋参考库裁决（entries 35 条已覆盖三类所需，不新增）＋`profiles/xgt.profile.yaml`（A\'\'—L\'\' 视觉纪律＋说话风格 v2）；'
        '**种子成片 1/61＝xgt-3-03 出片**（《七步起稿：把房间立起来——主视点账》，3.3＋算给你看·主视点账，R3 分步画法＋R2 参数账，'
        'llmapi 直连 astra6.3＋NVENC 硬编码）：54 句 1,469 字／**298.62 s**／1080p24／16.20 MB／字幕 54 句／'
        'QA 全绿（ffprobe `h264_nvenc`，seed_qa 5/5 硬门＋冻结读法 6/6）＋对证位 fig-03-03/04 抽帧目检过（完整原图＋×1.8 放大窗）；'
        'token 120,792；记录 `视频课件_种子v1记录-xgt-3-03.md`；B 期批产（B1—B4）待开')
NEW5 = ('◐ 视频线一期已交付（分段方案＋参考库裁决＋种子 1/61）；目标＝B 期批产 60 段：'
        'B1 绪论＋ch1—3（16）／B2 ch4—6（15）／B3 ch7—9（15）／B4 ch10—12（15），轻模型通道（glm/luna）开工前定')
t = sub1(t, '| ○ 本轮不做 |', '| ' + NEW4 + ' |', 'MD cell[4]')
t = sub1(t, '| — 待定（本轮范围＝读本＋教师手册） |', '| ' + NEW5 + ' |', 'MD cell[5]')

t = sub1(t, '**读本＋手册＋配图＋线上实践＋考务件＋配图版 DOCX 收官（除视频线外全齐）**（2026-12-20）：',
         '**视频线一期立项交付（2026-12-20 晚，用户令「开视频种子」）＋前轮考务收官**：'
         '视频——分段方案 v1（61 段，R 系八型）＋参考库裁决＋xgt.profile.yaml＋种子 xgt-3-03 成片'
         '（astra_llmapi astra6.3＋NVENC：298.62 s／54 句 1,469 字／16.20 MB，QA 5 硬门＋对证抽帧目检，token 120,792）'
         '＋网盘第三轮 5 件；**B 期批产 60 段待开**。前轮（读本＋手册＋配图＋线上实践＋考务件＋配图版 DOCX 收官）：', 'MD cell[8] 头')
t = sub1(t, '；**仅视频课件线未做**（用户口径排除，14733 批产工具可复用）；',
         '；视频线一期 2026-12-20 晚已立项（14733 批产骨架整套复用＋llm.py 流式修档）；', 'MD cell[8] 尾')
t = sub1(t, '● 已归档两轮（2026-12-20）：', '● 已归档三轮（2026-12-20）：', 'MD cell[9] 头')
t = sub1(t, '（manifest 含 SHA256） |',
         '（manifest 含 SHA256）；③视频种子 5 件≈16.4 MB——`/apps/ss2archive/103/专业效果图/视频/`'
         '（final_xgt-3-03.mp4 16,201,005 B＋ass＋seed_qa.json＋qa_sheet.jpg＋种子记录，远端 ls 字节核对 5/5 全对） |', 'MD cell[9] 尾')

CHG = ('| 2026-12-20 | 专业效果图（14731） | **视频线一期立项＋种子成片（用户令「开视频种子」；llmapi astra6.3＋GPU NVENC）** | '
       '① 分段方案 v1：61 段（xgt-00 绪论＋12 章×5）×R 系八型，B1—B4 批划分＋门禁；② 参考库裁决：entries 35 条已覆盖（教学视频/交互/风格三组点名），不新增；'
       '③ `profiles/xgt.profile.yaml`（A\'\'—L\'\' 视觉纪律：数字全表落位／绘图桌舞台／色板 103 色值／禁语＋读法冻结）；'
       '④ 种子 xgt-3-03 全链出片——54 句 1,469 字口播（窗过）／TTS 298.64 s／decide＝WEB_2D 工程图纸活板书／codegen 50,173 chars／'
       'render **h264_nvenc** 4 片／QA 5 硬门＋冻结读法 6/6＋对证 fig-03-03/04 抽帧目检过／16.20 MB 成片；'
       '⑤ 修 `pipeline/llm.py`：astra_llmapi 走 SSE 流式保活（非流式长生成撞 2700 s 读超时实测）；'
       '⑥ token 120,792（decide 15,008／codegen 105,784，TTS 0）；网盘第三轮 5 件 REMOTE_CHECK 全对；'
       '记录 `视频课件_种子v1记录-xgt-3-03.md` |')
t = sub1(t, '| 2026-12-20 | 专业效果图（14731） | **线上实践 12 卡收官（lab 线全链）** |',
         CHG + '\n| 2026-12-20 | 专业效果图（14731） | **线上实践 12 卡收官（lab 线全链）** |', 'MD 变更记录')
p.write_text(t, encoding='utf-8')

# ---------- 2. CSV（重写 14731 行：12 列规范引号，修复旧无引号伪列） ----------
p = ROOT / '课程课件完成情况台账_v1.csv'
raw = p.read_text(encoding='utf-8-sig')
eol = '\r\n' if '\r\n' in raw else '\n'
lines = raw.split(eol)
idx = next(i for i, l in enumerate(lines) if l.startswith('专业效果图,'))
row = lines[idx]
# 读旧列（宽容：按 csv 解析一次拿 [0..11]，旧伪列内容并入历史段）
import csv, io
old = next(csv.reader(io.StringIO(row)))
def cell(i): return old[i].strip() if i < len(old) else ''
NEW_ROW = [
    '专业效果图',
    cell(1),
    cell(2),
    cell(3),
    '◐ 一期进行中（2026-12-20）：分段方案 v1（61 段＝xgt-00＋12 章×5，R 系八型，B1—B4 批产）＋种子 xgt-3-03 出片'
    '（llmapi astra6.3＋NVENC）——298.62 s／54 句 1,469 字／16.20 MB；QA 5/5＋对证 fig-03-03/04 抽帧目检；token 120792；B 期批产待开',
    '视频线一期交付（分段＋参考库裁决＋种子 1/61）；B 期批产 60 段待开（B1 16／B2 15／B3 15／B4 15）',
    cell(6),
    cell(7),
    '视频线一期立项＋种子成片（2026-12-20 晚，用户令「开视频种子」）：种子 xgt-3-03《七步起稿：把房间立起来——主视点账》全链——'
    'astra_llmapi astra6.3（llm.py 修 SSE 流式保活后一次过）＋NVENC 硬编码：成片 298.62 s／16.20 MB，QA 5 硬门＋冻结读法 6/6＋对证抽帧目检；'
    'token 120792（decide 15008／codegen 105784）；前轮（考务与配图版 v1.1.0 token 785371；线上实践 12 卡 v1.0.2 token 1048788）',
    '● 已归档三轮：③视频种子 5 件≈16.4 MB——/apps/ss2archive/103/专业效果图/视频/（final_xgt-3-03.mp4 16201005 B＋ass＋seed_qa.json＋qa_sheet.jpg＋种子记录，远端字节核对 5/5）',
    '/apps/ss2archive/103/专业效果图/（线上实践/＋配图96幅/＋装配/＋考务件/＋视频/）',
    '2026-12-20（视频线一期立项＋种子 xgt-3-03 出片：llmapi astra6.3＋NVENC；网盘 5 件；token 120792；交接记录 v1.2.0）',
]
lines[idx] = ','.join('"%s"' % c.replace('"', '""') for c in NEW_ROW)
p.write_text(eol.join(lines), encoding='utf-8-sig')
ok.append('CSV 行重写（' + str(idx + 1) + ' 行）')

# ---------- 3. 交接记录 v1.2.0 ----------
p = ROOT / '专业效果图' / '交接记录_专业效果图_v1.md'
t = p.read_text(encoding='utf-8')
t = sub1(t, '# 交接记录：专业效果图（14731）自编教材工程 v1.1.0',
         '# 交接记录：专业效果图（14731）自编教材工程 v1.2.0', '交接 标题')
t = sub1(t, '——见 §2 末九行与 §3.6）',
         '——见 §2 末九行与 §3.6）；同日 v1.2.0：**视频线一期立项交付**（用户令「开视频种子」——'
         '分段方案 v1 61 段＋参考库裁决＋种子 xgt-3-03 成片 298.62 s／16.20 MB，llmapi astra6.3＋NVENC，token 120,792——见 §2.2 与 §6）',
         '交接 头注')
t = sub1(t, '**视频课件线仍未做**（需用户新指令）。',
         '**视频线一期已于 2026-12-20 晚开**（用户令「开视频种子」：分段方案＋参考库＋种子成片已交付；B 期批产待令）。',
         '交接 范围口径')
VIDEO_ROW = ('| **视频课件线（一期）** | `专业效果图\视频课件_分段方案-v1.md`＋`视频课件_种子v1记录-xgt-3-03.md`＋`profiles/xgt.profile.yaml` '
             '| 分段方案 v1（61 段 R 系八型，B1—B4 批划分）＋种子成片 xgt-3-03（298.62 s／16.20 MB／QA 5/5，astra_llmapi astra6.3＋NVENC）；'
             '网盘第三轮 5 件；token 120,792 |')
t = sub1(t, '| **考务与配图精修产线脚本** |', VIDEO_ROW + '\n| **考务与配图精修产线脚本** |', '交接 §2 表行')
SEC22 = ('### 2.2 视频课件线（2026-12-20 一期立项交付）\n\n'
         '| 件 | 位置 | 细节 |\n|---|---|---|\n'
         '| 分段方案 v1 | `专业效果图\视频课件_分段方案-v1.md` | 61 段＝xgt-00 绪论＋12 章×5；R 系八型（概念对比/参数账/分步画法/质感笔触/光影演绎/对证/全流程串演/判据自检）；B1—B4 批划分＋门禁；§七参考库裁决（entries 35 条覆盖，不新增） |\n'
         '| 视觉纪律 profile | `profiles/xgt.profile.yaml` | A\'\'—L\'\'：数字全表落位／动作必须看得见／案例一致性红线按章生长／师徒在场／字幕带清场 y≥930／媒介中立／术语锁定＋坑字首译／色板＝103 色值含暖黄 #C99446／narration 50—54 句 280—330 s＋读法精确条款 |\n'
         '| 种子 topic＋spec | `runs/xgt-3-03/topic-xgt-3-03.md`＋`专业效果图\_xgt_seed_spec.json` | 54 句 1,469 字（窗 1,440—1,470，`_xgt_topic_check.py` 全绿）；figures fig-03-03/04；40 锚点 |\n'
         '| 种子成片 | `runs/xgt-3-03/out/final_xgt-3-03.mp4` | 298.62 s／1080p24／16,201,005 B；h264_nvenc 硬编码；54 句字幕烧录（ass 单层）；QA `专业效果图\_xgt_seed_qa.py` 5 硬门＋冻结读法 6/6＋对证位抽帧目检过 |\n'
         '| 产线脚本 | `专业效果图\_xgt_{build_sb,seed_assets,seed_run,seed_qa,seed_archive}.py` | 断点续跑（tts/audio·codegen/.done·final mp4）；MODEL=astra_llmapi、PROFILE=xgt.profile.yaml |\n'
         '| token 台账 | `视频课件_种子v1记录-xgt-3-03.md` §6 | 合计 120,792（decide 15,008／codegen 105,784／TTS 0）|\n')
t = sub1(t, '\n## 3. 产线与复现（cwd＝`专业效果图\\`）', '\n' + SEC22 + '\n## 3. 产线与复现（cwd＝`专业效果图\\`）', '交接 §2.2 插入')
t = sub1(t, '- **视频课件线**：未做（本轮用户指令「完成除了视频线的其他部分」明确排除；14733 的 61 段方案／`zt.profile.yaml`／`_zt_*` 批产工具可整套复用）',
         '- **视频课件线 B 期批产（60 段）**：一期已交付（分段方案 v1＋参考库裁决＋`xgt.profile.yaml`＋种子 xgt-3-03 成片，见 §2.2）；B1—B4 待用户令开工，轻模型通道（glm/luna）开工前定',
         '交接 §4')
t = sub1(t, '4. **（另行确认）视频课件线**：14733 的 61 段方案／`zt.profile.yaml`／`_zt_*` 批产工具可整套复用；需用户新指令立项。',
         '4. **（已开 2026-12-20）视频课件线**：一期交付（分段方案 v1 61 段＋参考库裁决＋种子 xgt-3-03 成片，astra_llmapi＋NVENC，token 120,792，网盘 5 件）；'
         '下一步＝B1 批产（xgt-00＋ch1—3 十六段）；开工前定轻模型通道（B 期量大换 glm/luna 降 token）。',
         '交接 §6')
p.write_text(t, encoding='utf-8')

# ---------- 4. _batch_state.md ----------
p = ROOT / '专业效果图' / '_batch_state.md'
t = p.read_text(encoding='utf-8')
t = sub1(t, '视频线未做（用户口径）。',
         '**视频线一期立项交付（2026-12-20 晚）**：分段方案 v1 61 段＋种子 xgt-3-03 成片（astra_llmapi＋NVENC，298.62 s／16.20 MB，QA 5/5，token 120,792，网盘 5 件）；B 期批产待令。',
         'batch 头注')
EVENT = ('\n- 2026-12-20 视频线一期立项＋种子成片（用户令「开视频种子」）：分段方案 v1（61 段＝xgt-00＋12 章×5，R 系八型，B1—B4 批划分）'
         '＋参考库裁决（entries 35 条覆盖不新增）＋xgt.profile.yaml；种子 xgt-3-03《七步起稿：把房间立起来——主视点账》全链——'
         'topic 54 句 1,469 字手写（0 token）→storyboard 0→TTS 298.64 s（54 wav）→decide 两步 WEB_2D「工程图纸上的活板书」→'
         'codegen 50,173 chars（修 pipeline/llm.py：astra_llmapi 走 SSE 流式保活，非流式长生成撞 2700 s 读超时实测）→'
         'render h264_nvenc 4 片→QA 5 硬门＋冻结读法 6/6＋对证 fig-03-03/04 抽帧目检过→成片 16.20 MB；'
         'token 120,792（decide 15,008／codegen 105,784）；网盘第三轮 5 件 REMOTE_CHECK 全对；'
         '台账 MD/CSV 同行更新＋归档台账＋交接记录 v1.2.0。')
if not t.endswith('\n'):
    t += '\n'
t += EVENT
p.write_text(t, encoding='utf-8')
ok.append('batch_state 事件账')

# ---------- 5. _labs/status_events.json ----------
p = ROOT / '_labs' / 'status_events.json'
ev = json.loads(p.read_text(encoding='utf-8'))
ev.append({"time": "2026-12-20",
           "event": "专业效果图（14731）视频线一期立项＋种子成片：分段方案 v1（61 段 R 系八型）＋参考库裁决（不新增）＋xgt.profile.yaml；"
                    "种子 xgt-3-03 全链（llmapi astra6.3 SSE 流式＋NVENC 硬编码）298.62 s／16.20 MB，QA 5 硬门＋冻结读法 6/6＋对证 fig-03-03/04 抽帧目检过；"
                    "token 120,792；网盘第三轮 5 件 REMOTE_CHECK 全对；修 pipeline/llm.py astra_llmapi 流式保活"})
p.write_text(json.dumps(ev, ensure_ascii=False, indent=1), encoding='utf-8')
ok.append('status_events len %d' % len(ev))

# ---------- 6. 文件存储与网盘归档台账_v1.md ----------
p = ROOT / '文件存储与网盘归档台账_v1.md'
t = p.read_text(encoding='utf-8')
INC = ('> **2026-12-20 增量（专业效果图视频线种子归档，第三轮）**：`103/专业效果图/视频/` 5 件/≈16.4 MB——'
       'final_xgt-3-03.mp4（16,201,005 B）＋final_xgt-3-03.ass（7,620 B）＋seed_qa.json＋qa_sheet.jpg＋种子v1记录（6,967 B），'
       '`_xgt_seed_archive.py` 单文件直传；REMOTE_CHECK：ls 逐件字节核对 **5/5 全对**；token 120,792。\n')
t = sub1(t, '> **2026-12-20 增量（专业效果图考务件与配图版归档，第二轮）**',
         INC + '> **2026-12-20 增量（专业效果图考务件与配图版归档，第二轮）**', '归档 头注')
t = sub1(t, '> 最近更新：2026-12-20（专业效果图考务件与配图版归档 11 件≈21.0 MB：配图 tar 195 件＋装配 DOCX v1.1/v1.0＋考务件 6 件＋manifest，REMOTE',
         '> 最近更新：2026-12-20（专业效果图视频线种子归档 5 件≈16.4 MB：成片 mp4＋ass＋seed_qa.json＋qa_sheet.jpg＋记录，'
         'REMOTE_CHECK 5/5；token 120,792；前两轮见上）\n> 附上一轮：2026-12-20（专业效果图考务件与配图版归档 11 件≈21.0 MB：配图 tar 195 件＋装配 DOCX v1.1/v1.0＋考务件 6 件＋manifest，REMOTE',
         '归档 最近更新')
TBL_ROW = ('| 专业效果图·视频（种子） | `103/专业效果图/视频/` | 5 | 16.4 MB | 视频线一期种子归档（2026-12-20）：'
           'final_xgt-3-03.mp4 16,201,005 B（298.62 s·54 句·NVENC）＋final_xgt-3-03.ass＋seed_qa.json＋qa_sheet.jpg＋种子v1记录 |')
t = sub1(t, '| 批量包（历史行，目录已两次迁移） |', TBL_ROW + '\n| 批量包（历史行，目录已两次迁移） |', '归档 §2 表行')
p.write_text(t, encoding='utf-8')

print('全部命中: %d 处' % len(ok))
for k in ok:
    print(' ✓', k)
