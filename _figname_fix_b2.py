# _figname_fix_b2.py — 对已交付 B2 topic 的对证位首行补 ascii 资产名（stage_assets 按 fig-N-M 提图）
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SEGS = ["cad-3-01", "cad-3-05", "cad-3-06",
        "cad-4-01", "cad-4-02", "cad-4-03", "cad-4-04", "cad-4-05"]

for seg in SEGS:
    p = ROOT / "runs" / seg / f"topic-{seg}.md"
    t = p.read_text(encoding="utf-8-sig")
    # 定位对证位节
    i = t.find("## 对证位")
    j = t.find("##", i + 5)
    if i < 0:
        print(f"{seg}: 无对证位节!!")
        continue
    zone = t[i:j] if j > 0 else t[i:]
    # 对证位节内若无 fig-N-M ascii 名，把首个「教材图 X-Y」补上
    if re.search(r"fig-\d-\d", zone):
        print(f"{seg}: 已有 ascii fig 名，跳过")
        continue
    m = re.search(r"教材图\s*(\d)-(\d+)", zone)
    if not m:
        print(f"{seg}: 对证位节无「教材图 X-Y」锚（人工查）")
        continue
    fig_id = f"fig-{m.group(1)}-{m.group(2)}"
    if not (ROOT / "计算机辅助设计" / "_figures" / "png" / f"{fig_id}.png").exists():
        print(f"{seg}: {fig_id}.png 源缺，须换图!!")
        continue
    old = m.group(0)
    new = f"{old}（资产 {fig_id}.png）"
    t = t[:i] + zone.replace(old, new, 1) + (t[j:] if j > 0 else "")
    p.write_text(t, encoding="utf-8")
    print(f"{seg}: 补 {fig_id}.png ✓")
print("--- 完成")
