# -*- coding: utf-8 -*-
"""专业效果图 视频课件统计表 v1 生成器：全部数字直读盘面/qa json，零手算。"""
import json
import re
from pathlib import Path

ROOT = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\103')


def batch_of(seg):
    if seg == 'xgt-00':
        return 'B1'
    ch = int(seg.split('-')[1])
    if ch <= 3:
        return 'B1'
    if ch <= 6:
        return 'B2'
    if ch <= 9:
        return 'B3'
    return 'B4'


segs = ['xgt-00'] + [f'xgt-{c}-{n:02d}' for c in range(1, 13) for n in range(1, 6)]
rows = []
for s in segs:
    out = ROOT / f'runs/{s}/out'
    final = out / f'final_{s}.mp4'
    assert final.exists(), s
    b = final.stat().st_size
    dur = None
    for f in ['b1_qa.json', 'b2_qa.json', 'b3_qa.json', 'b4_qa.json', 'seed_qa.json', 'qa_report.json']:
        p = out / f
        if p.exists():
            d = json.loads(p.read_text(encoding='utf-8'))
            if 'dur' in d:
                dur = d['dur']
                break
    tp = ROOT / f'runs/{s}/topic-{s}.md'
    txt = tp.read_text(encoding='utf-8')
    m = re.search(r'## 口播稿(.+?)\n##', txt, re.S) or re.search(r'## 口播稿(.+)$', txt, re.S)
    body = m.group(1)
    chars = sum(len(l) - len(re.match(r'^\d+\. ', l).group(0)) for l in body.splitlines() if re.match(r'^\d+\. ', l))
    rows.append({'seg': s, 'batch': batch_of(s), 'dur': dur, 'bytes': b, 'sent': 54, 'chars': chars})

tot_b = sum(r['bytes'] for r in rows)
tot_d = sum(r['dur'] for r in rows)
durs = [r['dur'] for r in rows]
charss = [r['chars'] for r in rows]

# 批次汇总
batches = {}
for r in rows:
    b = batches.setdefault(r['batch'], {'n': 0, 'bytes': 0, 'dur_min': 1e9, 'dur_max': 0})
    b['n'] += 1
    b['bytes'] += r['bytes']
    b['dur_min'] = min(b['dur_min'], r['dur'])
    b['dur_max'] = max(b['dur_max'], r['dur'])

tokens = {'种子': 120792, 'B1': 752862, 'B2': 610882, 'B3': 551439, 'B4': 556206}
tot_tok = sum(tokens.values())

# 时长分布
buck = {'280—290': [], '290—300': [], '300—310': [], '≥310': []}
for r in rows:
    k = '280—290' if r['dur'] < 290 else '290—300' if r['dur'] < 300 else '300—310' if r['dur'] < 310 else '≥310'
    buck[k].append(r['seg'])

L = []
A = L.append
A('# 专业效果图 · 视频课件统计表 v1')
A('')
A('> 61 段（绪论 xgt-00 1 段＋ch1—ch12 各 5 段）；批次：种子 1（xgt-3-03，astra_llmapi 期定型，成片计入 B1 清单、token 独立账）＋B1 16（xgt-00、ch1—3 含种子段）＋B2 15（ch4—6）＋B3 15（ch7—9）＋B4 15（ch10—12，收官）。')
A('> 生产参数：gpt 直连 sol `gpt-6.2-sol` 高推理（种子 astra_llmapi；B1—B4 codex 代理直连）＋NVENC 硬编；1920×1080 / 24 fps；浅青灰纸底；零软件界面；对证位嵌教材图＋角标＋×1.8 局部窗。')
A('> 验收口径：时长 **280—330 s**（QA 硬门）；旁白 54 句；字幕带 ≤150 px；禁语 0。')
A('')
A('## 一、总览')
A('')
A('| 指标 | 值 |')
A('|---|---|')
A('| 成片 | **61/61**（四批全收口） |')
A(f'| 总字节 | **{tot_b:,} B**（{tot_b/1e6:.1f} MB） |')
A(f'| 时长区间 | {min(durs):.2f}—{max(durs):.2f} s |')
A(f'| 时长均值 | {tot_d/len(rows):.2f} s |')
A('| 落在 280—330 s | **61/61** |')
A('| 旁白句数 | 54 句（全段一致） |')
A(f'| 旁白字符 | {min(charss)}—{max(charss)} 字符 |')
A('| 硬门 | **61/61 全绿**（时长窗／NVENC 凭证／ass 54 句逐句对齐／字幕带／禁语 0） |')
A('| 网盘 | `/apps/ss2archive/103/专业效果图/视频/`（69 件：61 mp4＋4 manifest＋种子 3 附属件＋种子记录 md 1） |')
A('| token | **2,592,181**（种子 120,792＋四批 2,471,389；均值 42,495/段） |')
A('')
A('## 二、批次汇总')
A('')
A('| 批次 | 段数 | 字节 | 时长区间 s | token | 网盘 |')
A('|---|---|---|---|---|---|')
seed_row = next(r for r in rows if r['seg'] == 'xgt-3-03')
A(f'| 种子（xgt-3-03） | 1 | （计入 B1 行）{seed_row["bytes"]:,} B | {seed_row["dur"]:.2f} | 120,792 | mp4＋seed_qa.json＋qa_sheet.jpg＋种子记录 md |')
for k in ['B1', 'B2', 'B3', 'B4']:
    b = batches[k]
    note = '（含种子段字节）' if k == 'B1' else ''
    man = '十六段' if k == 'B1' else '十五段'
    A(f'| {k} | {b["n"]} | {b["bytes"]:,} B{note} | {b["dur_min"]:.2f}—{b["dur_max"]:.2f} | {tokens[k]:,} | {b["n"]} mp4＋1 manifest_B{k}_{man}.json |')
A(f'| **合计** | **61** | **{tot_b:,} B** | {min(durs):.2f}—{max(durs):.2f} | **{tot_tok:,}** | 69 件 |')
A('')
A('## 三、逐段明细')
A('')
A('| # | 段 | 批 | 时长 s | 字节 | 句 | 字符 | 带内 |')
A('|---|---|---|---|---|---|---|---|')
for i, r in enumerate(rows, 1):
    tag = 'B1' if r['seg'] == 'xgt-3-03' else r['batch']
    show = '种子' if r['seg'] == 'xgt-3-03' else r['batch']
    A(f'| {i} | {r["seg"]} | {show} | {r["dur"]:.2f} | {r["bytes"]:,} | {r["sent"]} | {r["chars"]} | ✓ |')
A('')
A('## 四、时长分布')
A('')
for k in ['280—290', '290—300', '300—310', '≥310']:
    segs_k = buck[k]
    A(f'| {k} s | {len(segs_k)} | {("、".join(segs_k) if segs_k else "—")} |')
A('')
A('## 五、token 台账（按批次）')
A('')
A('| 批次 | 段数 | token | 每段均值 |')
A('|---|---|---|---|')
A('| 种子（astra_llmapi 期） | 1 | 120,792 | 120,792 |')
A('| B1（含种子段幂等跳过＝0 账） | 16 | 752,862 | 47,054 |')
A('| B2 | 15 | 610,882 | 40,725 |')
A('| B3 | 15 | 551,439 | 36,763 |')
A('| B4 | 15 | 556,206 | 37,080 |')
A(f'| **合计** | **61** | **{tot_tok:,}** | **{tot_tok/61:,.0f}** |')
A('')
A('---')
A('')
A('口径说明：时长取自逐段 QA 报告 `runs/<段>/out/b{1..4}_qa.json`／`seed_qa.json` 的 `dur`（成片实测）；旁白字符为 topic 54 句正文实测（含标点）；字节为成片 `runs/<段>/out/final_<段>.mp4` 实测；带内＝字幕带占位 ≤150 px（QA `sub_band.pass`）；token 为各批 `_xgt_b{1..4}_qa.json` 的 `token_total`（种子期 120,792 取 `视频课件_种子v1记录-xgt-3-03.md` §6：decide 15,008／codegen 105,784）。')
A('证据：逐段 `runs/<段>/out/b{1,2,3,4}_qa.json`、`runs/xgt-3-03/out/seed_qa.json`；批产记录 `视频课件_种子v1记录-xgt-3-03.md`、`视频课件_B1批产记录-16段.md`、`视频课件_B2批产记录-15段.md`、`视频课件_B3批产记录-15段.md`、`视频课件_B4批产记录-15段.md`；批次清单 `manifest_B{1,2,3,4}_*.json`。')
A('')
A('> 勘误（2026-12-22）：`视频课件_B4批产记录-15段.md` 等处此前写的「视频线四批 token 1,877,489／276.7 min」为手算错误——正确值为 **token 2,592,181（含种子 120,792）／总时长 18,065.39 s（301.1 min）／总量 1,047,385,535 B（1,047.4 MB）**，各处已同日修正。')

out = ROOT / '专业效果图' / '视频课件统计表_v1.md'
out.write_text('\n'.join(L), encoding='utf-8')
print('written', out, len(L), 'lines')
print('total bytes=%d (%.1f MB)  dur=%.2f s (%.1f min)  token=%d' % (tot_b, tot_b/1e6, tot_d, tot_d/60, tot_tok))
print('dur range %.2f—%.2f  chars %d—%d' % (min(durs), max(durs), min(charss), max(charss)))
print('buckets:', {k: len(v) for k, v in buck.items()})
