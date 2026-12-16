# -*- coding: utf-8 -*-
import json
from pathlib import Path

p = Path('文件存储与网盘归档台账_v1.md')
t = p.read_text(encoding='utf-8')
note = ('> **2026-12-16 增量（室内环境设计初步视频线种子归档）**：`103/室内环境设计初步/视频课件/` 7 件/18,218,024 B'
        '（约 17.37 MB）——`final_ine-3-02.mp4` 18,140,778 B（SHA256 E06E9E12…DC66A）＋分段方案 30,715 B＋参考库 11,151 B'
        '＋种子记录 9,291 B＋topic 9,447 B＋storyboard 15,602 B＋manifest 1,040 B；远端 `ls` 字节逐件一致；'
        '本地 `runs/ine-3-02` 保留供审片页播放。\n')
anchor = '> **2026-12-15 增量（设计概论随堂测验上线）**'
assert anchor in t
t = t.replace(anchor, note + anchor, 1)
old_recent = ('> **最近更新：2026-12-13（设计概论 B1 九段 M4 全量归档：9 个段目录＋2 份批次清单，共 110 件/310,402,665 B；'
              '九段 mp4 合计 294,405,049 B；远端逐件字节与 manifest SHA256 核对全对。B1 十段至此齐：1 astra 种子＋9 M4。'
              '上次：2026-12-09 构成视频 B5 批产 12 段＋B1—B5 全量归档）**')
new_recent = ('> **最近更新：2026-12-16（室内环境设计初步视频种子 ine-3-02 归档：7 件/18,218,024 B，远端字节逐件一致。'
              '上次：2026-12-15 设计概论随堂测验上线；2026-12-13 设计概论 B1 九段 M4 全量归档）**')
assert old_recent in t
t = t.replace(old_recent, new_recent, 1)
p.write_text(t, encoding='utf-8')

p = Path('_labs/status_events.json')
ev = json.loads(p.read_text(encoding='utf-8'))
ev.append({
    'time': '2026-12-16',
    'event': '室内环境设计初步（03820）视频线立项＋种子 ine-3-02 出片（astra 6.3 高推理）：分段方案 v1（62 段）＋参考库 v1＋ine profile v1；'
             '种子成片 312.67 s／54 句／1,470 字／QA PASS／0 空白帧，图 3-2（第 10—19 句）＋图 3-6（第 24—31 句）双对证在位；'
             'codegen 76,211 字符／33,447 tok 一次过；TTS 首轮因 storyboard 扩写 1,580 字变 351.30 s 超门禁，换回 1,470 字校准稿 312.658 s；'
             '改色重渲 1 次（C.faint #8FA9A1→#7A948F）；禁语 0，字幕 54 条单层烧入。网盘 `103/室内环境设计初步/视频课件/` 7 件/18,218,024 B 归档，'
             '字节核对一致；审片页 /inev.html（8861）上线；台账 MD/CSV＋存储台账同步。批产模型与批次放行待用户裁定。',
    'scope': '103/室内环境设计初步/视频线'
})
p.write_text(json.dumps(ev, ensure_ascii=False, indent=2), encoding='utf-8')
print('ok')
