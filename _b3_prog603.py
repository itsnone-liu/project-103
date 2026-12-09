# -*- coding: utf-8 -*-
"""B3-03（gc-6-03）重制：更新工作进度记录与台账口径。"""
import io

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
P = BASE + r"\构成\工作进度记录_gc_v0.1.md"
s = io.open(P, encoding="utf-8").read()

subs = [
    ("| 已出成片 | **40 段（种子 2＋B1 九段＋B2 十五段＋B3 十四段）** |",
     "| 已出成片 | **40 段（种子 2＋B1 九段＋B2 十五段＋B3 十五段；B3-03＝gc-6-03 由 opus 重制替换 M4 种子版）** |"),
    ("| B3 批次 | **十四段全数出齐**（6-01／6-02／6-04／6-05、7-01…7-05、8-01…8-05；6-03 为种子 2），双门禁全绿、网盘 ×14、画廊四十播放器 |",
     "| B3 批次 | **十五段全数出齐**（6-01…6-05、7-01…7-05、8-01…8-05），双门禁全绿、网盘 ×15、画廊四十播放器；6-03 由 opus 重制（1,451 字／298.62s），种子原版留档 `种子2/` |"),
    ("| 待产 | 22 段（B4 10／B5 11，另 B3 余 gc-6-03 种子已出） |",
     "| 待产 | 22 段（B4 10／B5 11） |"),
    ("| 网盘归档 | `/apps/ss2archive/103/构成/种子1、种子2、B1/×9`，每段 5 件（mp4/ass/poster/qa_sheet/_manifest 含 SHA256） |",
     "| 网盘归档 | `/apps/ss2archive/103/构成/种子1、种子2、B1/×9、B2/×15、B3/×15`，每段 11 件（mp4/ass/poster/qa_sheet/_manifest 含 SHA256＋六帧） |"),
    ("| 2 | gc-6-03 | 色量平衡账：黄九紫三 | 359.21s | 54 | 1,733（+8.3%） | 17.6 MB | — | 种子2/ |",
     "| 2 | gc-6-03 | 色量平衡账：黄九紫三（opus 重制） | 298.62s | 54 | 1,451 | 21.2 MB | 1.11 | B3/gc-6-03/（原 M4 版 359.21s／1,733 字留档 种子2/） |"),
]
for a, b in subs:
    assert s.count(a) == 1, a[:40]
    s = s.replace(a, b)

io.open(P, "w", encoding="utf-8").write(s)
print("progress record updated")