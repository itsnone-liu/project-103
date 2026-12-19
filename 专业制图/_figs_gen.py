# -*- coding: utf-8 -*-
"""《专业制图》配图生成器 v1.0（astra 6.3 高推理 · llmapi.pro 直连）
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

CYAN = ('#253736', '#3D5450', '#5B7370', '#8AA3A0')
BGS = ('#AFCBC6', '#D7E7E3', '#E4EFEC', '#F1F6F4')

SYSTEM = f"""你是《专业制图》教材的配图插画师（信息设计方向）。你只输出 SVG 矢量图，不输出解释文字。
硬规则：
1. 每幅图是独立完整 SVG：`<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1200" viewBox="0 0 1600 1200" font-family="Microsoft YaHei, PingFang SC, SimHei, sans-serif">`，白底 `<rect width="1600" height="1200" fill="#F1F6F4"/>` 或 `#ffffff`。
2. 配色只用：墨 #253736／#3D5450／#5B7370／#8AA3A0；青灰底 {'/'.join(BGS)}；点缀深青 #0E7C6B（只标正例/关键数）；警示红 #C0392B 只用于反例（"错在哪"）。不得出现其他色相、不得使用渐变滥调、不得用外部图片或外链、不得写 <script>。
3. 字号三级：标题 44（font-weight="bold"）／小节标题 28／正文 20；最小不低于 18。所有文字必须落在画布内，互不重叠；长句拆成多行。
4. 版式：左上写 `图 N-M`（如 图 1-1，字号 24，fill #8AA3A0）；主标题居中或左对齐，位于 y≈110；下方可用 1—4 个圆角卡片（stroke #AFCBC6 / fill #ffffff）分区；右下角写 `fig-01-01 · A类`（字号 18，fill #8AA3A0）。
5. B 类（动作分解与绘制步骤）必须含动作分步序号（步骤 1／2／3…）；B 类图内只落极简短标签（2—5 字，如「压线」「画界线」），参数与数据不进图内，一律留给图注承载。
6. C 类（图版模拟）必须在图内加一行小字：`模拟图版，非实拍`；C 类按"像图纸/单据/图框版面"的板面做，板面元素排布整齐（可画图框线、标题栏格位、图签栏）。
7. 图中人物不画脸（圆头即可）；不出现真实品牌、型号、真实工程照片；不出现可辨识的真实项目；不出现任何软件界面截图。
8. 信息必须"一眼能读"：图形几何干净，箭头、尺寸线、标注齐全；数字用教材冻结值（见下），不得自造。
9. 正文文字只用简体中文，术语与教材一致。禁止出现这些词：综上、由此可见、所谓、具有重要意义、高级感、氛围感、氛围、视觉冲击力、考研、入职、毋庸置疑、不言而喻、赋能、闭环、抓手。
输出格式（严格遵守）：对每一幅图，先写一行 `<<<FIG fig-NN-MM>>>`，紧接着完整 SVG，最后一行 `<<<END>>>`。不要输出任何其他内容。
"""

PARAMS = """【专业制图冻结参数（不得改动）】
主对象 A＝青禾巷 17 号二层文具工作室：净长 5600、净宽 4500、净面积 25.20㎡、净高 2600（梁下）、吊顶跌级后 2400、外墙厚 240、内隔墙 120、门 900×2100（洞口中心距东墙 900）、南窗 1800×1400（窗台高 900）、东窗 1200×1200（窗台高 1400）、构造柱 240×240、地面结构面 ±0.000／完成面 +20、工作台 1600×700、书柜 2000×300、圆桌 φ900、椅 4、文件柜 900×400×1800、灯位 4、插座 4、开关 2。
副对象 B＝一层沿街小开间：净长 6000、净宽 4000、净面积 24.00㎡、净高 2600、长方体＋1200×1200 前角切角＋φ1200 顶部采光罩（高 600）、南墙高窗 1200×600（窗台高 1800）、外墙 240。
楼梯：单跑直跑、净宽 1000、10 级、踢面 160、踏面 280（升高 1600）。
制图规范：线宽三档＝粗实线 0.7／中实线 0.5／细实线 0.25；图幅 A0 1189×841、A1 841×594、A2 594×420、A3 420×297、A4 210×297；比例系列 1:1—1:1000，平面图常用 1:100、立面 1:50、节点 1:20 或 1:10。
三套尺寸体系：净尺寸 5600×4500／轴线间距 5840×4740／外皮尺寸 6080×4980（两端各加半墙 120 或整墙 240）。
六次作业链 CP1—CP6；线上交互卡 L01—L12（一章一卡）；整幅作图采用 A3 420×297。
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
    head = f"""请为《专业制图》第 {n} 章画 {len(part)} 幅教材配图（16:12，1600×1200）。

{PARAMS}
【本章小结摘句（语境）】
{summary}

【本批 4 幅规格（图号／类／内容／表达意图）】
"""
    for fid, cls, content, intent in part:
        head += f'- {fid}（{cls} 类）｜内容：{content}｜表达意图：{intent}\n'
    head += f"""
【类定义】A 概念示意（讲清一个原理）／B 流程操作（工具动作分解、绘制步骤分解、纠错对照；图内只落 2—5 字极简短标签，必须带步骤序号）／C 图版模拟（图框版面、标题栏格位、图纸目录板一类"像图纸"的模拟图版，须标"模拟图版，非实拍"）／F 数据图表（尺寸链账、面积账、数量复算表、清单）。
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
            content, usage = llm.call('astra_llmapi', msgs, max_tokens=65536, effort='high')
            return content, usage, 'astra_llmapi', round(time.time() - t0, 1)
        except Exception as e:  # noqa: BLE001
            last = e
            print(f'  astra_llmapi 第{attempt + 1}次失败: {repr(e)[:160]}', flush=True)
            time.sleep(8)
    raise RuntimeError(f'astra_llmapi 通道失败: {last!r}')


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
