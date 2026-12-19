# -*- coding: utf-8 -*-
"""定点缺陷检测：
D1 断言"门窗/窗框/门扇 用 0.25 细实线"——与读本 ch03·3.2 表（门扇、窗框＝中实线 0.5）冲突。
D2 引用了不含三档线宽表的章节（如 ch01/ch02）却考线宽分档数值。
D3 图幅尺寸写成与读本 §2.1 表不同的宽高顺序。
用法: python _qbank_defect.py [章号...]
"""
import re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
CH_DIR = BASE / '_chapters'
QB = BASE / '_qbank'

# 哪些章的小节真正含有 0.7/0.5/0.25 三档线宽表
LINEWIDTH_CH = {'3'}

# 读本全书语料（所有章正文），用于"数字是否自造"的判定
def _corpus():
    buf = []
    for p in sorted(CH_DIR.glob('ch*.md')):
        buf.append(p.read_text(encoding='utf-8'))
    return '\n'.join(buf)

CORPUS = _corpus()


def sec_bodies(n):
    p = sorted(CH_DIR.glob('ch%02d_*.md' % n))[0]
    t = p.read_text(encoding='utf-8')
    parts = re.split(r'(?m)^(#{2,3})\s*', t)
    out = {}
    for i in range(1, len(parts) - 1, 2):
        seg = parts[i + 1]
        m = re.match(r'(\d+\.\d+)', seg.split('\n')[0].strip())
        if m:
            out[m.group(1)] = seg
    return out


def parse(txt, n):
    idxs = [(m.start(), int(m.group(1))) for m in re.finditer(r'^%d-(\d+)\.' % n, txt, re.M)]
    out = []
    for i, (pos, num) in enumerate(idxs):
        end = idxs[i + 1][0] if i + 1 < len(idxs) else len(txt)
        out.append((num, txt[pos:end]))
    return out


def correct_text(body):
    """取出正确答案所在选项的正文（单选/多选）；判断/填空等取【答案】全文（可跨多行）。"""
    opts = dict(re.findall(r'(?m)^([A-E])[\.．、]\s*(.+?)\s*$', body))
    m = re.search(r'【答案】\s*(.*?)\n\s*【层次】', body, re.S)
    a = m.group(1).strip() if m else ''
    if not a:
        m1 = re.search(r'【答案】\s*([^\n]*)', body)
        a = m1.group(1).strip() if m1 else ''
    letters = re.findall(r'[A-E]', a)
    # 仅当答案是纯字母组合（如 "C" 或 "A、B"）才按选项取文本
    if letters and len(letters) == len(re.sub(r'[\s、,，]', '', a)) and all(l in opts for l in letters):
        return ' '.join(opts[l] for l in letters), opts
    # 答案形如 "A. 装修平面布置图" → 取其后文字
    m2 = re.match(r'^[A-E][\.．、]\s*(.+)$', a, re.S)
    if m2:
        return m2.group(1), opts
    return a, opts


def scan(n):
    bodies = sec_bodies(n)
    issues = []
    for f in sorted(QB.glob('ch%02d_b*.md' % n)):
        for num, body in parse(f.read_text(encoding='utf-8'), n):
            stem = body.split('\n【答案】')[0]
            corr, _ = correct_text(body)
            m = re.search(r'【依据】\s*([^\n]*)', body)
            j = m.group(1) if m else ''
            secs = [f'{int(a)}.{int(b)}' for c, a, b in
                    re.findall(r'ch(\d+)\s*[·\.]\s*(\d+)\.(\d+)', j)]
            blob = ''.join(bodies.get(s, '') for s in secs)
            # D1 正确答案把门窗/窗框/门扇 归到 0.25 细实线 —— 与读本 ch03·3.2 表冲突
            for mm in re.finditer(r'(门窗|窗框|门扇)[^。；\n]{0,14}?0\.25|0\.25[^。；\n]{0,14}?(门窗|窗框|门扇)', corr):
                issues.append((num, 'D1', f'正确答案把门窗归 0.25，与读本 ch03·3.2（门扇、窗框＝中实线0.5）冲突：{mm.group(0)[:40]}'))
            # D2 正确答案用到线宽数值，但所引小节正文没有该数值（仅在上下文谈"线宽/线"时判）
            for v in set(re.findall(r'0\.(?:7|5|25)\b', corr)):
                if re.search(r'(线宽|粗实线|中实线|细实线|粗线|中线|细线)', corr) and v not in blob:
                    issues.append((num, 'D2', f'正确答案用线宽 {v}，但所引小节 {"、".join(secs)} 正文未出现该值'))
            # D3 正确答案把 A3/A4 写成与读本 §2.1 表不符的宽高顺序
            for code, good in (('A4', '210×297'), ('A3', '420×297'), ('A0', '1189×841'), ('A2', '594×420')):
                if re.search(code + r'[^。；\n]{0,16}?(\d{3,4})\s*[×xX*]\s*(\d{3,4})', corr):
                    w, h = re.search(code + r'[^。；\n]{0,16}?(\d{3,4})\s*[×xX*]\s*(\d{3,4})', corr).groups()
                    if f'{w}×{h}' != good:
                        issues.append((num, 'D3', f'正确答案把 {code} 写成 {w}×{h}，读本 §2.1 表为 {good}'))
            # D4 正确答案出现读本全书正文中根本没有的数字（真·自造数）
            corr_noratio = re.sub(r'\d\s*[:：∕/]\s*\d+', ' ', corr)  # 去掉 1:100 这类比例
            for mm in re.finditer(r'(?<![\d.])\d{3,4}(?:\.\d+)?(?![\d.])', corr_noratio):
                v = mm.group(0)
                if v not in CORPUS:
                    issues.append((num, 'D4', f'正确答案含读本全书未出现的数字 {v}'))
            # D5 跨章对象一致性：主对象 A 专属数（净长5600、净面积25.20）若出现，
            #    则所引小节集合所属章的正文必须含该数，否则引用章与对象不匹配
            chapblob = ''.join(bodies.values())
            for v in ('5600', '25.20'):
                if v in corr and v not in chapblob:
                    issues.append((num, 'D5', f'答案用主对象A 的数 {v}，但所引小节所属章 ch{n:02d} 正文不含该数'))
    return issues


def main():
    chs = [int(x) for x in sys.argv[1:]] or list(range(1, 7))
    tot = 0
    for n in chs:
        iss = scan(n)
        tot += len(iss)
        print(f'ch{n:02d}: 定点缺陷 {len(iss)}')
        for num, tag, msg in iss:
            print(f'   ! {n}-{num}  [{tag}] {msg}')
    print(f'== 定点缺陷合计 {tot} ==')
    return 1 if tot else 0


if __name__ == '__main__':
    sys.exit(main())
