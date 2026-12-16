# -*- coding: utf-8 -*-
"""_ls_topic_check.py — 景观设计基础 topic 硬规格自检（句数/字数/六节/对证位/禁语）"""
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SEG = "ls-7-03"
p = ROOT / "runs" / SEG / f"topic-{SEG}.md"
t = p.read_text(encoding="utf-8")

# 口播稿：从 "## 口播稿" 起逐行编号
body = t.split("## 口播稿")[1]
lines = [l.strip() for l in body.splitlines() if re.match(r"^\d+\.\s", l.strip())]
texts = [re.sub(r"^\d+\.\s*", "", l) for l in lines]
nums = [int(re.match(r"^(\d+)\.", l).group(1)) for l in lines]
n = len(texts)
chars = sum(len(x) for x in texts)
chars_nopunct = sum(len(re.sub(r"[，。：；、？！—%（）\s]", "", x)) for x in texts)

print(f"句数={n} 首={nums[0]} 尾={nums[-1]} 连号={nums == list(range(1, n + 1))}")
print(f"字数(标点计)={chars}  字数(去标点)={chars_nopunct}")
print(f"每句平均字数={chars / max(n, 1):.1f}")
print("逐节字数：")
# 六节预算表
rows = re.findall(r"^\|\s*([一二三四五六])\s*([^\|]+?)\s*\|\s*(\d+)—(\d+)\s*\|\s*(\d+)—(\d+)\s*s\s*\|\s*(\d+)\s*\|", t, re.M)
print("  六节表行数=", len(rows))
for r in rows:
    a, b = int(r[2]), int(r[3])
    sec_chars = sum(len(x) for x in texts[a - 1:b])
    print(f"  {r[0]} 句{a}—{b} 预算{r[6]}字 实际{sec_chars}字 时间{r[4]}—{r[5]}s")

# 禁语
ban = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围", "视觉冲击力",
       "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]
hit = [w for w in ban if w in t]
print("禁语命中:", hit if hit else "无")
# 口播里的禁语（更严）
hit_spoken = [w for w in ban if any(w in x for x in texts)]
print("口播禁语命中:", hit_spoken if hit_spoken else "无")
# 关键数字锚
anchors = ["1200", "80", "6.7%", "0.85", "30.6", "0.3", "24", "6.6", "22%", "12.5", "10 到 20", "15.3",
           "15 毫米", "60 到 80", "盲管", "图 7-4", "图 7-5", "教学常用值", "须核验"]
miss = [a for a in anchors if a not in t]
print("数字/口径锚缺失:", miss if miss else "无")
print("下一段互链 ls-7-04:", "ls-7-04" in t)
