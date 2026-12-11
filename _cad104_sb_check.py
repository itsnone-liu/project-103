# _cad104_sb_check.py — cad-1-04 storyboard 旁白自检（基线/改后通用）
import re
from pathlib import Path

p = Path("runs/cad-1-04/storyboard.md")
t = p.read_text(encoding="utf-8-sig")
m = re.search(r"##\s*Narration\n(.*?)(?=\n##|\Z)", t, re.S)
sents = [l.split(". ", 1)[1].strip() for l in m.group(1).splitlines() if re.match(r"\s*\d+\.", l)]
L = lambda s: len(re.sub(r"\s", "", s))

tot = sum(L(s) for s in sents)
longs = [(i + 1, L(s)) for i, s in enumerate(sents) if L(s) > 34]
print(f"句数={len(sents)}  总字符={tot}  最长句={max(L(s) for s in sents)}  超34字句={len(longs)}个: {[x[0] for x in longs]}")
NUMS = ["百分之五", "超过一成", "差五个百分点", "每英寸七十二点", "每英寸三百点", "八项", "未命名四十七", "六环", "十一环", "十二章", "十项", "一万元", "五百元", "两周"]
miss = [n for n in NUMS if not any(n in s for s in sents)]
print("数字缺失:", miss if miss else "无 ✓")
NAMES = ["程野", "江晓白", "周慧兰", "闻笛", "郑师傅", "高老师"]
missn = [n for n in NAMES if not any(n in s for s in sents)]
print("人名缺失:", missn if missn else "无 ✓")
print("锚27=43:", sents[26] == sents[42], "| 锚28=44:", sents[27] == sents[43])
tail = t[t.index("## Math-check"):]
print("Math两行:", "0.10 − 0.05 = 0.05" in tail and "0.05 × 100 = 5" in tail)
for i, s in enumerate(sents, 1):
    if L(s) > 34:
        print(f"  {i}({L(s)}): {s}")
