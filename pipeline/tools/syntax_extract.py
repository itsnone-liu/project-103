# _syntax_extract.py — 抽取 <script> 内容供 node --check；契约核验
import re, sys
cc = open(sys.argv[1], encoding="utf-8").read()
blocks = re.findall(r'<script[^>]*>([\s\S]*?)</script>', cc)
open(sys.argv[2], "w", encoding="utf-8").write("\n;\n".join(blocks))
print(f"script 块 {len(blocks)}")
print("window.P103:", "window.P103" in cc)
print("renderFrame:", "renderFrame" in cc)
print("</html> 尾部:", "</html>" in cc[-2000:])
m = re.search(r"DURATION\s*=\s*([\d.]+)", cc)
print("DURATION:", m.group(1) if m else None)
m2 = re.search(r"function\s+renderFrame\s*\(|renderFrame\s*[:=]\s*function", cc)
print("renderFrame 函数定义:", bool(m2))
