# -*- coding: utf-8 -*-
"""《室内环境设计初步》配图生成器 v1.0（sol 高推理）
用法: python _figs_gen.py <章号> <0|1>     # 0=前4幅 1=后4幅
读: chNN_*.md 的《配图位规划》表 → 拼 prompt → sol(effort=high) → 解析 SVG → _figures/svg/
"""
import re, sys, os, json, time, glob
from pathlib import Path

BASE = Path(r'D:\AI-Teaching-Assistant\output\室内环境设计初步')
SVG_DIR = BASE / '_figures' / 'svg'
LOG = BASE / '_figures' / '_gen_log.jsonl'
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
from pipeline import llm  # noqa: E402

ROW_RE = re.compile(r'^\| (fig-(\d+)-(\d+)) \| ([^|]+?) \| (.+?) \| (.+?) \|$')


def norm_cls(s):
    s = s.strip()
    if s in ('A', 'B', 'C', 'F'):
        return s
    if '模拟图版' in s or 'C 类' in s or 'C类' in s or '图版' in s:
        return 'C'
    if '地图' in s or '平面' in s or '图解' in s:
        return 'B'
    if '数据' in s or '图表' in s or '面积' in s or '饼图' in s:
        return 'F'
    if '示意' in s or '图解' in s:
        return 'A'
    return 'A'


# 两章《配图位规划》的"类"栏写的是中文语汇（示意／图解／模拟图版）而非字母，按语义归一，
# 并依 bible 配额（A≈40%／B≈30%／C≈15%／F≈15%）定档。
CLASS_FIX = {
    'fig-07-01': 'A', 'fig-07-02': 'A', 'fig-07-03': 'F', 'fig-07-04': 'C',
    'fig-07-05': 'A', 'fig-07-06': 'B', 'fig-07-07': 'B', 'fig-07-08': 'F',
    'fig-10-01': 'A', 'fig-10-02': 'B', 'fig-10-03': 'A', 'fig-10-04': 'F',
    'fig-10-05': 'A', 'fig-10-06': 'A', 'fig-10-07': 'B', 'fig-10-08': 'C',
}

CYAN = ('#253736', '#3D5450', '#5B7370', '#8AA3A0')
BGS = ('#AFCBC6', '#D7E7E3', '#E4EFEC', '#F1F6F4')

SYSTEM = f"""你是《室内环境设计初步》教材的配图插画师（信息设计方向）。你只输出 SVG 矢量图，不输出解释文字。
硬规则：
1. 每幅图是独立完整 SVG：`<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1200" viewBox="0 0 1600 1200" font-family="Microsoft YaHei, PingFang SC, SimHei, sans-serif">`，白底 `<rect width="1600" height="1200" fill="#F1F6F4"/>` 或 `#ffffff`。
2. 配色只用：墨 #253736／#3D5450／#5B7370／#8AA3A0；青灰底 {('/'.join(BGS))}；点缀深青 #0E7C6B（只标正例/关键数）；警示红 #C0392B 只用于反例（"错在哪"）。不得出现其他色相、不得使用渐变滥调、不得用外部图片或外链、不得写 <script>。
3. 字号三级：标题 44（font-weight="bold"）／小节标题 28／正文 20；最小不低于 18。所有文字必须落在画布内，互不重叠；长句拆成多行。
4. 版式：左上写 `图 N-M`（如 图 1-1，字号 24，fill #8AA3A0）；主标题居中或左对齐，位于 y≈110；下方可用 1—4 个圆角卡片（stroke #AFCBC6 / fill #ffffff）分区；右下角写 `fig-01-01 · A类`（字号 18，fill #8AA3A0）。
5. C 类（图版模拟）必须在图内加一行小字：`模拟图版，非实拍`。
6. 图中人物不画脸（圆头即可）；不出现真实品牌、型号、真实工程照片；不出现可辨识的真实项目。
7. 信息必须"一眼能读"：图形几何干净，箭头、尺寸线、标注齐全；数字用教材冻结值（见下表），不得自造。
8. 正文文字只用简体中文，术语与教材一致。禁止出现这些词：综上、由此可见、所谓、具有重要意义、高级感、氛围感、氛围、视觉冲击力、赋能、闭环、抓手。
输出格式（严格遵守）：对每一幅图，先写一行 `<<<FIG fig-NN-MM>>>`，紧接着完整 SVG，最后一行 `<<<END>>>`。不要输出任何其他内容。
"""

PARAMS = """【青禾巷冻结参数（不得改动）】
室内 89.4㎡（6000×14900 平面外轮廓，内墙厚 240）；外摆 30㎡；净高 3200；梁底 2350；吊顶完成面 2600；窗台 900；门洞 1500×2100；窗洞 5400×1500；主通道 1100；次通道 900；吧台长 3600／高 1100／深 600；卡座宽 600；桌 700×700；椅 450×450；坐高 450；桌高 750；外摆桌间距 750；排距 1800。
面积账：吧台 12.0＋卡座 18.0＋两人桌 24.0＋后厨 9.0＋储藏 4.0＋卫生间 5.0＋通道 17.4＝89.4㎡。
座位 34（吧台 6＋卡座 8＋两人桌 12＋外摆 8）。
装修预算 25 万元 ≈ 2,778 元/㎡（硬装 60%／设备 15%／家具 15%／软装 10%）；工期 45 天；软装 400 元/㎡ → 35,760 元。
六次作业链：一 ch1—2 调研包；二 ch3—4 泡泡图＋1:50 平面；三 ch5—6 界面＋灯位；四 ch7—8 配色＋家具清单；五 ch9—10 选材表＋软装清单；六 ch11—12 12 页 A3 方案册。CP1—CP6；考核 过程 40%＋终期 60%（方案册 45%＋汇报 15%）。
"""


def rows_of(n):
    path = sorted(BASE.glob('ch%02d_*.md' % n))[0]
    txt = path.read_text(encoding='utf-8')
    rows = [(m.group(1), CLASS_FIX.get(m.group(1), norm_cls(m.group(4))), m.group(5), m.group(6))
            for m in (ROW_RE.match(l) for l in txt.splitlines()) if m]
    # 本章小结首段，给模型语境
    m = re.search(r'## 本章小结\n\n(.{80,600}?)\n\n', txt, re.S)
    summary = m.group(1).strip() if m else ''
    return rows, summary, path.name


def build_prompt(n, batch, rows, summary):
    part = rows[batch * 4:(batch + 1) * 4]
    head = f"""请为《室内环境设计初步》第 {n} 章画 {len(part)} 幅教材配图（16:12，1600×1200）。

{PARAMS}
【本章小结摘句（语境）】
{summary}

【本批 4 幅规格（图号／类／内容／表达意图）】
"""
    for fid, cls, content, intent in part:
        head += f'- {fid}（{cls} 类）｜内容：{content}｜表达意图：{intent}\n'
    head += f"""
【类定义】A 概念示意（讲清一个原理）／B 流程操作（步骤、画法、顺序）／C 图版模拟（平面图版、材料板、配色板一类"像图纸"的模拟图版，须标"模拟图版，非实拍"）／F 数据图表（面积账、清单、尺寸图表）。
【本批要求】4 幅图风格统一（同一套卡片与字号体系）、各自信息完整；数字只用冻结值；若某幅讲反例，用警示红标出"错在哪"的对比项。
现在输出，格式：每幅 `<<<FIG fig-NN-MM>>>` + SVG + `<<<END>>>`。
"""
    return head, [p[0] for p in part]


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
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    rows, summary, chfile = rows_of(n)
    if len(rows) != 8:
        print('配图位不是 8 幅:', len(rows)); sys.exit(2)
    prompt, ids = build_prompt(n, batch, rows, summary)
    print(f'ch{n:02d} batch{batch}: 生成 {ids}', flush=True)
    content, usage, model, secs = call_sol(prompt)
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
