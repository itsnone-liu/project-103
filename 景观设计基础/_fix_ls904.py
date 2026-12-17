# -*- coding: utf-8 -*-
"""_fix_ls904.py — ls-9-04 三处空格（句 16/42/54，正文墨迹 ~1.02%）：
1) 四条纪律卡只画在 s===13，补 s===15（句 16「再用四条纪律过一遍」）；
2) 价值观收束只到 s<=40，补 s===41（句 42「这就是要素篇的价值观」）；
3) 尾屏 ls-9-05 预告只画在 s===52，补 s===53（句 54）。"""
from pathlib import Path

p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\ls-9-04\code\index.html")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)


rep("""    if (s === 13) {
      drawPlan(110, 210, 1100, 600, {labels:true});""",
    """    if (s === 13 || s === 15) {
      drawPlan(110, 210, 1100, 600, {labels:true});""")

rep("""    if (s >= 38 && s <= 40) {""",
    """    if (s >= 38 && s <= 41) {""")

rep("""    if (s === 52) {
      rr(420,250,1080,380,32,C.card,C.ink4,3);""",
    """    if (s === 52 || s === 53) {
      rr(420,250,1080,380,32,C.card,C.ink4,3);""")

p.write_text(s, encoding="utf-8")
print("ok")
