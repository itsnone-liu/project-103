# -*- coding: utf-8 -*-
"""《景观设计基础》（13898）题库生成器 v1.0（sol 高推理）
用法: python _qbank_gen.py <章号> <0|1>
      b0 → 单选 10 ＋ 判断 6（题号 N-1 — N-16）
      b1 → 填空 4 ＋ 解释 4 ＋ 简答 4 ＋ 论述 2（题号 N-17 — N-30）
读: _chapters/chNN_*.md → 拼 prompt → sol(effort=high) → 解析题目 → _qbank/chNN_bN.md
"""
import re, sys, json, time
from pathlib import Path

BASE = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\103\景观设计基础')
OUT = BASE / '_qbank'
LOG = OUT / '_gen_log.jsonl'
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
from pipeline import llm  # noqa: E402

EXCLUDE_WORDS = '综上、由此可见、所谓、具有重要意义、高级感、氛围感、氛围、视觉冲击力、考研、入职、毋庸置疑、不言而喻、赋能、闭环、抓手'

SYSTEM = f"""你是浙江省高等教育自学考试《景观设计基础（13898，专科·专业核心课·笔试闭卷）》的命题老师。你只输出题目正文，不写解释、不写开场白。

考试口径（必须遵守）：题型只有六种——单项选择题、判断题、填空题、解释题、简答题、论述题；能力层次四档——识记、领会、简单应用、综合应用；难度四档——易、较易、较难、难；闭卷 150 分钟、100 分、60 分及格、不许使用计算器。

硬规则：
1. 全部题目必须严格取自给定读本原文：用词、数值、判断口径与读本一致；读本没有的数字不得自造；读本标为"教学假设"的数据（青禾巷口三角地 960 ㎡、52 万元、45 天、44 座、12 盏、3 株香樟等）可在题干中使用，并当作本题给定条件。
2. 单项选择题 4 个选项 A—D，仅 1 个正确；选项各占一行（`A. ……` 换行 `B. ……`）；干扰项要像真的（常见误读），不写"以上都对/都不对"。
3. 判断题题干 30—60 字，答案是"对"或"错"；错题在【解析】里一句话指明错在哪。
4. 填空题：题干留空用 ＿＿＿＿ 标注，每题的【答案】按空序用顿号分隔；一题 1—2 空。
5. 解释题答案 2—3 句（60—120 字）；简答题答案 3—5 条要点，分条写 ①②③④；论述题答案给"论点＋展开＋结合案例"三段的要点提纲（200—300 字），并注明可用哪些章节的知识。
6. 每题末尾固定四行标注，顺序不可变：
【答案】…
【层次】识记／领会／简单应用／综合应用（四选一）
【难度】易／较易／较难／难（四选一）
【依据】读本 chN·节号（如 读本 ch5·5.3）
7. 禁用词（一个都不能出现）：{EXCLUDE_WORDS}
8. 只用简体中文；不出现真实品牌、真实人名、真实项目名；"青禾巷口三角地"是读本虚构案例，可用。
9. 不要重复读本"想一想"里的原题；可改写、可换角度，但答案必须在读本里找得到。
10. 层次分布参考：b0 单选以识记/领会为主、判断以识记/领会为主；b1 填空以识记/领会为主，解释以领会为主，简答以简单应用为主，论述以综合应用为主。
11. 只输出要求的题目，严格按下列小标题分段，题号用 `N-M.`（N＝章号，两位不补零）。"""


def chapter_text(n):
    p = sorted((BASE / '_chapters').glob('ch%02d_*.md' % n))[0]
    t = p.read_text(encoding='utf-8')
    t = re.sub(r'## 配图位规划[\s\S]*$', '', t)
    return p.name, t


def hint(n):
    return {
        1: '景观一词的三层意思、景观设计的定义与工作对象、与相关学科的关系、景观设计师在项目中的工作、先看人再画图、全书流程地图',
        2: '西方古典园林三张面孔、中国古典园林（虽由人作宛自天开）、工业城市与公园、现代景观三个转向、三角地上的历史（3 株香樟与 1960 年代水井）、时间轴记忆',
        3: '分类的意义、六类绿地任务对照、服务半径与尺度、三角地归类演示、专类与特殊类型、类型题辨析法',
        4: '自然协调、以人为本、可持续发展、保护和发展文化景观四原则、四闸走查（安全＞生态底线＞使用便利＞景观效果）、认知篇自检',
        5: '等高线与标高、坡度公式与体感、竖向设计平坡台、台阶与坡道（300×120—150 vs 1:12）、土方挖填就地账（24 m³）、断面团',
        6: '植物的作用、适地适树、季相、乔灌草三层结构、五种种植方式、种植设计与苗木表',
        7: '理水三型（静水动水落水）、亲水安全、雨水花园（80 ㎡、蓄深 0.3 m、24 m³）、水景全生命周期账、海绵口径、水的去处图',
        8: '园路四级（2.4/1.5/1.0/汀步 600×300）、线型为什么要曲线、游线环线、铺装与透水砖、踩线（改线省 2,940 元）、CP8 交卷',
        9: '坐憩与坐高 450、44 座账（28 固定＋16 活动）、照明 12 盏与 15—25 m 间距、标识与服务设施、小品分寸、设施清单',
        10: '四类图四个读者、制图规范六件套、草图三阶段与图解、五张分析图、方案表达、图面语言总账',
        11: '先查后画与先画后补、五阶段与检查点、调研五件事四种工具、立意与概念一句话、45 天工期与 55 人日、程序题答法',
        12: '六类场地三句共同的话、公园与广场（容量/集散）、居住区与庭院（共管/尺度）、道路与滨水（连续/水位）、三角地 52 万复盘、十二笔账与考点收口',
    }.get(n, '本章核心概念与数字')


def build_prompt(n, batch, fname, text):
    if batch == 0:
        spec = f"""请按下面 2 个小标题写 16 道题（题号 {n}-1 到 {n}-16）：
#### 一、单项选择题（10 题，题号 {n}-1 — {n}-10）
#### 二、判断题（6 题，题号 {n}-11 — {n}-16）"""
    else:
        spec = f"""请按下面 4 个小标题写 14 道题（题号 {n}-17 到 {n}-30）：
#### 三、填空题（4 题，题号 {n}-17 — {n}-20）
#### 四、解释题（4 题，题号 {n}-21 — {n}-24）
#### 五、简答题（4 题，题号 {n}-25 — {n}-28）
#### 六、论述题（2 题，题号 {n}-29 — {n}-30）"""
    return f"""下面是《景观设计基础》第 {n} 章读本原文（{fname}）。请据此命制本章题库的一批题目。

{spec}

补充要求：
- 覆盖本章各节，不要都堆在同一节；每题【依据】给出对应节号（如 读本 ch{n}·{n}.3）。
- 本章的命题重点：{hint(n)}。
- 论述题要与"简单应用/综合应用"层次相称：给一个情境（可用青禾巷口三角地或同类小场地），要求考生用本章＋前面章节的做法作答，并在答案里给出要点提纲与可引章节。
- 直接从小标题开始输出，不要写"以下是题目"之类的话。

【读本原文】
{text}
"""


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
