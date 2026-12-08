import io
import re
import sys

p = sys.argv[1]
s = io.open(p, encoding="utf-8").read()
m = re.search(r"function renderFrame\(t\)\{\n", s)
assert m, "renderFrame not found"
start = m.end()
head = s[m.start():start]
if "drawImage(bgCanvas" in s[start:start + 400]:
    print("renderFrame already blits bg")
    sys.exit(0)
insert = ("  ctx.setTransform(1,0,0,1,0,0);\n"
          "  ctx.globalAlpha=1;\n"
          "  ctx.drawImage(bgCanvas,0,0);\n")
s = s[:start] + insert + s[start:]
io.open(p, "w", encoding="utf-8").write(s)
print("patched renderFrame bg blit")