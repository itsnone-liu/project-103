# -*- coding: utf-8 -*-
"""《专业制图》跨章一致性审计：python _consistency.py
查：①冻结数字越界（正文出现冻结包之外的尺寸/面积）②术语口径漂移③人物行为一致性线索
"""
import re, sys, glob, os
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
CH_DIR = os.path.join(BASE, '_chapters')

# 冻结包允许出现的关键数字（主对象 A / 副对象 B / 规范件）
ALLOWED_NUMS = {
    # 主对象 A
    '5600', '4500', '25.20', '2600', '2400', '240', '120', '900', '2100', '1800',
    '1400', '1200', '750', '1600', '700', '2000', '300', '20', '0',
    # 副对象 B
    '6000', '4000', '24.00', '600',
    # 楼梯
    '1000', '160', '280', '10',
    # 三套尺寸体系（净／轴线／外皮）
    '5840', '4740', '6080', '4980',
    # 标高体系（结构面／完成面／顶面／推导净高）
    '2300', '2580', '2380', '2290', '2400', '2600',
    # 制图规范
    '0.7', '0.5', '0.25', '1189', '841', '594', '420', '297', '210',
    '385', '277', '180', '40',
    '100', '50', '20', '10', '1', '2', '3', '4', '5', '6', '7', '8', '9',
    '82', '45', '500', '35', '38', '95', '12', '11', '13', '14', '15', '16',
    '17', '18', '19', '21', '22', '23', '24', '25', '26', '27', '28', '29',
    '30', '31', '32', '33', '34', '36', '37', '40', '42', '44', '46', '48',
    '52', '55', '58', '60', '62', '65', '68', '70', '72', '75', '78', '80',
    '85', '88', '90', '92', '98', '106', '225', '245',
}
# 术语口径：应统一出现的说法（出现其一）
TERM_RULES = [
    ('净尺寸', ['净尺寸', '完成面到完成面']),
    ('轴线间距', ['轴线间距', '轴线']),
    ('线宽三档', ['0.7', '0.5', '0.25']),
    ('图幅', ['A3', 'A4', 'A0']),
    ('整幅排版', ['385', '277']),
    ('三等关系', ['长对正', '高平齐', '宽相等']),
    ('标注四要素', ['界线', '尺寸线']),
]

# 禁语
BANNED = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围",
          "视觉冲击力", "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]

# 口径字样（只允许尾注行）
TAGS = ["教学假设", "教学常用值", "须核验", "已核实"]

# 外部口径禁用词（学校自主考核、线上教学范围；不得出现地区名与外部考试口径）
EXTERNAL = ["浙江", "上海", "甘肃", "考试", "考场", "真题", "考纲", "大纲", "评分点",
            "卷面", "试卷", "样卷", "自考", "统考", "主考", "考试院", "四开", "444", "597"]


def main():
    files = sorted(glob.glob(os.path.join(CH_DIR, 'ch*.md')))
    print(f'章数 {len(files)}')
    # 1) 禁语、口径字样与外部口径词
    print('\n=== 禁语 / 口径字样 / 外部口径词 ===')
    for f in files:
        t = open(f, encoding='utf-8').read()
        bad = [b for b in BANNED if b in t]
        # 口径字样：尾注行之外
        body = t.split('## 尾注')[0] if '## 尾注' in t else t
        taghits = {k: body.count(k) for k in TAGS if body.count(k)}
        ext = [w for w in EXTERNAL if w in t]
        if bad or taghits or ext:
            print(f'  {os.path.basename(f)}: 禁语={bad or 0} 正文字样={taghits or 0} 外部口径={ext or 0}')
    # 2) 冻结数字越界
    # 真判据：出现"实物定义式"表述才判 FAIL——即数字紧跟在
    #   "墙厚/净长/净宽/净高/洞口宽/窗宽/门宽/房间尺寸" 等**定义性**词之后且带 =/＝，
    #   或出现在"墙 240""净长 5600"这类引号式定义中。
    # 推导中间量（加减乘除结果、等分值、定位距离、面积）一律只提示、不判 FAIL。
    DEF = re.compile(r'(墙厚|净长|净宽|净高|房间尺寸|洞口宽|窗宽|门宽|层高|梁下|台高|窗台高|桌面高|构造柱)\s*[=＝]?\s*$')
    NUMPAT = re.compile(r'(?<![\d.])(\d{4,5})(?![\d.%])')
    print('\n=== 疑似越界尺寸（4 位数，非冻结表） ===')
    for f in files:
        t = open(f, encoding='utf-8').read()
        body = t.split('## 尾注')[0]
        hard, soft = [], []
        for m in NUMPAT.finditer(body):
            n = m.group(1)
            if n in ALLOWED_NUMS:
                continue
            before = body[max(0, m.start() - 12):m.start()]
            after = body[m.end():m.end() + 12]
            if DEF.search(before) or re.match(r'\s*[×x]\s*\d{3,4}\s*(×|[，,。；;])', after):
                hard.append(n)
            else:
                soft.append(n)
        if hard:
            print(f'  [FAIL] {os.path.basename(f)}: 定义式数字 {sorted(set(hard))}')
        if soft:
            print(f'  [推导中间量·人工核] {os.path.basename(f)}: {sorted(set(soft))}')
    # 3) 术语覆盖
    print('\n=== 关键术语覆盖（章级） ===')
    for name, keys in TERM_RULES:
        hit = []
        for f in files:
            t = open(f, encoding='utf-8').read()
            if any(k in t for k in keys):
                hit.append(os.path.basename(f)[2:4])
        print(f'  {name}: {len(hit)} 章 → {"、".join(hit) if hit else "（无）"}')
    # 4) 人物在场
    print('\n=== 人物在场（章级） ===')
    PEOPLE = ['江晓白', '程野', '闻笛', '高老师', '周慧兰', '郑师傅', '老曹']
    for f in files:
        t = open(f, encoding='utf-8').read()
        cnt = {p: t.count(p) for p in PEOPLE}
        n = sum(1 for v in cnt.values() if v > 0)
        flag = '' if n >= 4 else '  ← 不足 4 人'
        print(f'  {os.path.basename(f)[2:4]}: 在场 {n}/7 {cnt}{flag}')
    # 5) 交互卡覆盖（12 张卡应各落一章）
    print('\n=== 交互卡覆盖 ===')
    card_ch = defaultdict(set)
    for f in files:
        t = open(f, encoding='utf-8').read()
        for m in re.findall(r'\bL(\d{2})\b', t):
            card_ch['L' + m].add(os.path.basename(f)[2:4])
    for i in range(1, 13):
        c = f'L{i:02d}'
        print(f'  {c}: {sorted(card_ch.get(c, [])) or "（缺）"}')
    # 6) 章节密度
    print('\n=== 各章密度 ===')
    for f in files:
        t = open(f, encoding='utf-8').read()
        n = len(re.sub(r'\s', '', t))
        parts = re.split(r'^## ', t, flags=re.M)
        sec = sum(len(re.sub(r'\s', '', p)) for p in parts if re.match(r'\d+\.\d+\s', p))
        pct = sec * 100 // max(n, 1)
        flag = '' if (sec >= 8800 and pct >= 55) else '  ← 密度不足'
        print(f'  {os.path.basename(f)[2:4]}: 总 {n} 设问 {sec} ({pct}%){flag}')


if __name__ == '__main__':
    main()
