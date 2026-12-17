# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\ls-4-03\code\index.html")
L = p.read_text(encoding="utf-8").splitlines()
# 删除多出来的第 214 行（残留的 for 循环闭合括号）
assert L[212].strip() == "}" and L[213].strip() == "}", (L[212], L[213])
del L[213]
p.write_text("\n".join(L) + "\n", encoding="utf-8")
print("removed stray brace; now:")
for i in range(209, 216):
    print(i + 1, L[i])
