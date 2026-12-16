# -*- coding: utf-8 -*-
"""《室内环境设计初步》题库生成器 v1.0（sol 高推理）
用法: python _qbank_gen.py <章号> <0|1>
      b0 → 单选 8 ＋ 多选 3；b1 → 判断 2＋名词解释 2＋简答 2＋实操 3
读: chNN_*.md → 拼 prompt → sol(effort=high) → 解析题目 → _qbank/chNN_bN.md
"""
import re, sys, json, time
from pathlib import Path

BASE = Path(r'D:\AI-Teaching-Assistant\output\室内环境设计初步')
OUT = BASE / '_qbank'
LOG = OUT / '_gen_log.jsonl'
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
from pipeline import llm  # noqa: E402

EXCLUDE_WORDS = '综上、由此可见、所谓、具有重要意义、高级感、氛围感、氛围、视觉冲击力、考研、入职、毋庸置疑、不言而喻、赋能、闭环、抓手'

SYSTEM = f"""你是浙江省自考《室内环境设计初步（03820，实践课）》的命题老师。你只输出题目正文，不写解释、不写开场白。

硬规则：
1. 全部题目必须严格取自给定读本原文：用词、数值、判断口径与读本一致；读本没有的数字不得自造；读本标为"教学假设"的数据（青禾巷 89.4㎡、34 座、25 万元、45 天等）可在题干中使用，并当作本题给定条件。
2. 单选题 4 个选项 A—D，仅 1 个正确；干扰项要像真的（常见误读），不写明显荒谬项。选项行写 `A. …　B. …　C. …　D. …` 或每项一行，二选一，全章统一。
3. 多选题 4—5 个选项，正确答案 2—4 个（不给"以上都对"）。判断题题干 30—60 字，答案是"对"或"错"；错题必须在答案后指明错在哪。
4. 名词解释（答案为 2—3 句，60—120 字）；简答题（答案 3—5 条要点，分条写 ①②③④）；实操题（计算题给算式与过程＋结论＋单位；作图题写清图名、比例、要标的三项；案例分析给 150—250 字情境，再问 2—3 小问，答案给要点与分值倾向）。
5. 每题末尾固定四行标注：
【答案】…
【层次】识记/领会/应用
【难度】易/较易/较难/难
【依据】读本 chN·节号（如 读本 ch4·4.3）
6. 禁用词（一个都不能出现）：{EXCLUDE_WORDS}
7. 只用简体中文；不出现真实品牌、型号、真实项目、真实人名。
8. 不要重复读本"想一想"里的原题；可改写、可换角度。
9. 题目难度分布：易 30%／较易 40%／较难 20%／难 10%。
10. 只输出要求的题目，严格按下列小标题分段，题号用 `N-M.`（N＝章号）。"""


def chapter_text(n):
    p = sorted(BASE.glob('ch%02d_*.md' % n))[0]
    t = p.read_text(encoding='utf-8')
    # 去掉配图位规划表，减少无关内容
    t = re.sub(r'## 配图位规划[\s\S]*$', '', t)
    return p.name, t


def build_prompt(n, batch, fname, text):
    if batch == 0:
        spec = """请按下面 2 个小标题写 11 道题（题号 {n}-1 到 {n}-11）：
#### 一、单项选择题（8 题，题号 {n}-1 — {n}-8）
#### 二、多项选择题（3 题，题号 {n}-9 — {n}-11）"""
    else:
        spec = """请按下面 4 个小标题写 9 道题（题号 {n}-12 到 {n}-20）：
#### 三、判断题（2 题，题号 {n}-12 — {n}-13）
#### 四、名词解释（2 题，题号 {n}-14 — {n}-15）
#### 五、简答题（2 题，题号 {n}-16 — {n}-17）
#### 六、计算、作图与案例分析题（3 题，题号 {n}-18 — {n}-20）"""
    spec = spec.format(n=n)
    return f"""下面是《室内环境设计初步》第 {n} 章读本原文（{fname}）。请据此命制本章题库的一批题目。

{spec}

补充要求：
- 覆盖本章各节（1.1—1.6 或对应节），不要都堆在同一节；每题【依据】给出对应节号。
- 本章的实操类题目要能"动笔"：{hint(n)}
- 直接从小标题开始输出，不要写"以下是题目"之类的话。

【读本原文】
{text}
"""


def hint(n):
    return {
        1: '走查七项必量尺寸、七要素归类、五个误区辩析',
        2: '任务书五问落成表、测量记录单七项数值的处理、三套数冲突时的取舍',
        3: '泡泡图到分区、面积账反算通道、四条动线冲突排查',
        4: '排桌账（面积、桌距、排距算座位数）、通道被家具挤占的校核、无障碍回转',
        5: '地面排砖与损耗、净高账（净高／梁底／吊顶）、界面分层与收口',
        6: '照度与灯具数量估算、回路划分、色温分区',
        7: '6:3:1 换算面积、色卡下单信息核对、灯光对颜色的影响',
        8: '家具数量与清单、点位与家具对应、净高与设备连环账',
        9: '选材表五列、损耗与数量、墙布四层模型、省钱边界',
        10: '软装预算（元/㎡＋机动）、陈设五类归类、绿化维护条件',
        11: '图签与比例核对、六张图分工、材料板与汇报三句话',
        12: '25 万元四类分配、自检清单、评图三问与修改说明',
    }.get(n, '结合本章核心概念做一次小型校核')


def call_sol(prompt):
    msgs = [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': prompt}]
    last = None
    for model in ('sol', 'solapi', 'sol'):
        t0 = time.time()
        try:
            content, usage = llm.call(model, msgs, max_tokens=65536, effort='high')
            return content, usage, model, round(time.time() - t0, 1)
        except Exception as e:  # noqa: BLE001
            last = e
            print(f'  {model} 失败: {repr(e)[:160]}', flush=True)
            time.sleep(5)
    raise RuntimeError(f'sol 通道全失败: {last!r}')


def main():
    n = int(sys.argv[1]); batch = int(sys.argv[2])
    OUT.mkdir(parents=True, exist_ok=True)
    fname, text = chapter_text(n)
    prompt = build_prompt(n, batch, fname, text)
    print(f'ch{n:02d} b{batch}: {fname} 字数 {len(text)}', flush=True)
    content, usage, model, secs = call_sol(prompt)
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
