# -*- coding: utf-8 -*-
"""《模型制作》题库生成器 v1.0（llmapi astra6.3 高推理）
用法: python _qbank_gen.py <章号> <0|1>
      b0 → 单选 8 ＋ 多选 2（题号 N-1—N-10）
      b1 → 判断 2＋填空 2＋名词解释 2＋简答 2＋计算·案例·论述 2（题号 N-11—N-20）
读: _chapters/chNN_*.md → 拼 prompt → astra_llmapi(effort=high) → 解析 → _qbank/chNN_bN.md
"""
import re, sys, json, time
from pathlib import Path

BASE = Path(r'D:\AI-Teaching-Assistant\output\模型制作')
CH_DIR = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\103\模型制作\_chapters')
OUT = BASE / '_qbank'
LOG = OUT / '_gen_log.jsonl'
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
from pipeline import llm  # noqa: E402

EXCLUDE_WORDS = '综上、由此可见、所谓、具有重要意义、高级感、氛围感、氛围、视觉冲击力、考研、入职、毋庸置疑、不言而喻、赋能、闭环、抓手'

SYSTEM = f"""你是浙江省自考《模型制作（05420，笔试课）》的命题老师。你只输出题目正文，不写解释、不写开场白。

硬规则：
1. 全部题目必须严格取自给定读本原文：用词、数值、判断口径与读本一致；读本没有的数字不得自造；读本冻结的教学假设数据（青禾巷一案三模账：甲模 1:100 底盘 400×240mm 4h/40 元；乙模 1:50 外包 120×298mm 16h/90 元含外协窗棂 40 元；丙模 1:25 底盘 240×300mm 40h/120 元；胶窗 UHU 15min／PVA 30min／热熔 1min／502 10s；层高＝等高线间距×比例尺；主光 45°·距离300mm＋描图纸、辅光 30°·420mm、轮廓光 135°·200mm；EV−0.3（夜景 −0.7）；白平衡 2700K 等）可在题干中使用，并当作本题给定条件。
2. 单选题 4 个选项 A—D，仅 1 个正确；干扰项要像真的（常见误读），不写明显荒谬项。选项行写 `A. …　B. …　C. …　D. …` 或每项一行，二选一，全章统一。
3. 多选题 4—5 个选项，正确答案 2—4 个（不给"以上都对"）。判断题题干 30—60 字，答案是"对"或"错"；错题必须在答案后指明错在哪。填空题一题一空，题干用"____"留空，【答案】填一个词、短语或带单位的数值（30 字内）。
4. 名词解释（答案为 2—3 句，60—120 字）；简答题（答案 3—5 条要点，分条写 ①②③④）；计算题给算式与过程＋结论＋单位（换算题先写除法再写结果）；论述题答案 300—400 字，按"判断＋理由与依据＋代价或边界"三段。
5. 每题末尾固定四行标注：
【答案】…
【层次】识记/领会/简单应用/综合应用
【难度】易/较易/较难/难
【依据】读本 chN·节号（如 读本 ch4·4.3）
6. 禁用词（一个都不能出现）：{EXCLUDE_WORDS}
7. 只用简体中文；不出现真实品牌、型号、真实项目、真实人名。
8. 不要重复读本"想一想"里的原题；可改写、可换角度。
9. 题目难度分布：易 30%／较易 40%／较难 20%／难 10%。
10. 只输出要求的题目，严格按下列小标题分段，题号用 `N-M.`（N＝章号）。"""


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
    return f"""下面是《模型制作》第 {n} 章读本原文（{fname}）。请据此命制本章题库的一批题目。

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
        1: '三种工具账的工时与证据力对比、介入点选择',
        2: '选型格子与深度四定、一案三模工时预算账（甲 4h/40 元、乙 16h/90 元、丙 40h/120 元）',
        3: '比例换算（6000 外墙、750 进深、等高线层高公式）、公差账（0.5mm＝实地 25mm）',
        4: '开料单四列与损耗 10%、排程工时分配、读图三问',
        5: '工位四区布置、两档工具账（60 元/150 元）、事故三层归因',
        6: '胶窗排时（UHU 15min／PVA 30min／热熔 1min／502 10s）、裁切参数、V 槽折弯',
        7: '层高＝等高线间距×比例尺、叠层算层数与板厚、热丝参数',
        8: '外协决策账（窗棂一单 40 元、交期 3—5 天）、公差补偿、文件四规范',
        9: '胶粘矩阵四胶对四料、打磨序列 240—800、配景账（1:100 换算表香樟 80mm 冠、人 17mm；丙模 1:25 全×4）',
        10: '组装次序排序、验收三查、零点基准',
        11: '剖切位置取舍、1:25 家具参数、LED 供电与色温',
        12: '三灯位角度与瓦数、EV−0.3 与白平衡 2700K、十二项核对账',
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
