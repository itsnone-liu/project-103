# -*- coding: utf-8 -*-
"""一次性修码：ls-4-03 底部装饰、ls-6-04 页脚条、ls-5-01 / ls-6-01 / ls-4-05 空正文。"""
from pathlib import Path

R = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs")

# --- ls-4-03：bottomDecoration 只留 y=930 发丝线（y=1002/1040 与圆点落在字幕带）---
p = R / "ls-4-03" / "code" / "index.html"
s = p.read_text(encoding="utf-8")
i = s.index("function bottomDecoration()")
j = s.index("}", i) + 1
print("ls-4-03 old:\n" + s[i:j])
new = ('function bottomDecoration() {\n'
       '    // 2026-12-18 B2 底部墨迹门禁：y>=930 是字幕带，装饰线没收（只留 y=930 发丝线）\n'
       '    line(0, 930, W, 930, "#E4ECE9", 2);\n'
       '  }')
p.write_text(s[:i] + new + s[j:], encoding="utf-8")

# --- ls-6-04：页脚两条 (y=1044/1048) 删除 ---
p = R / "ls-6-04" / "code" / "index.html"
s = p.read_text(encoding="utf-8")
old = ('    ctx.save();\n'
       '    ctx.globalAlpha = 0.65;\n'
       '    ctx.fillStyle = C.teal;\n'
       '    ctx.fillRect(78, 1044, 260, 4);\n'
       '    ctx.fillStyle = C.line2;\n'
       '    ctx.fillRect(360, 1048, 1480, 2);\n'
       '    ctx.restore();\n')
print("ls-6-04 footer present:", old in s)
if old in s:
    s = s.replace(old, "    // 2026-12-18 B2 底部墨迹门禁：y>=930 字幕带内不画页脚条（原 y=1044/1048）\n")
    p.write_text(s, encoding="utf-8")
print("done")
