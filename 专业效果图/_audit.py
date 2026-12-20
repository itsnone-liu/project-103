# -*- coding: utf-8 -*-
"""103 教材审计电池（专业效果图 14731）：python _audit.py _chapters/ch01_*.md [...]

差异于专业制图版（14733）：
- 部件 9 = 实践任务卡双版（手绘表现版 + 线上提交版）→ 双版计数检查
- 冻结数字增加 14731 效果图口径包（视高 1500/视距 4200/成角 30-60/2440/2800）
- 主对象 A 数字复用 14733 冻结包（只引不改）
"""
import sys, re, os

BANNED = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围",
          "视觉冲击力", "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]
EXTERNAL = ["浙江", "上海", "甘肃", "考试", "考场", "真题", "考纲", "大纲", "评分点",
            "卷面", "试卷", "样卷", "自考", "统考", "主考", "考试院", "四开", "444", "597"]
# 注：14733（专业制图）是本课合法跨课引用（案例复用包），不作外部口径拦。
PEOPLE = ["江晓白", "程野", "闻笛", "高老师", "周慧兰", "郑师傅", "老曹"]
PARTS = ["开篇故事", "本章要解决什么", "线上演示走查", "算给你看", "先例卡",
         "想一想", "实践任务卡", "手绘表现版", "线上提交版", "本章小结", "尾注",
         "配图位规划"]
# 冻结数字：出现即须口径一致（复用 14733 主对象包 + 14731 效果图口径包）
FROZEN = ["5600", "4500", "25.20", "2600", "2400", "240", "120", "900", "2100",
          "1800", "1400", "1200", "280", "160", "1000", "6000", "4000", "24.00",
          "1500", "4200", "2440", "2800"]

sys.stdout.reconfigure(encoding="utf-8")


def audit(path):
    t = open(path, encoding="utf-8").read()
    nonws = len(re.sub(r"\s", "", t))
    body = t
    rows = []
    rows.append(f"file: {os.path.basename(path)}")
    rows.append(f"  非空白字符: {nonws}  (窗 12000—17000)")
    bad = [b for b in BANNED if b in body]
    rows.append(f"  禁语命中: {bad if bad else '0'}")
    ext = [w for w in EXTERNAL if w in body]
    rows.append(f"  外部口径命中: {ext if ext else '0'}")
    ppl = {p: body.count(p) for p in PEOPLE}
    rows.append(f"  七人: {ppl}  在场={sum(1 for v in ppl.values() if v > 0)}/7")
    parts_txt = re.split(r"^## ", body, flags=re.M)
    sec_chars = {}
    for p in parts_txt:
        m = re.match(r"(\d+)\.(\d+)\s", p)
        if m:
            key = f"{m.group(1)}.{m.group(2)}"
            sec_chars[key] = len(re.sub(r"\s", "", p))
    total_sec = sum(sec_chars.values())
    need = max(8800, int(nonws * 0.55))
    rows.append(f"  设问小节: {len(sec_chars)} 节, 合计 {total_sec} 字符 (需 >= {need} = max(8800, 总字x55%)), 每节: {sec_chars}")
    missing = [x for x in PARTS if x not in body]
    rows.append(f"  部件缺失: {missing if missing else '无'}")
    rows.append(f"  错在哪: {body.count('错在哪')} (>=2)")
    rows.append(f"  算例节: {body.count('算给你看')} (=2)")
    rows.append(f"  先例卡: {body.count('先例卡')} (>=3)")
    rows.append(f"  任务卡: {body.count('实践任务卡')} (>=1)")
    rows.append(f"  双版-手绘表现版: {body.count('手绘表现版')} (>=1)")
    rows.append(f"  双版-线上提交版: {body.count('线上提交版')} (>=1)")
    rows.append(f"  演示点: {body.count('演示点')} (>=2)")
    rows.append(f"  图位行: {len(re.findall(r'fig-\d+-\d+', body))} (=8)")
    for tag in ["教学假设", "教学常用值", "须核验", "已核实"]:
        c = body.count(tag)
        if c:
            rows.append(f"  [!] 正文口径字样 '{tag}': {c}")
    # 冻结数字命中（供人工核对一致性）
    hits = sorted({n for n in FROZEN if n in body})
    rows.append(f"  冻结数字命中: {hits}")
    return "\n".join(rows), nonws


if __name__ == "__main__":
    for p in sys.argv[1:]:
        out, _ = audit(p)
        print(out)
        print("-" * 40)
