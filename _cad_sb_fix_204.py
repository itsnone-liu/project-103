# _cad_sb_fix_204.py — cad-2-04 分镜轻修：1523→~1472 字（TTS 328.79→~318s）
import re
import sys
from pathlib import Path

P = Path("runs/cad-2-04/storyboard.md")
NEW = {
    1: "上一段说矢量里住着对象；这回把它们摆到台面上，一个个数。",
    42: "零长度的线、空群组、没用的块、关掉显示的旧图层，都查出来了。",
    45: "这笔假设账里，三百二十个对象中六十一个死对象，接近五分之一。",
    49: "表征决定管理：图纸比图画好管，可数比不可数好管；后面九章都建在“可管理”上。",
}

t = P.read_text(encoding="utf-8-sig")
lines = t.split("\n")
hit = 0
for i, ln in enumerate(lines):
    m = re.match(r"^(\d+)\.\s", ln)
    if m:
        n = int(m.group(1))
        if n in NEW:
            lines[i] = f"{n}. {NEW[n]}"
            hit += 1
out = "\n".join(lines)
sents = [m.group(2) for m in re.finditer(r"^(\d+)\.\s+(.+)$", out, re.M)]
total = sum(len(s) for s in sents)
print(f"替换 {hit}/{len(NEW)} 句 | 句数 {len(sents)} | 总字符 {total}")
nums = ["三百二十", "六十", "五分之一", "八十四", "六十一", "二十多秒", "四秒", "九樘", "二点五", "一"]
miss = [n for n in nums if n not in out]
print("数字清单缺失:", miss or "无")
if len(sents) == 52 and 1440 <= total <= 1500 and not miss:
    P.write_text(out, encoding="utf-8")
    print("写入 OK（预计 TTS ≈ %.0fs）" % (total * 328.79 / 1523))
else:
    print("!! 未过自检，不写入")
    sys.exit(1)
