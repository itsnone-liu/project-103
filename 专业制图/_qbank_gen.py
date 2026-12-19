# -*- coding: utf-8 -*-
"""《专业制图》题库生成器 v1.0（llmapi astra6.3 高推理）
用法: python _qbank_gen.py <章号> <0|1>
      b0 → 单选 8 ＋ 多选 2（题号 N-1—N-10）
      b1 → 判断 2＋填空 2＋名词解释 2＋简答 2＋计算·案例·论述 2（题号 N-11—N-20）
读: _chapters/chNN_*.md → 拼 prompt → astra_llmapi(effort=high) → 解析 → _qbank/chNN_bN.md
本课特色：b1 批的"计算、案例与论述"里必须含一道**作图题**（按浙江/上海口径）。
"""
import re, sys, json, time
from pathlib import Path

BASE = Path(__file__).resolve().parent
CH_DIR = BASE / '_chapters'
OUT = BASE / '_qbank'
LOG = OUT / '_gen_log.jsonl'
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
from pipeline import llm  # noqa: E402

EXCLUDE_WORDS = '综上、由此可见、所谓、具有重要意义、高级感、氛围感、氛围、视觉冲击力、考研、入职、毋庸置疑、不言而喻、赋能、闭环、抓手'

SYSTEM = f"""你是浙江省自考《专业制图（14733，实践/作图课）》的命题老师。你只输出题目正文，不写解释、不写开场白。

硬规则：
1. 全部题目必须严格取自给定读本原文：用词、数值、判断口径与读本一致；读本没有的数字不得自造；读本冻结数据（主对象 A＝青禾巷 17 号二层文具工作室：净长 5600、净宽 4500、净面积 25.20㎡、净高 2600、吊顶跌级后 2400、外墙 240、内隔墙 120、门 900×2100、南窗 1800×1400（窗台高 900、窗顶 2300）、东窗 1200×1200（窗台高 1400）、构造柱 240×240、地面结构面 ±0.000／完成面 +20、顶面周边 +2600／中部 +2400、工作台 1600×700、书柜 2000×300、圆桌 φ900、文件柜 900×400×1800、灯位 4；副对象 B＝一层沿街小开间：净 6000×4000＝24.00㎡、净高 2600、外墙 240；楼梯：净宽 1000、10 级、踢面 160、踏面 280；制图规范：粗实线 0.7／中实线 0.5／细实线 0.25、图幅 A0 1189×841／A3 420×297／A4 210×297／四开 444×597、比例 1:100／1:50／1:20／1:10；数量口径：乳胶漆涂布率 12 ㎡/kg、损耗率 5%、地砖损耗率 8%）可在题干中使用，并当作本题给定条件。
2. 单选题 4 个选项 A—D，仅 1 个正确；干扰项要像真的（常见误读），不写明显荒谬项。选项行写 `A. …　B. …　C. …　D. …` 或每项一行，二选一，全章统一。
3. 多选题 4—5 个选项，正确答案 2—4 个（不给"以上都对"）。判断题题干 30—60 字，答案是"对"或"错"；错题必须在答案后指明错在哪。填空题一题一空，题干用"____"留空，【答案】填一个词、短语或带单位的数值（30 字内）。
4. 名词解释（答案为 2—3 句，60—120 字）；简答题（答案 3—5 条要点，分条写 ①②③④）；计算题给算式与过程＋结论＋单位（换算题先写除法再写结果）；论述题答案 300—400 字，按"判断＋理由与依据＋代价或边界"三段。
5. 每题末尾固定四行标注：
【答案】…
【层次】识记/领会/简单应用/综合应用
【难度】易/较易/较难/难
【依据】读本 chN·节号（如 读本 ch5·5.3）
6. 禁用词（一个都不能出现）：{EXCLUDE_WORDS}
7. 只用简体中文；不出现真实品牌、型号、真实项目、真实人名；**不出现任何软件名与界面**。
8. 不要重复读本"想一想"里的原题；可改写、可换角度。
9. 题目难度分布：易 30%／较易 40%／较难 20%／难 10%。
10. **本课是作图课**：涉及作图能力的一律按"文字化作答"出题——考判断依据、步骤顺序、尺寸链算式、线型职务、剖切位置、索引配对，不要求考生在纸上真画图（真画图是卷末作图题的事）。
11. 只输出要求的题目，严格按下列小标题分段，题号用 `N-M.`（N＝章号）。"""


def chapter_text(n):
    p = sorted(CH_DIR.glob('ch%02d_*.md' % n))[0]
    t = p.read_text(encoding='utf-8')
    t = re.sub(r'## 配图位规划[\s\S]*$', '', t)
    return p.name, t


def build_prompt(n, batch, fname, text):
    if batch == 0:
        spec = """请按下面 2 个小标题写 10 道题（题号 {n}-1 到 {n}-10）：
#### 一、单项选择题（8 题，题号 {n}-1 — {n}-8）
#### 二、多项选择题（2 题，题号 {n}-9 — {n}-10）"""
    else:
        spec = """请按下面 5 个小标题写 10 道题（题号 {n}-11 到 {n}-20）：
#### 三、判断题（2 题，题号 {n}-11 — {n}-12）
#### 四、填空题（2 题，题号 {n}-13 — {n}-14）
#### 五、名词解释（2 题，题号 {n}-15 — {n}-16）
#### 六、简答题（2 题，题号 {n}-17 — {n}-18）
#### 七、计算、案例与论述题（2 题，题号 {n}-19 — {n}-20）"""
    spec = spec.format(n=n)
    return f"""下面是《专业制图》第 {n} 章读本原文（{fname}）。请据此命制本章题库的一批题目。

{spec}

补充要求：
- 覆盖本章各节（{n}.1—{n}.6），不要都堆在同一节；每题【依据】给出对应节号。
- 本章的动笔类题目要能"算"：{hint(n)}
- 直接从小标题开始输出，不要写"以下是题目"之类的话。

【读本原文】
{text}
"""


def hint(n):
    return {
        1: '图纸职能判读与"三眼读图"顺序、原始图与草图与规范图的差别',
        2: '比例换算（图上量得×分母＝实际）、图幅与比例的配对、图框余量与标题栏字段',
        3: '三档线宽与构件的对应、同一构件在不同图上的线宽换算、尺规工具各自的职责',
        4: '三层尺寸链的闭合算式、定位尺寸与细分尺寸的分工、标注四要素与字高',
        5: '三等关系（长对正·高平齐·宽相等）的互检、由两视图推第三视图的推演',
        6: '斜二测 45° 与深度折半、正等测三轴系数 0.82、形体分析法三步',
        7: '剖面图与断面的定义差别、剖切符号编号规则、240 外墙断面构造层厚度分配',
        8: '跨图对数（层高→梁下→窗台高）、图纸组成与索引体系、施工说明的作用',
        9: '墙体定位与负形识图、面积核对式（净面积＋墙面积＝轴线外包面积）',
        10: '楼梯踏步数反算（10 级×160＝1600、踏面 280×10＝2800）、立面图标注项',
        11: '平面六图分工、地面与顶面标高账、动线净宽核算',
        12: '索引符号上下格配对、数量复算（涂布率与损耗率）、整幅排版与交图清单',
    }.get(n, '结合本章核心参数做一次小账')


def call_astra(prompt):
    msgs = [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': prompt}]
    last = None
    for model in ('astra_llmapi', 'solapi', 'astra_llmapi'):
        t0 = time.time()
        try:
            content, usage = llm.call(model, msgs, max_tokens=65536, effort='high')
            return content, usage, model, round(time.time() - t0, 1)
        except Exception as e:  # noqa: BLE001
            last = e
            print(f'  {model} 失败: {repr(e)[:160]}', flush=True)
            time.sleep(5)
    raise RuntimeError(f'astra_llmapi 通道全失败: {last!r}')


def main():
    n = int(sys.argv[1]); batch = int(sys.argv[2])
    OUT.mkdir(parents=True, exist_ok=True)
    fname, text = chapter_text(n)
    prompt = build_prompt(n, batch, fname, text)
    print(f'ch{n:02d} b{batch}: {fname} 字数 {len(text)}', flush=True)
    content, usage, model, secs = call_astra(prompt)
    keys = re.findall(r'^%d-(\d+)\.' % n, content, re.M)
    print(f'  模型={model} {secs}s 题号 {keys}', flush=True)
    (OUT / f'ch{n:02d}_b{batch}.md').write_text(content.strip() + '\n', encoding='utf-8')
    with LOG.open('a', encoding='utf-8') as f:
        f.write(json.dumps({'ch': n, 'batch': batch, 'model': model, 'secs': secs,
                            'nums': keys, 'chars': len(content),
                            'usage': usage.get('usage') if isinstance(usage, dict) else usage},
                           ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
