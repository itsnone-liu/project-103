# -*- coding: utf-8 -*-
"""14731 视频线 B1 批产——六处台账同步脚本（在 _xgt_b1_archive.py 校验通过后跑）。每处替换断言唯一命中。"""
import csv
import io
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

t = sub1(t, '◐ **一期进行中（2026-12-20）**：分段方案 v1', '● **B1 批产完成（2026-12-20）**：分段方案 v1', 'MD cell[4] 头')
t = sub1(t, '；**种子成片 1/61＝xgt-3-03 出片**',
         '；**B1 成片 16/61 已出片**（含种子 xgt-3-03；用户令「B1开始，用gpt直连的sol high和gpu渲染」——gpt 直连 sol gpt-6.2-sol high（codex 8080）＋GPU NVENC 批产：'
         '15 段新产 283.3 MB／283.92—300.96 s 全落窗／QA 16/16 硬门全绿／token 752,862；`_xgt_b1_qa.py`）', 'MD cell[4] 中')
t = sub1(t, 'B 期批产（B1—B4）待开', 'B2 批产（ch4—6 十五段）待令', 'MD cell[4] 尾')
t = sub1(t, '◐ 视频线一期已交付（分段方案＋参考库裁决＋种子 1/61）；目标＝B 期批产 60 段：B1 绪论＋ch1—3（16）／B2 ch4—6（15）／B3 ch7—9（15）／B4 ch10—12（15），轻模型通道（glm/luna）开工前定',
         '● 视频线 B1 已交付（16/61：xgt-00 绪论＋ch1—3，含种子）；余 B2—B4＝45 段（B2 ch4—6 15／B3 ch7—9 15／B4 ch10—12 15）待令；通道沿用 gpt 直连 sol（B1 实测均值 47,054 tok/段）', 'MD cell[5]')
t = sub1(t, '＋网盘第三轮 5 件；**B 期批产 60 段待开**。',
         '＋网盘第三轮 5 件；**B1 批产完成（同日晚，用户令「B1开始，用gpt直连的sol high和gpu渲染」）**：xgt-00＋ch1—3 十六段（含种子）——gpt 直连 sol＋NVENC，'
         '283.3 MB／QA 16/16 硬门全绿／token 752,862／网盘第四轮 17 件；B2（ch4—6）待令。', 'MD cell[8]')
t = sub1(t, '● 已归档三轮（2026-12-20）：', '● 已归档四轮（2026-12-20）：', 'MD cell[9] 头')
t = sub1(t, '远端 ls 字节核对 5/5 全对） |',
         '远端 ls 字节核对 5/5 全对）；④B1 批产 17 件≈283.4 MB——final_xgt-00…xgt-3-05.mp4 ×16＋manifest_B1_十六段.json'
         '（`_xgt_b1_archive.py` 单文件直传，远端 ls 字节核验） |', 'MD cell[9] 尾')

CHG_B1 = ('| 2026-12-20 | 专业效果图（14731） | **视频线 B1 批产 16/61（用户令「B1开始，用gpt直连的sol high和gpu渲染」；gpt-6.2-sol 直连＋GPU NVENC）** | '
          '① topic 15 段新写（子代理细分片协议＋重派自愈环，每片 ≤1,500 字符/轮；`_xgt_topic_check.py` 16/16 全绿）→storyboard 0 token→对证图 20 处正名落位；'
          '② TTS 16/16（workers 4，约 11 min）；③ codegen sol high 16/16（workers 4，墙钟约 25 min；字幕带重试 2 段＋repair 1 段均自愈）；'
          '④ final NVENC 16/16（workers 2，约 51 min，无 CPU 回退）；⑤ QA 硬门 5 道 16/16 全绿（283.92—300.96 s／283.3 MB）＋对证位抽帧目检过；'
          '⑥ token 752,862（decide 145,484／codegen 515,935／字幕带重试 51,366／repair 40,077）；'
          '⑦ 网盘第四轮 17 件（16 mp4＋manifest）；记录 `视频课件_B1批产记录-16段.md` |')
t = sub1(t, '| 2026-12-20 | 专业效果图（14731） | **视频线一期立项＋种子成片（用户令「开视频种子」；llmapi astra6.3＋GPU NVENC）** |',
         CHG_B1 + '\n| 2026-12-20 | 专业效果图（14731） | **视频线一期立项＋种子成片（用户令「开视频种子」；llmapi astra6.3＋GPU NVENC）** |', 'MD 变更记录 B1')
p.write_text(t, encoding='utf-8')

# ---------- 2. CSV（重写 14731 行 B1 状态） ----------
p = ROOT / '课程课件完成情况台账_v1.csv'
raw = p.read_text(encoding='utf-8-sig')
eol = '\r\n' if '\r\n' in raw else '\n'
lines = raw.split(eol)
idx = next(i for i, l in enumerate(lines) if l.startswith('专业效果图,'))
old = next(csv.reader(io.StringIO(lines[idx])))
def cell(i): return old[i].strip() if i < len(old) else ''
NEW_ROW = [
    '专业效果图',
    cell(1), cell(2), cell(3),
    '● B1 批产完成（2026-12-20，用户令「B1开始，用gpt直连的sol high和gpu渲染」）：gpt 直连 sol gpt-6.2-sol high＋GPU NVENC——16 段（xgt-00＋ch1—3，含种子）'
    '283.3 MB／283.92—300.96 s／QA 16/16 硬门全绿；token 752,862；网盘第四轮 17 件；B2（ch4—6 十五段）待令',
    '● 视频线 B1 已交付（16/61：绪论＋ch1—3，含种子）；余 B2—B4＝45 段待令；通道沿用 gpt 直连 sol（B1 均值 47,054 tok/段）',
    cell(6), cell(7),
    '视频线 B1 批产（2026-12-20 晚）：topic 15 段新写（细分片协议＋重派自愈环，门禁 16/16）→TTS 16/16→codegen sol 16/16（2 段字幕带重试＋1 段 repair 自愈）'
    '→final NVENC 16/16（无 CPU 回退）→QA 5 硬门 16/16＋对证位抽帧目检；token 752,862；前轮（种子 xgt-3-03 astra6.3＋NVENC token 120,792；线上实践 12 卡 1,048,788）',
    '● 已归档四轮：④B1 批产 17 件≈283.4 MB——/apps/ss2archive/103/专业效果图/视频/（final_xgt-*.mp4 ×16＋manifest_B1_十六段.json，单文件直传，远端 ls 字节核验）',
    cell(10),
    '2026-12-20（视频线 B1 批产 16/61：gpt 直连 sol＋NVENC；QA 16/16；网盘 17 件；token 752,862；交接记录 v1.3.0）',
]
lines[idx] = ','.join('"%s"' % c.replace('"', '""') for c in NEW_ROW)
p.write_text(eol.join(lines), encoding='utf-8-sig')
ok.append('CSV 行重写（' + str(idx + 1) + ' 行）')

# ---------- 3. 交接记录 v1.2.0 → v1.3.0 ----------
p = ROOT / '专业效果图' / '交接记录_专业效果图_v1.md'
t = p.read_text(encoding='utf-8')
t = sub1(t, '# 交接记录：专业效果图（14731）自编教材工程 v1.2.0',
         '# 交接记录：专业效果图（14731）自编教材工程 v1.3.0', '交接 标题')
t = sub1(t, '——见 §2 末九行与 §3.6）；同日 v1.2.0：**视频线一期立项交付**（用户令「开视频种子」——',
         '——见 §2 末九行与 §3.6）；同日 v1.2.0：**视频线一期立项交付**（用户令「开视频种子」——', '交接 头注锚（不动，校验存在）')
t = sub1(t, '见 §2.2 与 §6）',
         '见 §2.2 与 §6）；同日 v1.3.0：**视频线 B1 批产交付**（用户令「B1开始，用gpt直连的sol high和gpu渲染」——gpt 直连 sol＋NVENC，16/61 段 283.3 MB，QA 16/16，token 752,862——见 §2.2 B1 行与 §6）',
         '交接 头注 B1')
t = sub1(t, '| token 台账 | `视频课件_种子v1记录-xgt-3-03.md` §6 | 合计 120,792（decide 15,008／codegen 105,784／TTS 0）|\n',
         '| token 台账 | `视频课件_种子v1记录-xgt-3-03.md` §6 | 合计 120,792（decide 15,008／codegen 105,784／TTS 0）|\n'
         '| **B1 批产（16 段）** | `专业效果图\\视频课件_B1批产记录-16段.md`＋`专业效果图\\{_xgt_b1_spec.json,_xgt_b1_run.py,_xgt_b1_qa.py,_xgt_b1_archive.py}`＋`专业效果图\\manifest_B1_十六段.json` '
         '| 2026-12-20 用户令「B1开始，用gpt直连的sol high和gpu渲染」：xgt-00＋ch1—3 十六段（含种子 SKIP-DONE）——gpt 直连 sol gpt-6.2-sol high（codex 8080）＋GPU h264_nvenc；'
         'topic 15 段新写（子代理细分片协议＋重派自愈环；`_xgt_topic_check.py` 16/16）→TTS 16/16→codegen 16/16（字幕带重试 2＋repair 1 自愈）→final 16/16 无 CPU 回退；'
         'QA 5 硬门 16/16（283.92—300.96 s／283.3 MB）＋对证位抽帧目检过；token 752,862；网盘第四轮 17 件（`/apps/ss2archive/103/专业效果图/视频/`） |\n',
         '交接 §2.2 B1 行')
t = sub1(t, '- **视频课件线 B 期批产（60 段）**：一期已交付（分段方案 v1＋参考库裁决＋`xgt.profile.yaml`＋种子 xgt-3-03 成片，见 §2.2）；B1—B4 待用户令开工，轻模型通道（glm/luna）开工前定',
         '- **视频课件线 B 期批产**：B1 已交付（16/61：xgt-00＋ch1—3，gpt 直连 sol＋NVENC，QA 16/16，token 752,862，网盘 17 件，见 §2.2）；B2—B4（45 段）待用户令开工，通道沿用 gpt 直连 sol',
         '交接 §4')
t = sub1(t, '下一步＝B1 批产（xgt-00＋ch1—3 十六段）；开工前定轻模型通道（B 期量大换 glm/luna 降 token）。',
         'B1 已交付（2026-12-20 同日：16/61 段 283.3 MB，gpt 直连 sol＋NVENC，QA 16/16，token 752,862，网盘第四轮 17 件）；下一步＝B2（ch4—6 十五段）待令，通道沿用 gpt 直连 sol（B1 实测均值 47,054 tok/段，低于种子 astra 单段）。',
         '交接 §6')
p.write_text(t, encoding='utf-8')

# ---------- 4. _batch_state.md ----------
p = ROOT / '专业效果图' / '_batch_state.md'
t = p.read_text(encoding='utf-8')
EVENT = ('\n- 2026-12-20 视频线 B1 批产 16/61（用户令「B1开始，用gpt直连的sol high和gpu渲染」）：'
         'topic 15 段新写——子代理细分片协议（每轮一个工具调用/每片 ≤1,500 字符/调用间零说明）＋重派自愈环（每段 ≤3 次、第 0 步幂等门禁直返、断点续片），'
         '`_xgt_topic_check.py` 16/16 全绿；storyboard 0 token→对证图 20 处正名落位→TTS 16/16（约 11 min）→codegen sol high 16/16（约 25 min；'
         'xgt-1-05/2-01 字幕带重试、xgt-2-04 repair 均自愈）→final NVENC 16/16（约 51 min，无 CPU 回退）→'
         '`_xgt_b1_qa.py` 5 硬门 16/16（283.92—300.96 s／283.3 MB）＋对证位抽帧目检过（图 2-6/2-7 双窗＋1.8 倍观察窗＋角标）；'
         'token 752,862；网盘第四轮 17 件（16 mp4＋manifest，远端 ls 字节核验）；记录 `视频课件_B1批产记录-16段.md`。')
if not t.endswith('\n'):
    t += '\n'
t += EVENT
p.write_text(t, encoding='utf-8')
ok.append('batch_state 事件账')

# ---------- 5. _labs/status_events.json ----------
p = ROOT / '_labs' / 'status_events.json'
ev = json.loads(p.read_text(encoding='utf-8'))
ev.append({"time": "2026-12-20",
           "event": "专业效果图（14731）视频线 B1 批产 16/61（用户令「B1开始，用gpt直连的sol high和gpu渲染」）：gpt 直连 sol gpt-6.2-sol high＋GPU NVENC；"
                    "topic 15 段（细分片协议＋重派自愈环）→TTS→codegen→final 全 16/16；QA 5 硬门 16/16（283.3 MB／283.92—300.96 s）＋对证位抽帧目检；"
                    "token 752,862；网盘第四轮 17 件；记录 视频课件_B1批产记录-16段.md"})
p.write_text(json.dumps(ev, ensure_ascii=False, indent=1), encoding='utf-8')
ok.append('status_events len %d' % len(ev))

# ---------- 6. 文件存储与网盘归档台账_v1.md ----------
p = ROOT / '文件存储与网盘归档台账_v1.md'
t = p.read_text(encoding='utf-8')
INC = ('> **2026-12-20 增量（专业效果图视频线 B1 批产归档，第四轮）**：`103/专业效果图/视频/` 17 件/≈283.4 MB——'
       'final_xgt-00…xgt-3-05.mp4 ×16（共 283,302,7xx B 量级，详见 manifest sha256/dur/bytes）＋`manifest_B1_十六段.json`；'
       '`_xgt_b1_archive.py` 单文件直传（禁 tar）；REMOTE_CHECK：ls 逐件字节核对；token 752,862。\n')
t = sub1(t, '> **2026-12-20 增量（专业效果图视频线种子归档，第三轮）**',
         INC + '> **2026-12-20 增量（专业效果图视频线种子归档，第三轮）**', '归档 头注')
t = sub1(t, '> 最近更新：2026-12-20（专业效果图视频线种子归档 5 件',
         '> 最近更新：2026-12-20（专业效果图视频线 B1 批产归档 17 件≈283.4 MB：final mp4 ×16＋manifest_B1_十六段.json，REMOTE_CHECK 17/17；token 752,862；前三轮见下）\n'
         '> 附上一轮：2026-12-20（专业效果图视频线种子归档 5 件', '归档 最近更新')
TBL_ROW = ('| 专业效果图·视频 B1 批产 | `103/专业效果图/视频/` | 17 | 283.4 MB | 视频线 B1 批产归档（2026-12-20）：'
           'final_xgt-00…xgt-3-05.mp4 ×16（1080p24 NVENC，283.3 MB／4,714.13 s）＋manifest_B1_十六段.json（sha256/token 台账） |')
t = sub1(t, '| 专业效果图·视频（种子） |', TBL_ROW + '\n| 专业效果图·视频（种子） |', '归档 §2 表行')
p.write_text(t, encoding='utf-8')

print('全部命中: %d 处' % len(ok))
for k in ok:
    print(' ✓', k)
