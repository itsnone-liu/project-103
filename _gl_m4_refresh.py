# -*- coding: utf-8 -*-
import pathlib, re
BASE = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

# gallery
p = BASE / "设计概论" / "_gallery_gl_m4.html"
t = p.read_text(encoding="utf-8")
t = t.replace("1080p24 · 34.5 MB", "1080p24 · 34.4 MB")
p.write_text(t, encoding="utf-8")

# record
r = BASE / "设计概论" / "视频课件_M4试样记录-v1.md"
t = r.read_text(encoding="utf-8")
t = t.replace("| 文件大小 | 36,140,682 B | 39,688,329 B |", "| 文件大小 | 36,078,458 B | 39,688,329 B |")
t = t.replace("12 采样方差 12.86—27.78", "12 采样方差 12.94—27.81")
t = t.replace("`F73D10FC0C455F31548440EC79DDA0EAA54A6B10A560FAB69D85D4D8CE9FF9BD`",
              "`BB1E9D8C995631E991C51814F95EDC4B05B4EB818AC6086AEFD6449D3C792A3E`")
if "INK4" not in t:
    t = t.replace("## 五、自查与残留风险",
                  "## 五、自查与残留风险\n\n- gl-1-02 初版把页眉非当前节点（科技/设计）与分隔线设为 `#A9B9B7`，在纸底上偏浅；已统一改为 `#7A948F` 并只重跑 smoke→render→qa→mux（codegen 未重跑），成片 SHA 更新为上面的值。")
r.write_text(t, encoding="utf-8")
print("updated")
