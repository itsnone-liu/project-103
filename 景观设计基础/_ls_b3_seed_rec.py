# -*- coding: utf-8 -*-
"""_ls_b3_seed_rec.py — 给《视频课件_种子v1记录-ls-7-03.md》追加 B3 重做版（v2）说明。"""
import hashlib
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
LS = ROOT / "景观设计基础"
AUD = {d["seg"]: d for d in json.loads((LS / "_ls_b3_audit.json").read_text(encoding="utf-8"))}
a = AUD["ls-7-03"]
final = ROOT / "runs" / "ls-7-03" / "out" / "final_ls-7-03.mp4"
sha = hashlib.sha256(final.read_bytes()).hexdigest()
p = LS / "视频课件_种子v1记录-ls-7-03.md"
t = p.read_text(encoding="utf-8")
if "## 九、B3 重做版" in t:
    print("already appended")
    raise SystemExit(0)
add = f"""

---

## 九、B3 重做版（v2，2026-12-18｜取代本记录 v1）

> 用户 2026-12-18 答复「1沿用。2.统一。3增加字数」：种子 ls-7-03 的旧问题（图内文偏小、下渗率与排空挤在一屏）在 B3 批前统一修一版。

- **整段重产**：旧稿 1,464 字 @ 语速 −8%（290.50 s）；B3 起统一**默认语速** `P103_RATE_BASE=0`，同稿会掉到约 269 s ＜ 280 s 门禁 → 重写 topic（**54 句／1,488 字**），`--model solapi --effort high`（gpt-6.2-sol 高推理），GPU `h264_nvenc`。
- **两条修法写进 topic 硬约束**：
  1. 对证图 7-4／7-5 一律「**完整原图不裁切＋同屏局部放大窗**」（取文字最密处约 1.8 倍，五层名称逐条可读）；
  2. **下渗率 12.5 mm/h 与 24 h 排空**（24 m³÷80 ㎡＝0.3 m）**拆成第 35、36 两句、两屏**，不并置同屏。
- **成片**：`runs/ls-7-03/out/final_ls-7-03.mp4`（{a['final_dur']:.2f} s／{a['final_bytes']/1e6:.1f} MB／SHA256 `{sha[:16]}…`），54 句／单层 54 条 .ass；QA PASS、空白帧 0、y≥930 字幕带 0 墨迹、文字探针 bad=0；VLM 审片 PASS。
- **旧种子稿留档**：`runs/ls-7-03/seedv1/`（topic／storyboard／decision／code／out／audio），网盘 `视频课件/种子/` 原 6 件仍为 v1 留档；B3 目录下 `ls-7-03/` 为重做版。
- **交付位置**：B3 批 `视频课件/B3/ls-7-03/`（10 件）／审片页 `http://199.68.217.229:8861/lsv3.html`／token 台账 `视频课件_B3_token台账.md`。
"""
p.write_text(t.rstrip("\n") + add, encoding="utf-8")
print("seed record appended;", a["final_dur"], a["final_bytes"])
