# -*- coding: utf-8 -*-
"""《模型制作》配图生成器 v1.0（astra 6.3 高推理）
用法: python _figs_gen.py <章号> <0|1>     # 0=前4幅 1=后4幅
读: _chapters/chNN_*.md 的《配图位规划》表 → 拼 prompt → astra(effort=high) → 解析 SVG → _figures/svg/
"""
import re, sys, os, json, time, glob
from pathlib import Path

BASE = Path(r'D:\AI-Teaching-Assistant\output\模型制作')
CH_DIR = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\103\模型制作\_chapters')
SVG_DIR = BASE / '_figures' / 'svg'
LOG = BASE / '_figures' / '_gen_log.jsonl'
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
from pipeline import llm  # noqa: E402

ROW_RE = re.compile(r'^\| (fig-(\d+)-(\d+)) \| ([^|]+?) \| (.+?) \| (.+?) \|$')

CYAN = ('#253736', '#3D5450', '#5B7370', '#8AA3A0')
BGS = ('#AFCBC6', '#D7E7E3', '#E4EFEC', '#F1F6F4')

SYSTEM = f"""你是《模型制作》教材的配图插画师（信息设计方向）。你只输出 SVG 矢量图，不输出解释文字。
硬规则：
1. 每幅图是独立完整 SVG：`<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1200" viewBox="0 0 1600 1200" font-family="Microsoft YaHei, PingFang SC, SimHei, sans-serif">`，白底 `<rect width="1600" height="1200" fill="#F1F6F4"/>` 或 `#ffffff`。
2. 配色只用：墨 #253736／#3D5450／#5B7370／#8AA3A0；青灰底 {('/'.join(BGS))}；点缀深青 #0E7C6B（只标正例/关键数）；警示红 #C0392B 只用于反例（"错在哪"）。不得出现其他色相、不得使用渐变滥调、不得用外部图片或外链、不得写 <script>。
3. 字号三级：标题 44（font-weight="bold"）／小节标题 28／正文 20；最小不低于 18。所有文字必须落在画布内，互不重叠；长句拆成多行。
4. 版式：左上写 `图 N-M`（如 图 1-1，字号 24，fill #8AA3A0）；主标题居中或左对齐，位于 y≈110；下方可用 1—4 个圆角卡片（stroke #AFCBC6 / fill #ffffff）分区；右下角写 `fig-01-01 · A类`（字号 18，fill #8AA3A0）。
5. B 类（流程与工序分解）必须含动作分步序号（步骤 1／2／3…）；B 类图内只落极简短标签（2—5 字，如「画线」「对角线检」），参数与数据不进图内，一律留给图注承载。
6. C 类（图版模拟）必须在图内加一行小字：`模拟图版，非实拍`；C 类按"像图纸/单据/样块板"的板面做，板面元素排布整齐。
7. 图中人物不画脸（圆头即可）；不出现真实品牌、型号、真实工程照片；不出现可辨识的真实项目。
8. 信息必须"一眼能读"：图形几何干净，箭头、尺寸线、标注齐全；数字用教材冻结值（见下表），不得自造。
9. 正文文字只用简体中文，术语与教材一致。禁止出现这些词：综上、由此可见、所谓、具有重要意义、高级感、氛围感、氛围、视觉冲击力、考研、入职、毋庸置疑、不言而喻、赋能、闭环、抓手。
输出格式（严格遵守）：对每一幅图，先写一行 `<<<FIG fig-NN-MM>>>`，紧接着完整 SVG，最后一行 `<<<END>>>`。不要输出任何其他内容。
"""

PARAMS = """【模型制作冻结参数（不得改动）】
三模一案（青禾巷）：甲模 1:100 地形研究模（底盘 400×240、底板 10 厚椴木、EPS 5 厚×3 层、建筑坐第二层削平、乔木 15 棵@64㎡/棵、灌木 40 丛、人 6、车 2、工时 16h、预算 40 元）；乙模 1:50 单体表现模（底盘 140×380、底板 5 厚木板、墙 5 厚 PVC、净高 64、对角线 321 容差 1、工时 8h、预算 100 元＝材料 60＋外协 40）；丙模 1:25 室内剖切表现模（主空间 240×300、墙 10 厚、净高 128、梁底 94、吊顶 104、吧台 144 长×44 高×12 深、两人桌 28×28×30、吧凳 18 高、比例人 68、工时 40h、预算 120 元）。
材料与胶：KT 板 5／10 厚；PVC 1／2／5 厚；椴木板 3／5；航模板 4；EPS 5 厚。胶粘剂——UHU 15 分钟、PVA 30 分钟、热熔胶 90 秒、502 十 10 秒；胶窗三档（10 秒／15 分／30 分）＋过夜档。
工具与工位：钩刀 2／0 度、精细手锯、240 与 400 目砂纸、镊子、刻度钢尺；工位 1200×600 三区（粗加工／精加工／待装区）；射灯位检漆。
外协：激光切割——乙模窗棂件 20 元 2 天；文件检查五项（比例/闭合/厚度/镜像/图层）。
拍摄：主光 45°/300＋描图纸；辅光 30°/420；轮廓光 135°/200；背景距 300—500；EV−0.3（夜景 −0.7）；白平衡锁 2700K；参照物三级（68 比例人／手／铅笔 175）。
六次作业链 CP1—CP6（CP6 无线上答辩）；线上交互卡 L01—L12（一章一卡）；考核＝过程 40%＋终期 60%。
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
    head = f"""请为《模型制作》第 {n} 章画 {len(part)} 幅教材配图（16:12，1600×1200）。

{PARAMS}
【本章小结摘句（语境）】
{summary}

【本批 4 幅规格（图号／类／内容／表达意图）】
"""
    for fid, cls, content, intent in part:
        head += f'- {fid}（{cls} 类）｜内容：{content}｜表达意图：{intent}\n'
    head += f"""
【类定义】A 概念示意（讲清一个原理）／B 流程与工序分解（步骤、画法、顺序；图内只落 2—5 字极简短标签）／C 图版模拟（平面图版、材料板、清单单据一类"像图纸"的模拟图版，须标"模拟图版，非实拍"）／F 数据图表（面积账、清单、尺寸图表、柱状对比）。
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
            # 2026-12-17 用户口径：astra6.3 必须走 llmapi.pro（astra_llmapi 通道），不走 codex 代理。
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
