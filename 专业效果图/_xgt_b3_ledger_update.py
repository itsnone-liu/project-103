# -*- coding: utf-8 -*-
"""14731 视频线 B3 批产——六处台账同步脚本（_xgt_b3_archive.py 校验通过后跑）。每处 sub1 断言唯一命中。"""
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

t = sub1(t, '● **B1＋B2 批产完成（2026-12-20/21）**：', '● **B1＋B2＋B3 批产完成（2026-12-20—21）**：', 'MD cell[4] 头')
t = sub1(t, '**B1＋B2 成片 31/61 已出片**',
         '**B1—B3 成片 46/61 已出片**（B3 于 2026-12-21 晚，用户令「继续B3」：ch7—9 十五段，244.8 MB／287.33—304.79 s／QA 15/15 硬门全绿／token 551,439；`_xgt_b3_qa.py`）', 'MD cell[4] 出片句')
t = sub1(t, '；B3 批产（ch7—9 十五段）待令', '；B4 批产（ch10—12 十五段，收官批）待令', 'MD cell[4] 尾')
t = sub1(t, '● 视频线 B1＋B2 已交付（31/61：绪论＋ch1—6）；余 B3—B4＝30 段（B3 ch7—9 15／B4 ch10—12 15）待令；通道沿用 gpt 直连 sol（B2 均值 40,725 tok/段，批产递降）',
         '● 视频线 B1—B3 已交付（46/61：绪论＋ch1—9）；余 B4＝15 段（ch10—12）待令；通道沿用 gpt 直连 sol（B3 均值 36,763 tok/段，批产递降）', 'MD cell[5]')
t = sub1(t, '网盘第五轮 16 件；B3（ch7—9）待令。',
         '网盘第五轮 16 件；**B3 批产完成（2026-12-21 晚，用户令「继续B3」）**：ch7—9 十五段——gpt 直连 sol＋NVENC，244.8 MB／QA 15/15／token 551,439／网盘第六轮 16 件（topic 首派瞬态全灭→探针＋r2 重派＋门禁复扫自愈；final 零 repair）；B4（ch10—12）待令。', 'MD cell[8]')
t = sub1(t, '● 已归档五轮（2026-12-21）：', '● 已归档六轮（2026-12-21）：', 'MD cell[9] 头')
t = sub1(t, '（`_xgt_b2_archive.py` 单文件直传，远端 ls 字节核验） |',
         '（`_xgt_b2_archive.py` 单文件直传，远端 ls 字节核验）；⑥B3 批产 16 件≈245.0 MB——final_xgt-7-01…9-05.mp4 ×15＋manifest_B3_十五段.json'
         '（`_xgt_b3_archive.py` 单文件直传，远端 ls 字节核验） |', 'MD cell[9] 尾')

CHG_B3 = ('| 2026-12-21 | 专业效果图（14731） | **视频线 B3 批产 46/61（用户令「继续B3」；gpt-6.2-sol 直连＋GPU NVENC）** | '
          '① topic 首派遭瞬态全灭（workflow 45 子代理全 null、13 段零落盘）→最小探针验证子代理工具链三成→r2 原样重派（幂等第 0 步＋占位续写）14 段回执全绿；'
          'xgt-9-03 假阴性（盘上 54 句全好、回执 null）由门禁复扫救回，`_xgt_topic_check.py` 15/15；'
          '② storyboard 0 token→对证图 20 处正名落位；③ TTS 按限额纪律先单段探针（无 1308）再批 15/15（约 10 min）；'
          '④ codegen sol 15/15（约 29 min；7-02 字幕带门禁就地重生成自愈）；⑤ final NVENC 15/15（约 44 min，零 repair）；'
          '⑥ QA 5 硬门 15/15（287.33—304.79 s／244.8 MB）＋对证位抽帧目检过（图 7-3 三段账窗＋图 9-7 F类笔触窗）；'
          '⑦ token 551,439（decide 129,404／codegen 396,838／字幕带重试 25,197；均值 36,763/段较 B2 再降 10%）；'
          '⑧ 网盘第六轮 16 件（15 mp4＋manifest）；记录 `视频课件_B3批产记录-15段.md` |')
t = sub1(t, '| 2026-12-21 | 专业效果图（14731） | **视频线 B2 批产 31/61（用户令「继续B2」；gpt-6.2-sol 直连＋GPU NVENC）** |',
         CHG_B3 + '\n| 2026-12-21 | 专业效果图（14731） | **视频线 B2 批产 31/61（用户令「继续B2」；gpt-6.2-sol 直连＋GPU NVENC）** |', 'MD 变更记录 B3')
p.write_text(t, encoding='utf-8')

# ---------- 2. CSV（重写 14731 行 B3 状态） ----------
p = ROOT / '课程课件完成情况台账_v1.csv'
raw = p.read_text(encoding='utf-8-sig')
eol = '\r\n' if '\r\n' in raw else '\n'
lines = raw.split(eol)
idx = next(i for i, l in enumerate(lines) if '专业效果图' in l[:12])
old = next(csv.reader(io.StringIO(lines[idx])))
def cell(i): return old[i].strip() if i < len(old) else ''
NEW_ROW = [
    '专业效果图',
    cell(1), cell(2), cell(3),
    '● B1—B3 批产完成（2026-12-20—21）：gpt 直连 sol gpt-6.2-sol high＋GPU NVENC——B1 16 段（绪论＋ch1—3，含种子）283.3 MB／QA 16/16／token 752,862；'
    'B2 15 段（ch4—6）240.8 MB／QA 15/15／token 610,882；B3 15 段（ch7—9）244.8 MB／287.33—304.79 s／QA 15/15／token 551,439；'
    '网盘第四轮 17 件＋第五轮 16 件＋第六轮 16 件；B4（ch10—12 十五段，收官批）待令',
    '● 视频线 B1—B3 已交付（46/61：绪论＋ch1—9）；余 B4＝15 段待令；通道沿用 gpt 直连 sol（B3 均值 36,763 tok/段，批产递降）',
    cell(6), cell(7),
    '视频线 B3 批产（2026-12-21 晚）：topic 首派瞬态全灭→探针＋r2 重派自愈（9-03 假阴性由门禁复扫救回）；TTS 探针＋批 15/15→codegen 15/15（字幕带门禁重试自愈）'
    '→final NVENC 15/15（零 repair）→QA 5 硬门 15/15＋对证位抽帧目检；token 551,439；前轮（B1 752,862；B2 610,882；种子 120,792）',
    '● 已归档六轮：⑥B3 批产 16 件≈245.0 MB——/apps/ss2archive/103/专业效果图/视频/（final_xgt-7-01…9-05.mp4 ×15＋manifest_B3_十五段.json，单文件直传，远端 ls 字节核验）',
    cell(10),
    '2026-12-21（视频线 B3 批产 46/61：gpt 直连 sol＋NVENC；QA 15/15；网盘 16 件；token 551,439；交接记录 v1.5.0）',
]
lines[idx] = ','.join('"%s"' % c.replace('"', '""') for c in NEW_ROW)
p.write_text(eol.join(lines), encoding='utf-8-sig')
ok.append('CSV 行重写（' + str(idx + 1) + ' 行）')

# ---------- 3. 交接记录 v1.4.0 → v1.5.0 ----------
p = ROOT / '专业效果图' / '交接记录_专业效果图_v1.md'
t = p.read_text(encoding='utf-8')
t = sub1(t, '# 交接记录：专业效果图（14731）自编教材工程 v1.4.0',
         '# 交接记录：专业效果图（14731）自编教材工程 v1.5.0', '交接 标题')
t = sub1(t, '——见 §2.2 B2 行与 §6）',
         '——见 §2.2 B2 行与 §6）；同日 v1.5.0：**视频线 B3 批产交付**（用户令「继续B3」——ch7—9 十五段 244.8 MB，QA 15/15，token 551,439——见 §2.2 B3 行与 §6）', '交接 头注 B3')
t = sub1(t, '| **B2 批产（15 段）** | `专业效果图\\视频课件_B2批产记录-15段.md`',
         '| **B3 批产（15 段）** | `专业效果图\\视频课件_B3批产记录-15段.md`＋`专业效果图\\{_xgt_b3_topic_任务书.md,_xgt_b3_spec.json,_xgt_b3_run.py,_xgt_b3_qa.py,_xgt_b3_archive.py}`＋`专业效果图\\manifest_B3_十五段.json` '
         '| 2026-12-21 晚用户令「继续B3」：ch7—9 十五段——gpt 直连 sol＋GPU NVENC；topic 首派瞬态全灭→探针＋r2 重派自愈（9-03 假阴性由门禁复扫救回）；'
         'TTS 单段探针（无 1308）＋批 15/15→codegen（7-02 字幕带门禁重试自愈）→final（零 repair）；'
         'QA 5 硬门 15/15（287.33—304.79 s／244.8 MB）＋对证位抽帧目检过；token 551,439（均值 36,763/段）；网盘第六轮 16 件 |\n'
         '| **B2 批产（15 段）** | `专业效果图\\视频课件_B2批产记录-15段.md`', '交接 §2.2 B3 行')
t = sub1(t, '- **视频课件线 B 期批产**：B1＋B2 已交付（31/61：绪论＋ch1—6，gpt 直连 sol＋NVENC，QA 16/16＋15/15，token 752,862＋610,882，网盘 17＋16 件，见 §2.2）；B3—B4（30 段）待用户令开工，通道沿用 gpt 直连 sol',
         '- **视频课件线 B 期批产**：B1—B3 已交付（46/61：绪论＋ch1—9，gpt 直连 sol＋NVENC，QA 16/16＋15/15＋15/15，token 752,862＋610,882＋551,439，网盘 17＋16＋16 件，见 §2.2）；B4（ch10—12 十五段，收官批）待用户令开工，通道沿用 gpt 直连 sol', '交接 §4')
t = sub1(t, '；B1＋B2 已交付（B1：16/61 段 283.3 MB／token 752,862；B2：2026-12-21 十五段 ch4—6 240.8 MB／QA 15/15／token 610,882，网盘第五轮 16 件）；下一步＝B3（ch7—9 十五段）待令，通道沿用 gpt 直连 sol（B2 实测均值 40,725 tok/段，批产递降）。',
         '；B1—B3 已交付（B1：16 段 283.3 MB／752,862；B2：十五段 240.8 MB／610,882；B3：2026-12-21 十五段 ch7—9 244.8 MB／QA 15/15／551,439，网盘第六轮 16 件）；下一步＝B4（ch10—12 十五段，收官批）待令，通道沿用 gpt 直连 sol（B3 实测均值 36,763 tok/段，批产递降）。', '交接 §6')
p.write_text(t, encoding='utf-8')

# ---------- 4. _batch_state.md ----------
p = ROOT / '专业效果图' / '_batch_state.md'
t = p.read_text(encoding='utf-8')
EVENT = ('\n- 2026-12-21 视频线 B3 批产 46/61（用户令「继续B3」）：topic 首派遭瞬态全灭（workflow 45 子代理全 null）→'
         '最小探针验证子代理工具链（pwsh/write/门禁三成）→r2 原样重派（幂等第 0 步＋占位续写）14 段回执全绿＋9-03 假阴性由门禁复扫救回（15/15）；'
         'storyboard 0 token→对证图 20 处→TTS 单段探针（无 1308）＋批 15/15（约 10 min）→codegen sol 15/15（约 29 min；7-02 字幕带门禁重试自愈）→'
         'final NVENC 15/15（约 44 min，零 repair）→`_xgt_b3_qa.py` 5 硬门 15/15（287.33—304.79 s／244.8 MB）＋'
         '对证位抽帧目检过（图 7-3 三段账窗＋图 9-7 F类笔触窗）；token 551,439（decide 129,404／codegen 396,838／字幕带重试 25,197）；'
         '网盘第六轮 16 件（15 mp4＋manifest，远端 ls 字节核验）；记录 `视频课件_B3批产记录-15段.md`。')
if not t.endswith('\n'):
    t += '\n'
t += EVENT
p.write_text(t, encoding='utf-8')
ok.append('batch_state 事件账')

# ---------- 5. _labs/status_events.json ----------
p = ROOT / '_labs' / 'status_events.json'
ev = json.loads(p.read_text(encoding='utf-8'))
ev.append({"time": "2026-12-21",
           "event": "专业效果图（14731）视频线 B3 批产 46/61（用户令「继续B3」）：gpt 直连 sol＋GPU NVENC；"
                    "topic 首派瞬态全灭→探针＋r2 重派＋门禁复扫自愈（9-03 假阴性）；TTS 探针＋批→codegen（字幕带重试自愈）→final（零 repair）全 15/15；"
                    "QA 5 硬门 15/15（244.8 MB／287.33—304.79 s）＋对证位抽帧目检；token 551,439；网盘第六轮 16 件；"
                    "记录 视频课件_B3批产记录-15段.md"})
p.write_text(json.dumps(ev, ensure_ascii=False, indent=1), encoding='utf-8')
ok.append('status_events len %d' % len(ev))

# ---------- 6. 文件存储与网盘归档台账_v1.md ----------
p = ROOT / '文件存储与网盘归档台账_v1.md'
t = p.read_text(encoding='utf-8')
INC = ('> **2026-12-21 增量（专业效果图视频线 B3 批产归档，第六轮）**：`103/专业效果图/视频/` 16 件/≈245.0 MB——'
       'final_xgt-7-01…xgt-9-05.mp4 ×15（244.8 MB／4,451.26 s）＋`manifest_B3_十五段.json`（sha256/token 台账）；'
       '`_xgt_b3_archive.py` 单文件直传（禁 tar）；REMOTE_CHECK：ls 逐件字节核对；token 551,439。\n')
t = sub1(t, '> **2026-12-21 增量（专业效果图视频线 B2 批产归档，第五轮）**',
         INC + '> **2026-12-21 增量（专业效果图视频线 B2 批产归档，第五轮）**', '归档 头注')
t = sub1(t, '> 最近更新：2026-12-21（**模型制作线上实践',
         '> 最近更新：2026-12-21（专业效果图视频线 B3 批产归档 16 件≈245.0 MB：final mp4 ×15＋manifest_B3_十五段.json，REMOTE_CHECK 16/16；token 551,439）\n'
         '> 附上一轮：2026-12-21（**模型制作线上实践', '归档 最近更新')
TBL_ROW = ('| 专业效果图·视频 B3 批产 | `103/专业效果图/视频/` | 16 | 245.0 MB | 视频线 B3 批产归档（2026-12-21）：'
           'final_xgt-7-01…9-05.mp4 ×15（1080p24 NVENC，244.8 MB／4,451.26 s）＋manifest_B3_十五段.json（sha256/token 台账） |')
t = sub1(t, '| 专业效果图·视频 B2 批产 |', TBL_ROW + '\n| 专业效果图·视频 B2 批产 |', '归档 §2 表行')
p.write_text(t, encoding='utf-8')

print('全部命中: %d 处' % len(ok))
for k in ok:
    print(' ✓', k)
