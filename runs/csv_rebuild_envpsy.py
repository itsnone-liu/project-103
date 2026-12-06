# csv_rebuild_envpsy.py — 重建环境心理学行（15 列碎行 → 12 列，路径改 103/）
import csv

p = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\课程课件完成情况台账_v1.csv"
rows = list(csv.reader(open(p, encoding="utf-8-sig")))
r = rows[12]
assert r[0] == "环境心理学" and len(r) == 15, "row12 预期不符: %d cols" % len(r)

f9 = ("已归档 考务8件+随堂51件+课件源码42件+视频在正片3,232件/3,992.9MB；合计3,333件/3,994.8MB"
      "（2026-12-06 网盘重整：目录自根级整目录移入 103/，移动后全树实走 3,333件/3,994.78MB 与移动前分毫不差）")
rows[12] = [r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], f9,
            "/apps/ss2archive/103/环境心理学/", "2026-12-06"]
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    csv.writer(f).writerows(rows)
print("row12 rebuilt 15 -> 12 cols; written")
