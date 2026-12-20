# -*- coding: utf-8 -*-
"""《专业效果图》配图生成器 v1.1（astra 6.3 高推理 · llmapi.pro 直连；gpt 直连 8080 额度满时切换）
用法: python _figs_gen.py <章号> <0|1>     # 0=前4幅 1=后4幅
读: _chapters/chNN_*.md 的《配图位规划》表 → 拼 prompt → astra(effort=high) → 解析 SVG → _figures/svg/
"""
import re, sys, os, json, time
from pathlib import Path

BASE = Path(__file__).resolve().parent
CH_DIR = BASE / '_chapters'
SVG_DIR = BASE / '_figures' / 'svg'
LOG = BASE / '_figures' / '_gen_log.jsonl'
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
from pipeline import llm  # noqa: E402

ROW_RE = re.compile(r'^\| (fig-(\d+)-(\d+)) \| ([^|]+?) \| (.+?) \| (.+?) \|$')

# 通道：2026-12-20 用户令「换通道」→ llmapi.pro 直连 astra 6.3（gpt 直连 8080 五小时额度满）
ENDPOINT = 'astra_llmapi'

CYAN = ('#253736', '#3D5450', '#5B7370', '#8AA3A0')
BGS = ('#AFCBC6', '#D7E7E3', '#E4EFEC', '#F1F6F4')

SYSTEM = f"""你是《专业效果图》教材的配图插画师（信息设计方向）。你只输出 SVG 矢量图，不输出解释文字。
硬规则：
1. 每幅图是独立完整 SVG：`<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1200" viewBox="0 0 1600 1200" font-family="Microsoft YaHei, PingFang SC, SimHei, sans-serif">`，白底 `<rect width="1600" height="1200" fill="#F1F6F4"/>` 或 `#ffffff`。
2. 配色只用：墨 #253736／#3D5450／#5B7370／#8AA3A0；青灰底 {'/'.join(BGS)}；点缀深青 #0E7C6B（只标正例/关键数）；警示红 #C0392B 只用于反例（"错在哪"）。不得出现其他色相、不得使用渐变滥调、不得用外部图片或外链、不得写 <script>。
3. 字号三级：标题 44（font-weight="bold"）／小节标题 28／正文 20；最小不低于 18。所有文字必须落在画布内，互不重叠；长句拆成多行。
4. 版式：左上写 `图 N-M`（如 图 3-1，字号 24，fill #8AA3A0）；主标题居中或左对齐，位于 y≈110；下方可用 1—4 个圆角卡片（stroke #AFCBC6 / fill #ffffff）分区；右下角写 `fig-03-01 · A类`（字号 18，fill #8AA3A0）。
5. B 类（动作分解与绘制步骤）必须含动作分步序号（步骤 1／2／3…）；B 类图内只落极简短标签（2—5 字，如「立视平线」「定灭点」），参数与数据不进图内，一律留给图注承载。
6. C 类（图版模拟）必须在图内加一行小字：`模拟图版，非实拍`；C 类按"像图纸/图版版面"的板面做，板面元素排布整齐（可画图框线、标题栏格位、说明栏）。
7. 图中人物不画脸（圆头即可）；不出现真实品牌、型号、真实工程照片；不出现可辨识的真实项目；不出现任何软件界面截图。
8. 房间比例硬约束：南窗宽≈南墙宽的 2/5（1800/4500），窗台高≈南墙高的 1/3（900/2600），窗顶距顶≈1/25；家具按冻结尺寸比例画，不得把窗画满整面墙、不得把家具画成对称摆满。信息必须"一眼能读"：图形几何干净，箭头、尺寸线、标注齐全；透视与光向必须与冻结参数一致（视平线水平、灭点在视平线上、影朝北、光从南窗 45° 来）；数字用教材冻结值（见下），不得自造。
9. 正文文字只用简体中文，术语与教材一致。禁止出现这些词：综上、由此可见、所谓、具有重要意义、高级感、氛围感、氛围、视觉冲击力、考研、入职、毋庸置疑、不言而喻、赋能、闭环、抓手。
输出格式（严格遵守）：对每一幅图，先写一行 `<<<FIG fig-NN-MM>>>`，紧接着完整 SVG，最后一行 `<<<END>>>`。不要输出任何其他内容。
"""

PARAMS = """【专业效果图冻结参数（不得改动）】
主对象 A＝青禾巷 17 号工作室：净 5600×4500＝25.20㎡、净高 2600、吊顶 2400、层高 2800、梁底 2440、外墙 240、玻璃隔断 120、北门 900×2100（洞口中心距东墙 900）、南窗 1800×1400（窗台 900，居中）、东高窗 1200×1200（窗台 1400）、构造柱 240×240、工作台 1600×700（高 750）、书柜 2000×300（西墙）、圆桌 φ900（中心距南墙 2800）、椅 4（座高 450）、文件柜 900×400×1800（出画幅）、灯位 4、灯盘 0.24㎡。
副对象 B＝一层小开间：6000×4000＝24.00㎡、切角 1200×1200、φ1200 采光罩。
透视口径：视点在北墙内侧面中点、朝南看；画面线距南墙 1400；视距 4200；视高 1500；缩放＝4200÷到视点距离；南墙在图上 135×78（1:25）；视平线在近框地面线上 60mm、在南墙墙脚上 45mm；南窗 54×42、窗台 27、窗顶 69、墙垛 40.5、顶余 9；洞口进深≈7mm；工作台 55×24（缩放 0.86）；圆桌 54×15（缩放 1.50）；水平圆扁度 h÷D＝0.27（圆桌 54×15）。
两点透视：灭点 30°→主体 7274／图上 291mm，60°→2425／97mm，45°→168mm；量点 336／194（一面一量点）；真高线（墙上 1:25）1500→60、2400→96、2300→92、2100→84、2600→104、900→36、750→30、450→18；沿墙缩放 0.70／0.77。
光影口径：南窗日光 45° 斜入（光自南窗、影朝北）；影长＝物高（桌高 750→影 750）；日光三段 15／50／35，夜景 10／30／60；五档明度谱 5／10／50／30／5；光斑 900—2300（宽 1800）；暗带 29＋光斑 45＝74；光斑宽 58（图上 mm）。
色彩口径：背景／主体／点缀＝60／30／10（A3 主画区 400×260＝104,000 mm² → 62,400／31,200／10,400）；五档明度谱同上；暖冷对比只在主色与点缀之间。
材质口径：木 35／涂 35／玻 10／石 10／金 5／织 5（面积占比）；全材质遍数约 18 分钟。
马克笔口径：叠色 1 遍＝2—3 档、2 遍＝4 档、3 遍＝5 档（上限 3 遍）；留白≤3 处；成图时间盒 40 分钟＝线稿 15／铺底 15／加深收边 10（闸 15／30／40）；30 分钟版 10／12／8。
成稿口径：夜景光池半径 R≈2400×tan30°≈1400；单池 6.16㎡；四盏 24.6㎡≈98%（＝没有夜）／两盏 12.3㎡≈49%（有夜）；灯盘 0.24㎡≈1.9%；夜景窗压第 4 档、月光≤窗面积 1/10；一处最亮＋一处最细且相邻。
交付口径：A3 420×297，四周留边 15，内框 390×267；主图 260×267（2/3）＋辅助栏 130×133.5×2（各 1/6）；300dpi＝4961×3508；命名六段 `14731_CP6_姓名_成图日光_A3_300dpi.jpg`。
作业链 CP1—CP6；纸＝A4 复印纸／A3 马克纸；笔＝马克笔灰阶 3＋主色 3＋彩铅。
"""


def rows_of(n):
    path = sorted(CH_DIR.glob('ch%02d_*.md' % n))[0]
    txt = path.read_text(encoding='utf-8')
    rows = [(m.group(1), m.group(4).strip(), m.group(5), m.group(6))
            for m in (ROW_RE.match(l) for l in txt.splitlines()) if m]
    m = re.search(r'## 本章小结\n\n(.{80,600}?)\n\n', txt, re.S)
    summary = m.group(1).strip() if m else ''
    return rows, summary, path.name


def build_prompt(n, batch, rows, summary):
    part = rows[batch * 4:(batch + 1) * 4]
    head = f"""请为《专业效果图》第 {n} 章画 {len(part)} 幅教材配图（16:12，1600×1200）。

{PARAMS}
【本章小结摘句（语境）】
{summary}

【本批 4 幅规格（图号／类／内容／表达意图）】
"""
    for fid, cls, content, intent in part:
        head += f'- {fid}（{cls} 类）｜内容：{content}｜表达意图：{intent}\n'
    head += f"""
【类定义】A 概念示意（讲清一个原理：透视关系、光向、黑白灰、色彩面积、版面分区等）／B 流程操作（工具动作分解、绘制步骤分解、纠错对照；图内只落 2—5 字极简短标签，必须带步骤序号）／C 图版模拟（图框版面、成图版面、汇报页一类"像图纸"的模拟图版，须标"模拟图版，非实拍"）／F 数据图表（尺寸链账、面积账、遍数账、光池覆盖账）。
【本批要求】4 幅图风格统一（同一套卡片与字号体系）、各自信息完整；数字只用冻结值；若某幅讲反例，用警示红标出"错在哪"的对比项。
现在输出，格式：每幅 `<<<FIG fig-NN-MM>>>` + SVG + `<<<END>>>`。
"""
    return head, [p[0] for p in part]


def call_astra(prompt):
    msgs = [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': prompt}]
    last = None
    for attempt in range(3):
        t0 = time.time()
        try:
            content, usage = llm.call(ENDPOINT, msgs, max_tokens=65536, effort='high')
            return content, usage, ENDPOINT, round(time.time() - t0, 1)
        except Exception as e:  # noqa: BLE001
            last = e
            print(f'  {ENDPOINT} 第{attempt + 1}次失败: {repr(e)[:160]}', flush=True)
            time.sleep(8)
    raise RuntimeError(f'{ENDPOINT} 通道失败: {last!r}')


def main():
    n = int(sys.argv[1]); batch = int(sys.argv[2])
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    rows, summary, chfile = rows_of(n)
    if len(rows) != 8:
        print('配图位不是 8 幅:', len(rows)); sys.exit(2)
    prompt, ids = build_prompt(n, batch, rows, summary)
    print(f'ch{n:02d} batch{batch}: 生成 {ids}', flush=True)
    content, usage, model, secs = call_astra(prompt)
    svgs = re.findall(r'<svg[\s\S]*?</svg>', content)
    print(f'  模型={model} {secs}s 取到 SVG {len(svgs)}/{len(ids)}', flush=True)
    if len(svgs) != len(ids):
        (BASE / '_figures' / f'_raw_ch{n:02d}_b{batch}.txt').write_text(content, encoding='utf-8')
        print('  数量不符，原始输出已存 _raw 供检查'); sys.exit(3)
    for fid, svg in zip(ids, svgs):
        p = SVG_DIR / f'{fid}.svg'
        p.write_text(svg.strip() + '\n', encoding='utf-8')
        print('  写', p.name, len(svg), 'B', flush=True)
    with LOG.open('a', encoding='utf-8') as f:
        f.write(json.dumps({'ch': n, 'batch': batch, 'ids': ids, 'model': model, 'secs': secs,
                            'usage': usage.get('usage') if isinstance(usage, dict) else usage},
                           ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
