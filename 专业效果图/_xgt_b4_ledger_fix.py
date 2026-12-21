# -*- coding: utf-8 -*-
"""B4 台账补丁：只跑归档台账第 6 段（主脚本前 5 段已落盘）。"""
from pathlib import Path

ROOT = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
ok = []


def sub1(text, old, new, tag):
    n = text.count(old)
    assert n == 1, f'[{tag}] 命中 {n} 次（应为 1）'
    ok.append(tag)
    return text.replace(old, new)


p = ROOT / '文件存储与网盘归档台账_v1.md'
t = p.read_text(encoding='utf-8')
INC = ('> **2026-12-22 增量（专业效果图视频线 B4 收官批归档，第七轮）**：`103/专业效果图/视频/` 16 件/≈278.5 MB——'
       'final_xgt-10-01…xgt-12-05.mp4 ×15（278.4 MB／4,434.61 s）＋`manifest_B4_十五段.json`（sha256/token 台账）；'
       '`_xgt_b4_archive.py` 单文件直传（禁 tar）；REMOTE_CHECK：ls 逐件字节核对；token 556,206。视频线 61/61 全收口，七轮共 69 件。\n')
t = sub1(t, '> **2026-12-21 增量（专业效果图视频线 B3 批产归档，第六轮）**',
         INC + '> **2026-12-21 增量（专业效果图视频线 B3 批产归档，第六轮）**', '归档 头注')
t = sub1(t, '> 最近更新：2026-12-22（**模型制作教师手册',
         '> 最近更新：2026-12-22（专业效果图视频线 B4 收官批归档 16 件≈278.5 MB：final mp4 ×15＋manifest_B4_十五段.json，REMOTE_CHECK 16/16；token 556,206——视频线 61/61 全收口）\n'
         '> 附上一轮：2026-12-22（**模型制作教师手册', '归档 最近更新')
TBL_ROW = ('| 专业效果图·视频 B4 批产 | `103/专业效果图/视频/` | 16 | 278.5 MB | 视频线 B4 收官批归档（2026-12-21/22）：'
           'final_xgt-10-01…12-05.mp4 ×15（1080p24 NVENC，278.4 MB／4,434.61 s）＋manifest_B4_十五段.json（sha256/token 台账）；61/61 全收口 |')
t = sub1(t, '| 专业效果图·视频 B3 批产 |', TBL_ROW + '\n| 专业效果图·视频 B3 批产 |', '归档 §2 表行')
p.write_text(t, encoding='utf-8')

print('补丁命中: %d 处' % len(ok))
for k in ok:
    print(' ✓', k)
