# -*- coding: utf-8 -*-
"""103 教材审计电池：python _audit.py ch01_xxx.md [...]"""
import sys, re, os

BANNED = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围",
          "视觉冲击力", "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]
PEOPLE = ["江晓白", "程野", "闻笛", "高老师", "周慧兰", "郑师傅", "老曹"]
PARTS = ["开篇故事", "本章要解决什么", "设计实训走查", "算给你看", "先例卡",
         "想一想", "实践任务卡", "本章小结", "尾注", "配图位规划"]

sys.stdout.reconfigure(encoding="utf-8")

def audit(path):
    t = open(path, encoding="utf-8").read()
    nonws = len(re.sub(r"\s", "", t))
    body = t
    rows = []
    rows.append(f"file: {os.path.basename(path)}")
    rows.append(f"  非空白字符: {nonws}")
    bad = [b for b in BANNED if b in body]
    rows.append(f"  禁语命中: {bad if bad else '0'}")
    ppl = {p: body.count(p) for p in PEOPLE}
    rows.append(f"  七人: {ppl}  在场={sum(1 for v in ppl.values() if v>0)}/7")
    secs = re.findall(r"^## (\d+)\.(\d+)", body, flags=re.M)
    if not secs:
        secs = re.findall(r"^## (\d+)\.(\d+)", body, flags=re.M)
    # 设问小节: ## X.Y ...  统计各节字符
    parts_txt = re.split(r"^## ", body, flags=re.M)
    sec_chars = {}
    for p in parts_txt:
        m = re.match(r"(\d+)\.(\d+)\s", p)
        if m:
            key = f"{m.group(1)}.{m.group(2)}"
            sec_chars[key] = len(re.sub(r"\s", "", p))
    total_sec = sum(sec_chars.values())
    rows.append(f"  设问小节: {len(sec_chars)} 节, 合计 {total_sec} 字符, 每节: {sec_chars}")
    missing = [x for x in PARTS if x not in body]
    rows.append(f"  部件缺失: {missing if missing else '无'}")
    rows.append(f"  错在哪: {body.count('错在哪')}")
    rows.append(f"  算例节: {body.count('算给你看')}")
    rows.append(f"  先例卡: {body.count('先例卡')}")
    rows.append(f"  任务卡: {body.count('实践任务卡')}")
    rows.append(f"  图位行: {len(re.findall(r'fig-\d+-\d+', body))}")
    for tag in ["教学假设", "教学常用值", "须核验", "已核实"]:
        c = body.count(tag)
        if c:
            rows.append(f"  ⚠ 正文口径字样 '{tag}': {c}")
    return "\n".join(rows), nonws

if __name__ == "__main__":
    for p in sys.argv[1:]:
        out, _ = audit(p)
        print(out)
        print("-" * 40)
