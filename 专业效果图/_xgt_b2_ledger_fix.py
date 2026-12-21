# -*- coding: utf-8 -*-
"""B2 台账补丁：只跑 CSV＋交接＋batch_state＋status_events＋归档台账（MD 段已在主脚本写入）。"""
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

# ---------- 2. CSV（重写 14731 行 B2 状态） ----------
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
    '● B1＋B2 批产完成（2026-12-20/21）：gpt 直连 sol gpt-6.2-sol high＋GPU NVENC——B1 16 段（绪论＋ch1—3，含种子）283.3 MB／QA 16/16／token 752,862；'
    'B2 15 段（ch4—6）240.8 MB／289.88—303.71 s／QA 15/15／token 610,882；网盘第四轮 17 件＋第五轮 16 件；B3（ch7—9 十五段）待令',
    '● 视频线 B1＋B2 已交付（31/61：绪论＋ch1—6）；余 B3—B4＝30 段待令；通道沿用 gpt 直连 sol（B2 均值 40,725 tok/段，批产递降）',
    cell(6), cell(7),
    '视频线 B2 批产（2026-12-21）：开工双探活代理通过；topic 15 段（workflow 重派自愈，门禁 15/15）→TTS 15/15→codegen 15/15（503 退避自愈）'
    '→final NVENC 15/15（4-02 图路径 repair 自愈）→QA 5 硬门 15/15＋对证位抽帧目检；token 610,882；前轮（B1 16 段 752,862；种子 120,792）',
    '● 已归档五轮：⑤B2 批产 16 件≈240.9 MB——/apps/ss2archive/103/专业效果图/视频/（final_xgt-4-01…6-05.mp4 ×15＋manifest_B2_十五段.json，单文件直传，远端 ls 字节核验）',
    cell(10),
    '2026-12-21（视频线 B2 批产 31/61：gpt 直连 sol＋NVENC；QA 15/15；网盘 16 件；token 610,882；交接记录 v1.4.0）',
]
lines[idx] = ','.join('"%s"' % c.replace('"', '""') for c in NEW_ROW)
p.write_text(eol.join(lines), encoding='utf-8-sig')
ok.append('CSV 行重写（' + str(idx + 1) + ' 行）')

# ---------- 3. 交接记录 v1.3.0 → v1.4.0 ----------
p = ROOT / '专业效果图' / '交接记录_专业效果图_v1.md'
t = p.read_text(encoding='utf-8')
t = sub1(t, '# 交接记录：专业效果图（14731）自编教材工程 v1.3.0',
         '# 交接记录：专业效果图（14731）自编教材工程 v1.4.0', '交接 标题')
t = sub1(t, '——见 §2.2 B1 行与 §6）',
         '——见 §2.2 B1 行与 §6）；次日 v1.4.0：**视频线 B2 批产交付**（用户令「继续B2」——ch4—6 十五段 240.8 MB，QA 15/15，token 610,882——见 §2.2 B2 行与 §6）', '交接 头注 B2')
t = sub1(t, '网盘第四轮 17 件（`/apps/ss2archive/103/专业效果图/视频/`） |\n',
         '网盘第四轮 17 件（`/apps/ss2archive/103/专业效果图/视频/`） |\n'
         '| **B2 批产（15 段）** | `专业效果图\\视频课件_B2批产记录-15段.md`＋`专业效果图\\{_xgt_b2_topic_任务书.md,_xgt_b2_spec.json,_xgt_b2_run.py,_xgt_b2_qa.py,_xgt_b2_archive.py}`＋`专业效果图\\manifest_B2_十五段.json` '
         '| 2026-12-21 用户令「继续B2」：ch4—6 十五段——gpt 直连 sol＋GPU NVENC；开工双探活代理；topic workflow 重派自愈 15/15→TTS→codegen（503 退避自愈）→final（4-02 图路径 repair 自愈）；'
         'QA 5 硬门 15/15（289.88—303.71 s／240.8 MB）＋对证位抽帧目检过；token 610,882（均值 40,725/段）；网盘第五轮 16 件 |\n',
         '交接 §2.2 B2 行')
t = sub1(t, '- **视频课件线 B 期批产**：B1 已交付（16/61：xgt-00＋ch1—3，gpt 直连 sol＋NVENC，QA 16/16，token 752,862，网盘 17 件，见 §2.2）；B2—B4（45 段）待用户令开工，通道沿用 gpt 直连 sol',
         '- **视频课件线 B 期批产**：B1＋B2 已交付（31/61：绪论＋ch1—6，gpt 直连 sol＋NVENC，QA 16/16＋15/15，token 752,862＋610,882，网盘 17＋16 件，见 §2.2）；B3—B4（30 段）待用户令开工，通道沿用 gpt 直连 sol',
         '交接 §4')
t = sub1(t, 'B1 已交付（2026-12-20 同日：16/61 段 283.3 MB，gpt 直连 sol＋NVENC，QA 16/16，token 752,862，网盘第四轮 17 件）；下一步＝B2（ch4—6 十五段）待令，通道沿用 gpt 直连 sol（B1 实测均值 47,054 tok/段，低于种子 astra 单段）。',
         'B1＋B2 已交付（B1：16/61 段 283.3 MB／token 752,862；B2：2026-12-21 十五段 ch4—6 240.8 MB／QA 15/15／token 610,882，网盘第五轮 16 件）；下一步＝B3（ch7—9 十五段）待令，通道沿用 gpt 直连 sol（B2 实测均值 40,725 tok/段，批产递降）。',
         '交接 §6')
p.write_text(t, encoding='utf-8')

# ---------- 4. _batch_state.md ----------
p = ROOT / '专业效果图' / '_batch_state.md'
t = p.read_text(encoding='utf-8')
EVENT = ('\n- 2026-12-21 视频线 B2 批产 31/61（用户令「继续B2」）：开工双探活 codex 代理（models＋chat 200，无需刷新登录）；'
         'topic 15 段（workflow xgt-b2-topics 3 段/批×≤3 重派自愈，`_xgt_topic_check.py` 15/15）→storyboard 0 token→对证图 20 处→'
         'TTS 15/15（约 6 min）→codegen sol 15/15（约 23 min；4-04 撞 503 账号池间歇限流，llm.py 75 s 退避自愈）→'
         'final NVENC 15/15（约 52 min；4-02 对证图相对路径 repair×1 自愈）→`_xgt_b2_qa.py` 5 硬门 15/15'
         '（289.88—303.71 s／240.8 MB）＋对证位抽帧目检过（图 4-1 A类双窗＋图 6-5 F类账表窗）；'
         'token 610,882（decide 133,966／codegen 413,053／repair 63,863）；网盘第五轮 16 件（15 mp4＋manifest，远端 ls 字节核验）；'
         '记录 `视频课件_B2批产记录-15段.md`。')
if not t.endswith('\n'):
    t += '\n'
t += EVENT
p.write_text(t, encoding='utf-8')
ok.append('batch_state 事件账')

# ---------- 5. _labs/status_events.json ----------
p = ROOT / '_labs' / 'status_events.json'
ev = json.loads(p.read_text(encoding='utf-8'))
ev.append({"time": "2026-12-21",
           "event": "专业效果图（14731）视频线 B2 批产 31/61（用户令「继续B2」）：gpt 直连 sol＋GPU NVENC；"
                    "开工双探活代理通过；topic（重派自愈）→TTS→codegen（503 退避自愈）→final（repair 自愈）全 15/15；"
                    "QA 5 硬门 15/15（240.8 MB／289.88—303.71 s）＋对证位抽帧目检；token 610,882；网盘第五轮 16 件；"
                    "记录 视频课件_B2批产记录-15段.md"})
p.write_text(json.dumps(ev, ensure_ascii=False, indent=1), encoding='utf-8')
ok.append('status_events len %d' % len(ev))

# ---------- 6. 文件存储与网盘归档台账_v1.md ----------
p = ROOT / '文件存储与网盘归档台账_v1.md'
t = p.read_text(encoding='utf-8')
INC = ('> **2026-12-21 增量（专业效果图视频线 B2 批产归档，第五轮）**：`103/专业效果图/视频/` 16 件/≈240.9 MB——'
       'final_xgt-4-01…xgt-6-05.mp4 ×15（240.8 MB／4,465.39 s）＋`manifest_B2_十五段.json`（sha256/token 台账）；'
       '`_xgt_b2_archive.py` 单文件直传（禁 tar）；REMOTE_CHECK：ls 逐件字节核对；token 610,882。\n')
t = sub1(t, '> **2026-12-20 增量（专业效果图视频线 B1 批产归档，第四轮）**',
         INC + '> **2026-12-20 增量（专业效果图视频线 B1 批产归档，第四轮）**', '归档 头注')
t = sub1(t, '> 最近更新：2026-12-20（专业效果图视频线 B1 批产归档 17 件',
         '> 最近更新：2026-12-21（专业效果图视频线 B2 批产归档 16 件≈240.9 MB：final mp4 ×15＋manifest_B2_十五段.json，REMOTE_CHECK 16/16；token 610,882；前四轮见下）\n'
         '> 附上一轮：2026-12-20（专业效果图视频线 B1 批产归档 17 件', '归档 最近更新')
TBL_ROW = ('| 专业效果图·视频 B2 批产 | `103/专业效果图/视频/` | 16 | 240.9 MB | 视频线 B2 批产归档（2026-12-21）：'
           'final_xgt-4-01…6-05.mp4 ×15（1080p24 NVENC，240.8 MB／4,465.39 s）＋manifest_B2_十五段.json（sha256/token 台账） |')
t = sub1(t, '| 专业效果图·视频 B1 批产 |', TBL_ROW + '\n| 专业效果图·视频 B1 批产 |', '归档 §2 表行')
p.write_text(t, encoding='utf-8')

print('全部命中: %d 处' % len(ok))
for k in ok:
    print(' ✓', k)



