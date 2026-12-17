# -*- coding: utf-8 -*-
"""103 教材审计电池（模型制作）：python _audit.py _chapters/ch01_*.md [...]

差异于景观版：
- 部件 5 = 工序演示走查（兼线上视频演示位脚本底稿）
- 部件 9 = 实践任务卡双版（线下动手版＋线上交互版）→ 新增双版计数检查
"""
import sys, re, os

BANNED = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围",
          "视觉冲击力", "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]
PEOPLE = ["江晓白", "程野", "闻笛", "高老师", "周慧兰", "郑师傅", "老曹"]
PARTS = ["开篇故事", "本章要解决什么", "工序演示走查", "算给你看", "先例卡",
         "想一想", "实践任务卡", "线下动手版", "线上交互版", "本章小结", "尾注",
         "配图位规划"]

sys.stdout.reconfigure(encoding="utf-8")

def audit(path):
    t = open(path, encoding="utf-8").read()
    nonws = len(re.sub(r"\s", "", t))
    body = t
    rows = []
    rows.append(f"file: {os.path.basename(path)}")
    rows.append(f"  非空白字符: {nonws}  (窗 12000—14000)")
    bad = [b for b in BANNED if b in body]
    rows.append(f"  禁语命中: {bad if bad else '0'}")
    ppl = {p: body.count(p) for p in PEOPLE}
    rows.append(f"  七人: {ppl}  在场={sum(1 for v in ppl.values() if v>0)}/7")
    parts_txt = re.split(r"^## ", body, flags=re.M)
    sec_chars = {}
    for p in parts_txt:
        m = re.match(r"(\d+)\.(\d+)\s", p)
        if m:
            key = f"{m.group(1)}.{m.group(2)}"
            sec_chars[key] = len(re.sub(r"\s", "", p))
    total_sec = sum(sec_chars.values())
    rows.append(f"  设问小节: {len(sec_chars)} 节, 合计 {total_sec} 字符 (≥8800), 每节: {sec_chars}")
    missing = [x for x in PARTS if x not in body]
    rows.append(f"  部件缺失: {missing if missing else '无'}")
    rows.append(f"  错在哪: {body.count('错在哪')} (≥2)")
    rows.append(f"  算例节: {body.count('算给你看')} (=2)")
    rows.append(f"  先例卡: {body.count('先例卡')} (≥3)")
    rows.append(f"  任务卡: {body.count('实践任务卡')} (≥1)")
    rows.append(f"  双版-线下动手版: {body.count('线下动手版')} (≥1)")
    rows.append(f"  双版-线上交互版: {body.count('线上交互版')} (≥1)")
    rows.append(f"  图位行: {len(re.findall(r'fig-\d+-\d+', body))} (=8)")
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
