# -*- coding: utf-8 -*-
"""给 src/show.html 中依赖 .wood/.engrave CSS（在 <use> 影子树里不生效）的描边元素
补显式 fill="none"，消除 SVG 默认黑色填充。
单遍解析标签流：维护 g 栈；元素无 fill 且祖先 g 链都无 fill ⇒ 补 fill="none"。
"""
import re, sys, io

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PATH = "src/show.html"
src = io.open(PATH, encoding="utf-8").read()

tag_re = re.compile(r"<(/?)([a-zA-Z][\w-]*)((?:\"[^\"]*\"|'[^']*'|[^>\"'])*)>")
stack = []  # [(tagname, attrs)]
edits = []  # (match_start, match_end, new_tag)
for m in tag_re.finditer(src):
    closing, name, attrs = m.group(1), m.group(2), m.group(3)
    if closing:
        while stack and stack.pop()[0] != name:
            pass
        continue
    if name == "g":
        stack.append((name, attrs))
        continue
    if name not in ("path", "circle", "ellipse", "rect", "polygon", "line", "polyline"):
        continue
    if "fill" in attrs:
        continue
    # 自闭合或无子内容元素才处理（svg 静态 defs 里都是自闭合）
    if not m.group(0).rstrip().endswith("/>"):
        continue
    has_fill_ancestor = any("fill" in a for (n, a) in stack)
    if has_fill_ancestor:
        continue
    new_tag = m.group(0)[:-2] + ' fill="none"/>'
    edits.append((m.start(), m.end(), new_tag))

print("需补 fill=none 的元素:", len(edits))
for (s, e, t) in edits:
    print("  ", t[:120].replace("\n", " "))

out = src
for (s, e, t) in sorted(edits, key=lambda x: -x[0]):
    out = out[:s] + t + out[e:]
io.open(PATH, "w", encoding="utf-8", newline="").write(out)
print("已写入", len(edits), '处 fill="none"')
