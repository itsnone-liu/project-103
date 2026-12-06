# _scan_ctx.py — 扫漏传 ctx 首参的调用（text/line/rounded/pill/arrow/shadowCard/wrapLines/drawXxx 以字符串/三元开头）
import re, sys
cc = open(sys.argv[1], encoding="utf-8").read()
lines = cc.split("\n")
# 已知带 ctx 前缀的助手（从代码里出现的调用收集）
FUNCS = ["text", "line", "rounded", "pill", "arrow", "shadowCard", "wrapLines", "chip", "drawCompareSheet",
         "drawSketchApple", "drawHalftoneApple", "drawOutlineApple", "drawTop", "drawBackground"]
bad = []
for i, l in enumerate(lines):
    s = l.strip()
    if s.startswith(("//", "/*", "*")):
        continue
    for fn in FUNCS:
        # 调用形如 fn( "..." / fn( ( / fn( t / fn( [ — 即首参不是 c
        for m in re.finditer(r"\b" + fn + r"\(\s*(?!c\b)(?=[\"'(t\[])", l):
            bad.append((i + 1, fn, s[:110]))
print(f"疑似漏 ctx 首参调用: {len(bad)} 处")
for ln, fn, s in bad:
    print(f"  L{ln} [{fn}] {s}")
