# -*- coding: utf-8 -*-
"""《专业效果图》课程教学纲要生成器 v1.0（llmapi astra6.3 高推理）
3 段调用（Ⅰ+Ⅱ / Ⅲ / Ⅳ+后记+待查核）→ 拼合成 专业效果图_课程教学纲要_v1.md
用法: python _outline_gen.py            # 全部生成
      python _outline_gen.py 2          # 只重跑第 2 段
"""
import re, sys, json, time
from pathlib import Path

BASE = Path(__file__).resolve().parent
CH_DIR = BASE / '_chapters'
OUT = BASE / '_outline_parts'
FINAL = BASE / '专业效果图_课程教学纲要_v1.md'
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
from pipeline import llm  # noqa: E402

ENDPOINT = 'astra_llmapi'
BANNED = ['综上', '由此可见', '所谓', '具有重要意义', '高级感', '氛围感', '氛围', '视觉冲击力',
          '考研', '入职', '毋庸置疑', '不言而喻', '赋能', '闭环', '抓手', '教学假设', '须核验', '已核实']

FACTS = """课程身份（事实核实 v1 冻结）：14731 专业效果图｜环境艺术设计（专科 550106）｜专业核心课（计划序号 9，与 14733 专业制图并列）｜6 学分｜课程评价按学校教学安排组织；本册为线上教学范围的自编教材，不引用任何地区性教学要求或指定教材版本（与 14733 同口径）。
课程定位：103 专科环艺课程链里 14733 专业制图的下一环——把画得对的图，画得像、画得动人。能力落点"画得像、说得清"：从一套施工图出发，选视角、起透视、铺光影、上材质、成图排版，交出能拿去汇报的效果图。
教学主线：手绘快速表现（马克笔＋彩铅）；计算机渲染名词可提及、不作起点不强制。作业链 CP1—CP6（每份含一张错例对照）；线上实践 12 张交互卡 XGT-L01—L12（一章一卡，已上线 8861 /xgtlab/）。
冻结案例：青禾巷 17 号工作室（净 5600×4500＝25.20 ㎡、净高 2600、吊顶 2400、南窗 1800×1400 台 900）——14733 制图课交的施工图就是本课输入；对照对象＝一层小开间（净 6000×4000＝24.00 ㎡、切角 1200×1200、φ1200 采光罩）。"""


def chapter_brief():
    parts = []
    for n in range(1, 13):
        p = sorted(CH_DIR.glob('ch%02d_*.md' % n))[0]
        t = p.read_text(encoding='utf-8')
        title = t.splitlines()[0].lstrip('# ').strip()
        m = re.search(r'## 本章小结\n\n(.{60,400}?)\n', t, re.S)
        summ = re.sub(r'\s+', '', m.group(1)) if m else ''
        parts.append(f'- {title}｜小结摘句：{summ[:160]}')
    return '\n'.join(parts)


COMMON = f"""{FACTS}

【读本 12 章与小结摘句】
{chapter_brief()}

【全书结构（冻结）】三篇：认知篇（第 1—4 章：认职能·备工具·立一点·转两点）／表现篇（第 5—8 章：画圆影网格·从图起线稿·分光与黑白灰·定色彩调子）／成图篇（第 9—12 章：画六种材质·练马克笔·收成稿与焦点·汇报与交图）。
【口径硬约束】只用简体中文；禁用词：{'、'.join(BANNED)}（一个都不能出现）；数字只用上述冻结口径；不出现任何软件名与界面、真实品牌、真实人名；不写"教学常用值"四字连用（改说"教学设定或通行取值"）；每处判断都落到读本可指认的依据（章号）。
"""


def spec_1():
    return """请写《专业效果图（14731）课程教学纲要（自编 · 线上教学版 v1.0）》的前两大部（全文 Markdown，标题层级用 ## 与 ###）：

## Ⅰ 课程性质与课程目标
### 一、课程性质和特点
### 二、课程目标（按"描述—解释—分析—应用（判读）—应用（绘制决策）—评价—综合"七级写，每级 2—4 行）
### 三、与相关课程的联系与区别（往前接 14733 专业制图，往后接 14236/13898 与 14426/09429；与 01150 效果图表现技法、13809 计算机设计软件运用分线）
### 四、课程的重点和难点（重点按三篇各 1—2 条；难点写学生真实易错处——透视缩放、影长方向、配色账错位、遍数与档位配错）
### 五、教材编写口径（一般教学要求＋线上教学特点：演示可暂停、任务卡双版、提交走线上回传；先修＝14733 的施工图）

## Ⅱ 学习目标与能力层次
### 一、四个能力层次（识记／领会／简单应用／综合应用，各配本课真实例子）
### 二、学习目标与承载（章 × 目标 × 承载体：读本小节／手册栏目／线上交互卡 XGT-Lxx／作业 CP）
### 三、实践能力的训练通道（CP1—CP6 作业链＋12 张线上交互卡＋阶段练习卷，怎么互相接力）

体例：面向接手教师可直接执行；总长 4200—5200 字；开头加一行"> 适用／课程／编制口径"引言块；课程目标七级每级 3—5 行；"联系与区别"里每门相邻课程写 2—4 行。直接从 `## Ⅰ` 开始输出，不要任何开场白。"""


def spec_2():
    return """请写《专业效果图（14731）课程教学纲要（自编 · 线上教学版 v1.0）》第三大部（全文 Markdown）：

## Ⅲ 课程内容与学习要求
### 3.1 认知篇（ch01—ch04）
### 3.2 表现篇（ch05—ch08）
### 3.3 成图篇（ch09—ch12）

每一篇内：先一段"篇章定位"（80—150 字），然后一张表：| 章 | 章名 | 建议学时 | 内容要点 | 学习要求（能做什么） | 作业对接 |
- 12 章每章一行；建议学时写区间（如 6—8 学时，含线上演示与当堂过闸；不写全课总学时承诺，注明按学校教学安排执行）。
- 内容要点 3—5 条顿号连接（只用读本真实内容与冻结数值）；学习要求用"能……"句式（对应能力层次）；作业对接写 CP 编号或 XGT 卡号或阶段练习卷。
- 表后每章补 4—6 行"本章交付判据"（怎么判断这章学到位——判读顺序、算账闭合、图面判据、常见错例对照点）。
总长 5000—6200 字（12 章每章行内容要点写足 4—6 条）。直接从 `## Ⅲ` 开始输出，不要任何开场白。"""


def spec_3():
    return """请写《专业效果图（14731）课程教学纲要（自编 · 线上教学版 v1.0）》第四大部与收尾（全文 Markdown）：

## Ⅳ 教学实施建议
### 一、体例说明（读本每章十二部件怎么用：开篇故事、要解决什么、六个设问小节、线上演示走查、算给你看、先例卡、想一想、双版任务卡、小结、尾注）
### 二、教材与配套件（读本 v1.0＋配图 96 幅＋教师手册（总纲＋12 章六栏）＋线上实践 12 卡 XGT-L01—L12＋练习题库 240 题＋阶段练习卷 A——各自用途与指向）
### 三、学习顺序与方法建议（先读后画、每章过闸、错例对照法、40 分钟时间盒练法）
### 四、线上教学组织建议（直播演示可暂停点位、录播切片与交互卡的配合、作业拍照上传与回传口径）
### 五、学习反馈建议（三级反馈：卡内即时反馈→作业批阅要点→阶段练习卷定位；教师手册栏目的使用）

## 编写后记（400—600 字：本纲要与读本/手册/题库的关系，编制日期 2026-12-20）
## 编写待查核清单（6—9 条：学时分配按学校安排待定、透视术语以现行标准与实际作图检验为准等"待查核"性质条目）

总长 3600—4400 字；五个小节各写 8—14 行。直接从 `## Ⅳ` 开始输出，不要任何开场白。"""


SPECS = [spec_1, spec_2, spec_3]


def call_llm(system, user):
    msgs = [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]
    last = None
    for attempt in range(3):
        t0 = time.time()
        try:
            content, usage = llm.call(ENDPOINT, msgs, max_tokens=65536, effort='high')
            return content, usage, round(time.time() - t0, 1)
        except Exception as e:  # noqa: BLE001
            last = e
            print(f'  第{attempt + 1}次失败: {repr(e)[:160]}', flush=True)
            time.sleep(20)
    raise RuntimeError(f'通道失败: {last!r}')


def main():
    only = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    OUT.mkdir(exist_ok=True)
    SYSTEM = '你是《专业效果图（14731）》的课程教学纲要编写者。只输出纲要正文 Markdown，不写解释与开场白。' \
             '判断全部落在给定事实内，不自造数字与政策。'
    for i, spec in enumerate(SPECS, 1):
        dst = OUT / f'part{i}.md'
        if only and i != only:
            continue
        if dst.exists() and not only:
            print(f'part{i} 已存在，跳过', flush=True)
            continue
        content, usage, secs = call_llm(SYSTEM, COMMON + '\n' + spec())
        dst.write_text(content.strip() + '\n', encoding='utf-8')
        with (OUT / '_log.jsonl').open('a', encoding='utf-8') as f:
            f.write(json.dumps({'part': i, 'secs': secs,
                                'usage': usage.get('usage') if isinstance(usage, dict) else usage},
                               ensure_ascii=False) + '\n')
        bad = [w for w in BANNED if w in content]
        print(f'part{i}: {secs}s {dst.stat().st_size} B 禁词命中={bad}', flush=True)
    # 拼合
    head = ('# 专业效果图（14731）课程教学纲要（自编 · 线上教学版 v1.0）\n\n'
            '> **适用**：环境艺术设计（专科，专业代码 550106）｜专业核心课｜6 学分\n'
            '> **课程**：14731 专业效果图｜课程评价按学校教学安排组织｜当前建设范围：线上教学部分\n'
            '> **编制日期**：2026-12-20\n'
            '> **依据**：①课程身份事实核实 v1（只写能指到出处的教学事实）；②自编读本 v1.0（12 章·96 配图）与教师手册；'
            '③线上教学特点（演示可暂停·任务卡双版·线上回传）。\n'
            '> **性质声明**：本纲要为自编教学纲要，供线上教学组织、练习与学习反馈使用；不绑定任何地区性教学要求或外部评价口径。\n\n---\n\n')
    body = '\n\n'.join((OUT / f'part{i}.md').read_text(encoding='utf-8').strip() for i in (1, 2, 3))
    FINAL.unlink(missing_ok=True)
    FINAL.write_text(head + body + '\n', encoding='utf-8')
    print('拼合 →', FINAL.name, FINAL.stat().st_size, 'B', flush=True)


if __name__ == '__main__':
    main()
