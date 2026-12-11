# _cad_sb_fix.py — cad-3-02 storyboard 长句修剪（≤34 字纪律），句数 52 不变，总字符保持 1450-1550
import re
from pathlib import Path

FIX = {
    3:  "他把尺子按在图上问：你让我按哪个数施工？",
    14: "看教材这组对照：同一根线，关着量三千一百八十七，开着量，就是三千二。",
    16: "再看大小：改这个数，线跟着伸缩，标注也更新；守住数值的，叫尺寸约束。",
    25: "把这两笔账放在一起看：三分钟留下一个错的数，两秒写进一个对的数。",
    28: "这两毫米会传进平面、大样和清单，直到郑师傅用尺复核，量出六百零二。",
    32: "后三个是六百零四、六百零一、六百零二，他这才发现没一个正好是六百。",
    35: "这里是教学假设：家具按六百下单，卡座做深了，就会多占同方向的柜位。",
    36: "跟六百比，最深那个多占四毫米，柜位只剩五百九十六，柜体塞不进。",
    41: "还有一笔更要紧：光看三千二，你不知道它量的是一段墙，还是一条街。",
    43: "坐标和比例都不动，只把毫米读成米：图看着没变，长度却放大到一千倍。",
    45: "可把二点四带进毫米图，当成二点四毫米，长度只剩千分之一，墙薄得像张纸。",
    50: "记住啊，关系靠锁，大小靠输，手感没有投票权——精确是系统，不是认真。",
    51: "边界：点选精度是教学常用值，柜位是教学假设，验收偏差按现行规范核验。",
    52: "去做约束与参数工作台：把六百零二改回六百整，六卡座上等长约束组。",
}

p = Path("runs/cad-3-02/storyboard.md")
t = p.read_text(encoding="utf-8-sig")
m = re.search(r"(##\s*Narration\n)(.*?)(?=\n##|\Z)", t, re.S)
head, body, tail = t[:m.start()], m.group(2), t[m.end():]
lines = body.splitlines()
out, n_fix = [], 0
idx = 0
for ln in lines:
    mm = re.match(r"(\s*)(\d+)(\.)(\s*)(.*)", ln)
    if mm:
        idx += 1
        if idx in FIX:
            out.append(f"{mm.group(2)}. {FIX[idx]}")
            n_fix += 1
        else:
            out.append(ln)
    else:
        out.append(ln)
assert n_fix == len(FIX), f"只改到 {n_fix}/{len(FIX)}"
p.write_text(head + "## Narration\n" + "\n".join(out) + tail, encoding="utf-8")

# 自检
t2 = p.read_text(encoding="utf-8")
m2 = re.search(r"##\s*Narration\n(.*?)(?=\n##|\Z)", t2, re.S)
sents = [l.split(". ", 1)[1].strip() for l in m2.group(1).splitlines() if re.match(r"\s*\d+\.", l)]
cjk = sum(len(re.findall(r"[\u4e00-\u9fff]", s)) for s in sents)
tot = sum(len(re.sub(r"\s", "", s)) for s in sents)
longs = [(i + 1, len(re.sub(r"\s", "", s))) for i, s in enumerate(sents) if len(re.sub(r"\s", "", s)) > 34]
print(f"句数={len(sents)} CJK={cjk} 总字符={tot} 超34字句={longs}")
assert len(sents) == 52 and 1450 <= tot <= 1550 and not longs, "门禁未过"
print("PASS")
