# _cad_sb_fix2.py — 微修：#45 超1字、总字符 1444<1450
import re
from pathlib import Path

FIX = {
    3:  "他把尺子按在那段墙上问：你让我按哪个数施工？",
    7:  "光靠认真，消不掉这十三毫米，靠什么？",
    45: "可把二点四带进毫米图，当成二点四毫米，长度只剩千分之一，墙薄得像纸。",
}
p = Path("runs/cad-3-02/storyboard.md")
t = p.read_text(encoding="utf-8")
m = re.search(r"(##\s*Narration\n)(.*?)(?=\n##|\Z)", t, re.S)
head, body, tail = t[:m.start()], m.group(2), t[m.end():]
out, n_fix, idx = [], 0, 0
for ln in body.splitlines():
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
assert n_fix == len(FIX)
p.write_text(head + "## Narration\n" + "\n".join(out) + tail, encoding="utf-8")

t2 = p.read_text(encoding="utf-8")
m2 = re.search(r"##\s*Narration\n(.*?)(?=\n##|\Z)", t2, re.S)
sents = [l.split(". ", 1)[1].strip() for l in m2.group(1).splitlines() if re.match(r"\s*\d+\.", l)]
tot = sum(len(re.sub(r"\s", "", s)) for s in sents)
longs = [(i + 1, len(re.sub(r"\s", "", s))) for i, s in enumerate(sents) if len(re.sub(r"\s", "", s)) > 34]
print(f"句数={len(sents)} 总字符={tot} 超34字句={longs}")
assert len(sents) == 52 and 1450 <= tot <= 1550 and not longs
print("PASS")
