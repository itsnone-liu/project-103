# -*- coding: utf-8 -*-
"""《专业效果图》单幅配图精修：按图位行重生成指定 fig，附修正指令。用法:
   python _figs_fix.py fig-01-01   （南窗按冻结比例重画）
   python _figs_fix.py fig-02-01   （洇边画法改为墨团扩散形态）
"""
import re, sys, json, time
from pathlib import Path

BASE = Path(__file__).resolve().parent
CH_DIR = BASE / '_chapters'
SVG_DIR = BASE / '_figures' / 'svg'
LOG = BASE / '_figures' / '_gen_log.jsonl'
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
from pipeline import llm  # noqa: E402
sys.path.insert(0, str(BASE))
import _figs_gen as G  # noqa: E402  复用 SYSTEM/PARAMS/ENDPOINT

FIX = {
    'fig-01-01': """【本幅修正指令（针对上一版问题）】上一版把南窗画得偏大（几乎占满整面南墙）。本版必须严格执行冻结比例：
- 南窗宽 1800＝南墙宽 4500 的 2/5：南墙画宽设 W，则南窗宽≈0.4W；两侧墙垛各≈0.3W（墙垛 40.5 图上账）。
- 窗台高 900＝南墙高 2600 的约 1/3：窗下墙占窗图形总高的约 1/3；窗顶距墙顶留顶余（9 图上账，画成窄条）。
- 不得把窗画满整面墙；房间轮廓与家具按冻结比例（工作台 1600×700、圆桌 φ900、书柜 2000×300）。
- 并置的"施工图"一侧画成缩小版平面/立面线图（细线＋尺寸线示意），"效果图"一侧画成有光影层次的透视图；两者同尺寸卡片并排，中间一条分隔与对注。""",
    'fig-02-01': """【本幅修正指令（针对上一版问题）】上一版把"洇边"画得像纸被撕裂的锯齿裂缝。本版必须按墨水在纸面的真实扩散形态重画：
- "洇边"＝墨团沿纸面纤维向外渗开的边缘：以墨色团块为中心，边缘为不规则但平滑的深浅过渡环（用 2—3 层由深到浅的青灰描边圈出，越靠外越浅），形状近似圆形/椭圆的有机变形，不是尖角锯齿、不是裂缝、不是撕纸毛边。
- 三处标注（洇边/鼓包/透背）分别用三个放大圈对准三张小样：
  洇边＝墨团外扩浅环；鼓包＝纸面隆起的弧形高光线（两条平行弧＋中间受光）；透背＝纸背透出的淡淡镜像字迹（浅色翻转文字示意）。
- 每个小样画在"A4 复印纸"卡片内，警示红只标"错在哪"的文字点，不做大面积红色。""",
}


def fig_row(fid):
    n = int(fid.split('-')[1])
    rows, summary, chfile = G.rows_of(n)
    for r in rows:
        if r[0] == fid:
            return n, r, summary, chfile
    raise SystemExit(f'图位行未找到: {fid}')


def main():
    fid = sys.argv[1]
    n, (fid_, cls, content, intent), summary, chfile = fig_row(fid)
    prompt = f"""请为《专业效果图》第 {n} 章重画 1 幅教材配图（16:12，1600×1200），替换旧版。

{G.PARAMS}

【本章小结摘句（语境）】
{summary}

【本幅规格（图号／类／内容／表达意图）】
- {fid}（{cls} 类）｜内容：{content}｜表达意图：{intent}

{FIX[fid]}

【类定义】A 概念示意／B 流程操作（图内只落 2—5 字极简短标签，必须带步骤序号）／C 图版模拟（须标"模拟图版，非实拍"）／F 数据图表。
【要求】与本章其他图风格统一（同一套卡片与字号体系）；数字只用冻结值。
现在输出，格式：先 `<<<FIG {fid}>>>`，紧接着完整 SVG，最后一行 `<<<END>>>`。不要输出任何其他内容。"""
    msgs = [{'role': 'system', 'content': G.SYSTEM}, {'role': 'user', 'content': prompt}]
    t0 = time.time()
    content, usage = llm.call(G.ENDPOINT, msgs, max_tokens=65536, effort='high')
    secs = round(time.time() - t0, 1)
    svgs = re.findall(r'<svg[\s\S]*?</svg>', content)
    print(f'{fid}: {G.ENDPOINT} {secs}s 取到 SVG {len(svgs)}/1', flush=True)
    if len(svgs) != 1:
        (BASE / '_figures' / f'_raw_fix_{fid}.txt').write_text(content, encoding='utf-8')
        raise SystemExit('数量不符，原始输出已存 _raw')
    p = SVG_DIR / f'{fid}.svg'
    p.write_text(svgs[0].strip() + '\n', encoding='utf-8')
    print('  写', p.name, p.stat().st_size, 'B', flush=True)
    with LOG.open('a', encoding='utf-8') as f:
        f.write(json.dumps({'ch': n, 'batch': 'fix', 'ids': [fid], 'model': G.ENDPOINT,
                            'secs': secs, 'usage': usage.get('usage') if isinstance(usage, dict) else usage},
                           ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
