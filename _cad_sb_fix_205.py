# _cad_sb_fix_205.py — cad-2-05 分镜轻修：1551→~1490 字（TTS 330.72→~317s）
import re
import sys
from pathlib import Path

P = Path("runs/cad-2-05/storyboard.md")
NEW = {
    33: "只有像素的生成图没把灯存成对象；问有多少盏灯，它交的是白卷。",
    40: "按可管理程度从低到高排四代：生成图、二维制图、建模、信息模型——不是总榜。",
    43: "门块带编号，文件答得出这是埃姆零三那扇门——写进去的是身份知识。",
    51: "下一章的精确建在这块地基上：约束和参数，作用于能被点名的对象；选不中的线谈不上被约束。",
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
nums = ["一九八〇", "二〇〇〇", "二十", "二杠四", "三块黑斑", "凌晨三点", "九百", "四代", "埃姆零三"]
miss = [n for n in nums if n not in out]
print("数字清单缺失:", miss or "无")
if len(sents) == 52 and 1440 <= total <= 1520 and not miss:
    P.write_text(out, encoding="utf-8")
    print("写入 OK（预计 TTS ≈ %.0fs）" % (total * 330.72 / 1551))
else:
    print("!! 未过自检，不写入")
    sys.exit(1)
