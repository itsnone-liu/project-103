# -*- coding: utf-8 -*-
"""_zt_singlefile_orgg_patch.py — 把「tar.gz 压缩包」记载改成「单文件直传」（用户 2026-12-20 指令）。"""
import io

ROOT = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
patches = [
    (
        ROOT + r"\专业制图\视频课件_种子v1记录-zt-7-04.md",
        "| 网盘包 | `/apps/ss2archive/103/专业制图/视频/`＋`专业制图_视频种子_zt-7-04_v1.0.tar.gz`（12 件，28,472,876 B，含 manifest＋sha256） | ✅ 已归档（2026-12-20） |",
        "| 网盘 | `/apps/ss2archive/103/专业制图/视频/` — **5 件单文件直传（无压缩包）**：`final_zt-7-04.mp4` 26,675,078 B／`final_zt-7-04.ass` 7,548 B／`seed_qa.json` 1,979 B／`qa_sheet.jpg` 238,630 B／`视频课件_种子v1记录-zt-7-04.md` 7,873 B | ✅ 已归档（2026-12-20，远端 ls 字节一致） |",
    ),
    (
        ROOT + r"\课程课件完成情况台账_v1.md",
        "⑥ 网盘归档 `/apps/ss2archive/103/专业制图/视频/`（tar.gz＋manifest＋sha256，3 件，28,472,924 B）",
        "⑥ 网盘归档 `/apps/ss2archive/103/专业制图/视频/`（**5 件单文件直传，无压缩包**：mp4 26,675,078 B＋ass＋seed_qa.json＋qa_sheet.jpg＋种子记录；tar.gz 压缩包已按用户口径撤除）",
    ),
    (
        ROOT + r"\专业制图\交接记录_专业制图_v2.md",
        "→ 网盘归档 `/apps/ss2archive/103/专业制图/视频/`（tar.gz＋manifest＋字节核对）",
        "→ 网盘归档 `/apps/ss2archive/103/专业制图/视频/`（5 件单文件直传，无压缩包，字节核对一致）",
    ),
]
for path, old, new in patches:
    t = io.open(path, encoding="utf-8").read()
    if old in t:
        io.open(path, "w", encoding="utf-8", newline="").write(t.replace(old, new))
        print("OK", path.split("\\")[-1])
    else:
        print("MISS", path.split("\\")[-1])
