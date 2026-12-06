# csv_rebuild_dex.py — 重建设计表达行（修复 189,460,740 未加引号导致的列碎裂）
import csv

p = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\课程课件完成情况台账_v1.csv"
rows = list(csv.reader(open(p, encoding="utf-8-sig")))
print("rows:", len(rows), "header cols:", len(rows[0]))

f8 = ("教材工程v0.2.1修订交付：读本12/12（MD+DOCX v0.2.1）+手册13件+配图92/92全自绘齐；装配包v0.2.1归档tar "
      "25251840bytes+manifest（远端字节一致）；待用户飞书验收；视频课件启动（2026-12-03）：分段方案v1 62段立项，"
      "种子1 dex-3-02＋种子2 dex-5-01 已出并网盘归档（待用户审片（画廊 http://199.68.217.229:8861/dexv.html 已挂），"
      "过审后批产 B1—B5）；B1批产出齐（2026-12-03）：10段全过门禁（平均322s/blank 0/QA PASS），"
      "画廊批产区/dexb.html三入口实测通，网盘归档B1/含SHA256 manifest，B2—B5续产；"
      "B5批产出齐、全课62/62收官（2026-12-06）：12段全过双门禁（均值300.5s/blank 0/54句每段），"
      "画廊/dexb.html 62卡全量，网盘归档B5（12mp4＋manifest，189,460,740 B，SHA256）——B1—B5全量归档收官")
f9 = ("已归档 2026-12-01 v0.2.1装配包187件/23.8MB（读本DOCX v0.2.1+手册DOCX+92SVG+92PNG+全图目录）；"
      "旧v0.2 tar保留；视频课件B1—B5全量归档`/apps/ss2archive/103/设计表达/视频课件/`"
      "（B5 12mp4＋manifest，189,460,740 B）；62段章节对照表《视频课件_章节对照表_v1.md》"
      "归档103/设计表达/视频课件/（2026-12-06，62/62远端字节核验一致）")
f10 = "/apps/ss2archive/103/设计表达/（装配包→103/设计表达/装配包/，2026-12-06 自103课程课件/移入）"

fixed = 0
for i, r in enumerate(rows):
    if r and r[0] == "设计表达":
        assert len(r) == 16, "预期 16 列碎行，实为 %d" % len(r)
        rows[i] = [r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], f8, f9, f10, "2026-12-06"]
        fixed += 1
        print("row %d rebuilt: 16 -> 12 cols" % i)

# 其余行列数体检
for i, r in enumerate(rows):
    if r and len(r) != 12:
        print("NOTE row %d (%s) cols=%d（非 12，保持原样）" % (i, r[0][:12], len(r)))

with open(p, "w", encoding="utf-8-sig", newline="") as f:
    csv.writer(f).writerows(rows)
print("fixed rows:", fixed, "— written")
