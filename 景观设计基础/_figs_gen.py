# -*- coding: utf-8 -*-
"""《景观设计基础》配图生成器 v1.0（sol 高推理）
用法: python _figs_gen.py <章号> <0|1>     # 0=前4幅 1=后4幅
读: chNN_*.md 的《配图位规划》表 → 拼 prompt → sol(effort=high) → 解析 SVG → _figures/svg/
"""
import re, sys, os, json, time, glob
from pathlib import Path

BASE = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\103\景观设计基础')
SVG_DIR = BASE / '_figures' / 'svg'
LOG = BASE / '_figures' / '_gen_log.jsonl'
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
from pipeline import llm  # noqa: E402

ROW_RE = re.compile(r'^\| (fig-(\d+)-(\d+)) \| ([^|]+?) \| (.+?) \| (.+?) \|$')

# 章内《配图位规划》的类栏按初稿标注；依 bible §7 配额（A≈40%／B≈30%／C≈15%／F≈15%）
# 对 25 幅做归一：C 类＝"图版模拟"（记录单/卡片/图版/清单模板/月历，须标"模拟图版，非实拍"）。
CLASS_FIX = {
    # → C（图版模拟）
    'fig-01-05': 'C', 'fig-02-05': 'C', 'fig-03-05': 'C', 'fig-05-07': 'C',
    'fig-06-04': 'C', 'fig-07-08': 'C', 'fig-08-02': 'C', 'fig-08-08': 'C',
    'fig-09-04': 'C', 'fig-09-08': 'C', 'fig-10-05': 'C', 'fig-10-08': 'C',
    'fig-12-07': 'C',
    # → A（概念示意）
    'fig-03-03': 'A', 'fig-05-05': 'A', 'fig-07-03': 'A', 'fig-08-04': 'A',
    'fig-09-02': 'A', 'fig-10-02': 'A',
    # → B（流程操作）
    'fig-05-08': 'B', 'fig-07-05': 'B', 'fig-10-06': 'B',
    'fig-02-07': 'B', 'fig-05-03': 'B', 'fig-11-04': 'B',
}

CYAN = ('#253736', '#3D5450', '#5B7370', '#8AA3A0')
BGS = ('#AFCBC6', '#D7E7E3', '#E4EFEC', '#F1F6F4')

SYSTEM = f"""你是《景观设计基础》教材的配图插画师（信息设计方向）。你只输出 SVG 矢量图，不输出解释文字。
硬规则：
1. 每幅图是独立完整 SVG：`<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1200" viewBox="0 0 1600 1200" font-family="Microsoft YaHei, PingFang SC, SimHei, sans-serif">`，底 `<rect width="1600" height="1200" fill="#F1F6F4"/>` 或 `#ffffff`。
2. 配色只用：墨 #253736／#3D5450／#5B7370／#8AA3A0；青灰底 {('/'.join(BGS))}；点缀深青 #0E7C6B（只标正例/关键数）；警示红 #C0392B 只用于反例（"错在哪"）。不得出现其他色相、不得用渐变滥调、不得用外部图片或外链、不得写 <script>。
3. 字号三级：标题 44（font-weight="bold"）／小节标题 28／正文 20；最小不低于 18。所有文字必须落在画布内，互不重叠；长句拆成多行。
4. 版式：左上写 `图 N-M`（如 图 1-1，字号 24，fill #8AA3A0）；主标题位于 y≈110；下方用 1—4 个圆角卡片（stroke #AFCBC6 / fill #ffffff）分区；右下角写 `fig-01-01 · A类`（字号 18，fill #8AA3A0）。
5. C 类（图版模拟）必须在图内加一行小字：`模拟图版，非实拍`。
6. 图中人物不画脸（圆头即可）；不出现真实品牌、型号、真实工程照片；不出现可辨识的真实项目。
7. 信息必须"一眼能读"：图形几何干净，箭头、尺寸线、标注齐全；数字用教材冻结值（见下表），不得自造。
8. 正文文字只用简体中文，术语与教材一致。禁止出现这些词：综上、由此可见、所谓、具有重要意义、高级感、氛围感、氛围、视觉冲击力、赋能、闭环、抓手。
输出格式（严格遵守）：对每一幅图，先写一行 `<<<FIG fig-NN-MM>>>`，紧接着完整 SVG，最后一行 `<<<END>>>`。不要输出任何其他内容。
"""

PARAMS = """【青禾巷口三角地冻结参数（不得改动）】
场地 960 ㎡（东西 40 m×南北 24 m；西北角对东南角 03820 咖啡店，东侧青禾巷 6 m 巷，南侧文昌路斑马线 120 m 外）。
面积账：绿化 450＋雨水花园 80＋主园路 180＋次园路 70＋入口 60＋儿童角 100＋井角 20＝960 ㎡（绿化 47%／雨水 8%／硬质 45%）。
竖向：东南高 12.4 m、西北低 11.2 m，高差 1.2 m；坡长 17.4 m；台阶 300 宽×120—150 高；坡道 1:12→14.4 m；台阶 20.7 ㎡ vs 坡道 28.4 ㎡；土方 24 m³ 就地利用 300 元 vs 外运 3,360 元（省 3,060 元）。
植物：3 株香樟（冠幅 8 m、根区半径 5 m→约 220 ㎡ 覆盖／23%）；乔木定型投影 322 ㎡／绿地 450＝72%；坐憩区 90 ㎡ 遮荫 64 ㎡＝71%；种植土 109 m³；季相 10 树种×12 月；银杏 12 株十年 15,000 元 vs 乡土 4,020 元。
水：雨水花园 80 ㎡ 蓄深 0.3 m→24 m³；汇水 1,200 ㎡→来水 30.6 m³；溢流 6.6 m³；排空 12.5 mm/h；喷泉五年 14.5 万 vs 旱溪 2 万。
路：四级路宽 2.4／1.5／1.0／汀步 600×300；主园路 2400 mm×75 m＝180 ㎡／9,450 块／63,000 元（12.1%）；透水砖 350 元/㎡；踩线 20 m vs 斜边 14.4 m（省 5.6 m／28%）；改线建时省 2,940 元＋年省补植 1,920 元；3.5 m 消防道 +46%。
设施：坐高 450／深 450／靠背 350／坐宽 600／坐前净空 1.2 m；座位 44（28 固定＋16 活动）＝80 人×55%；密度 21.8 ㎡/座；座位造价 20,000 元（3.8%）；园灯 12 盏（环线 4／入口 3／儿童角 2／坐憩 2／井台 1），灯高 3—5 m、间距 15—25 m、3000 K、40,600 元（7.8%）、263 元/年；花钵 6 个 7,200 元＝0 座 vs 树池坐凳 5,600＋花钵 1,600＝6 座；井角 20 ㎡ 留白 8 ㎡（40%）。
图面：40 m×24 m 在 1:300 下＝133.3×80 mm；字高 2.5 mm；香樟冠幅图上 26.7 mm；1 cm²＝9 ㎡；线型 0.5／0.25／0.15 mm。
程序与造价：工期 45 天（5／7／10／13／10）；55 人日（主创 20／设计 20／制图 15）×600 元＝33,000 元；设计费 6%＝31,200 元；返工 15 人日＝9,000 元；三组返工 30 人日＝18,000 元 vs 调研 6,000 元；郑师傅半天 300 元省 2,000 元。
总造价：分部分项 406,300＋其他费用 113,197＝519,497 元≈52 万（541—542 元/㎡）；占比 铺装 32.6%／其他 21.8%／设施 15.6%／水土 12.3%／植物 9.1%／小品 3.7%；喷泉不改超批复 24%（+12.5 万）；踩线不改五年 12,540 元。
七人：江晓白（犯错型）／程野（急智型）／闻笛（细致型）／高老师（三问：给谁用／他怎么走／水和土怎么走）／周慧兰（居民共建发起人）／郑师傅（施工队长）／老曹（苗木石材老板）。
"""


def rows_of(n):
    path = sorted((BASE / '_chapters').glob('ch%02d_*.md' % n))[0]
    txt = path.read_text(encoding='utf-8')
    rows = [(m.group(1), CLASS_FIX.get(m.group(1), m.group(4).strip()), m.group(5), m.group(6))
            for m in (ROW_RE.match(l) for l in txt.splitlines()) if m]
    m = re.search(r'## 本章小结\n\n(.{80,600}?)\n\n', txt, re.S)
    summary = m.group(1).strip() if m else ''
    return rows, summary, path.name


def build_prompt(n, batch, rows, summary):
    part = rows[batch * 4:(batch + 1) * 4]
    head = f"""请为《景观设计基础》第 {n} 章画 {len(part)} 幅教材配图（16:12，1600×1200）。

{PARAMS}
【本章小结摘句（语境）】
{summary}

【本批 4 幅规格（图号／类／内容／表达意图）】
"""
    for fid, cls, content, intent in part:
        head += f'- {fid}（{cls} 类）｜内容：{content}｜表达意图：{intent}\n'
    head += f"""
【类定义】A 概念示意（讲清一个原理）／B 流程操作（步骤、画法、顺序）／C 图版模拟（平面图版、记录单、卡片、清单模板一类"像图纸"的模拟图版，须标"模拟图版，非实拍"）／F 数据图表（面积账、清单、尺寸图表）。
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
