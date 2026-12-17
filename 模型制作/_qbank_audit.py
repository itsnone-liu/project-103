# -*- coding: utf-8 -*-
"""题库事实审计：逐章比对题目与读本原文，抓数值/口径冲突与自造数据
用法: python _qbank_audit.py [章号]
输出: _qbank/_audit_chNN.md（每章一份审出条目）
"""
import re, sys, json, time
from pathlib import Path

BASE = Path(r'D:\AI-Teaching-Assistant\output\模型制作')
CH_DIR = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\103\模型制作\_chapters')
QB = BASE / '_qbank'
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
from pipeline import llm  # noqa: E402

SYSTEM = """你是命题质检员。给你一章读本原文和本章 20 道题，你的任务是逐题比对，只报问题，不夸好。

检查五类问题：
1. 数值冲突：题干或答案里的数字与原文不符（工时、预算、比例、尺寸、胶窗、角度、色温、公式）。
2. 自造数据：题目把原文没有的数字当给定条件（原文的三种工具账是 6h vs 2h，题目写 4.5h 就是自造）。
3. 答案错误：客观题的【答案】按原文判断是错的。
4. 口径漂移：判断口径与原文相反或过度引申（原文说 A，题目按 B 出答案）。
5. 张冠李戴：【依据】指向的节根本没有该知识点。

输出格式：每行一条，`题号｜类别｜一句话说明（引用原文关键数字或口径）`。没有问题输出 `OK 无问题`。不要输出别的。"""


def chapter_text(n):
    p = sorted(CH_DIR.glob('ch%02d_*.md' % n))[0]
    t = p.read_text(encoding='utf-8')
    t = re.sub(r'## 配图位规划[\s\S]*$', '', t)
    return p.name, t


def questions(n):
    out = []
    for b in (0, 1):
        out.append((QB / f'ch{n:02d}_b{b}.md').read_text(encoding='utf-8'))
    return '\n'.join(out)


def main():
    ns = [int(sys.argv[1])] if len(sys.argv) > 1 else list(range(1, 13))
    for n in ns:
        fname, text = chapter_text(n)
        qs = questions(n)
        prompt = f"""【读本原文】（{fname}）
{text}

【本章题目】
{qs}
"""
        msgs = [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': prompt}]
        t0 = time.time()
        ok = False
        for attempt in range(2):
            try:
                content, usage = llm.call('astra_llmapi', msgs, max_tokens=16384, effort='high')
                ok = True
                break
            except Exception as e:  # noqa: BLE001
                print(f'ch{n:02d} 尝试{attempt+1} 失败: {repr(e)[:120]}', flush=True)
                time.sleep(5)
        if not ok:
            (QB / f'_audit_ch{n:02d}.md').write_text('AUDIT_FAIL 通道失败', encoding='utf-8')
            print(f'ch{n:02d} 审计失败', flush=True)
            continue
        dst = QB / f'_audit_ch{n:02d}.md'
        dst.write_text(content.strip() + '\n', encoding='utf-8')
        flag = 'OK' if content.strip().startswith('OK') else '有疑点'
        print(f'ch{n:02d} {flag} {time.time()-t0:.0f}s {len(content)}字', flush=True)


if __name__ == '__main__':
    main()
