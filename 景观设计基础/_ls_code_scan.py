# -*- coding: utf-8 -*-
"""_ls_code_scan.py — code/index.html 静态自检：禁语/色值/字幕带/真实图/占位符"""
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
code = (ROOT / "runs" / "ls-7-03" / "code" / "index.html").read_text(encoding="utf-8")

ban = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围", "视觉冲击力",
       "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]
print("禁语:", [w for w in ban if w in code] or "无")
print("占位符 /*DATA*/:", "/*DATA*/" in code or "/*RES*/" in code)
print("</html> 收尾:", code.rstrip().endswith("</html>"))
print("renderFrame:", bool(re.search(r"function\s+renderFrame|renderFrame\s*=", code)))
print("P103 暴露:", "window.P103" in code)
print("画布高:", re.search(r"canvas[^>]*height=[\"']?(\d+)", code).group(1) if re.search(r"canvas[^>]*height=[\"']?(\d+)", code) else "?")
# 颜色
cols = sorted(set(re.findall(r"#[0-9A-Fa-f]{6}", code)))
print("色值数:", len(cols))
print("色值:", " ".join(cols))
print("读本图文件名:", re.findall(r"fig-\d\d-\d\d\.png", code))
# 底部 y>=930 是否绘制文字
lines = code.splitlines()
hit = []
for i, l in enumerate(lines):
    if re.search(r"\b(txt|cen|tag|label|end)\s*\(", l):
        ys = [int(m) for m in re.findall(r",\s*(\d{3,4})\s*,", l)]
        if any(y >= 930 for y in ys):
            hit.append((i + 1, l.strip()[:90]))
print("底部文字疑似:", hit[:5] or "无")
