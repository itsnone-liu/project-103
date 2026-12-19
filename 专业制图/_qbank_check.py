# -*- coding: utf-8 -*-
"""《专业制图》题库验收脚本
用法: python _qbank_check.py [章号...]
逐项核：
 1. 每章 20 题，题号 N-1…N-20 连续无缺
 2. 每题四行标注齐全（【答案】【层次】【难度】【依据】）
 3. 【依据】的节号在读本该章真实存在
 4. 禁语 15 词零命中
 5. 口径字样（教学假设/教学常用值/须核验/已核实）零命中
 6. 无软件名、无品牌名
 7. 单选题恰好 4 个选项 A—D 且【答案】仅 1 个字母
 8. 层次四值、难度四值都在合法集合里
"""
import re, sys, json
from pathlib import Path

BASE = Path(__file__).resolve().parent
CH_DIR = BASE / '_chapters'
QB = BASE / '_qbank'

EXCLUDE_WORDS = ['综上', '由此可见', '所谓', '具有重要意义', '高级感', '氛围感', '氛围',
                 '视觉冲击力', '考研', '入职', '毋庸置疑', '不言而喻', '赋能', '闭环', '抓手']

CALIBER_WORDS = ['教学假设', '教学常用值', '须核验', '已核实']

SOFTWARE = ['CAD', 'AutoCAD', 'SketchUp', 'Photoshop', 'Illustrator', 'InDesign', 'Revit',
            '3ds Max', 'CorelDRAW', '酷家乐', '天正', '浩辰', '中望', 'BricsCAD', 'DWG',
            'DWF', 'Visio', 'Sketcher', 'Rhino', 'SolidWorks', 'AutoCAD LT', 'CAXA',
            'Procreate', 'Figma', 'Canva', 'Lightroom', 'Premiere', '剪映', 'Lumion',
            'Enscape', 'Twinmotion', 'Unity', 'Unreal', 'Blender', 'Cinema 4D', 'Keynote',
            'Numbers', 'Pages', 'OneNote', 'Visio', 'WPS', 'Excel', 'PowerPoint', 'Word']

BRANDS = ['齐心', '得力', '晨光', '白雪', '中华', '英雄', '上海英雄', ' drafting',
          '马利', '樱花', '斑马', '派通', '三菱', 'uni', '无印良品', '宜家', 'NITORI',
          'Dyson', '戴森', '西门子', '松下', '东芝', '佳能', '爱普生', '惠普', '理光']


def chapter_sections(n):
    p = sorted(CH_DIR.glob('ch%02d_*.md' % n))[0]
    t = p.read_text(encoding='utf-8')
    return set(re.findall(r'^#{1,4}\s*(\d+\.\d+)', t, re.M)), t


def parse_batch(txt, n):
    """把一批文本切成题块。"""
    items = []
    # 题号行：N-M. 开头
    idxs = [(m.start(), int(m.group(1))) for m in re.finditer(r'^%d-(\d+)\.' % n, txt, re.M)]
    for i, (pos, num) in enumerate(idxs):
        end = idxs[i + 1][0] if i + 1 < len(idxs) else len(txt)
        items.append({'num': num, 'text': txt[pos:end]})
    return items


def check_chapter(n, verbose=False):
    rep = {'ch': n, 'ok': True, 'errors': [], 'warn': [], 'counts': {}}
    secs, chtext = chapter_sections(n)
    files = sorted(QB.glob('ch%02d_b*.md' % n))
    if len(files) != 2:
        rep['ok'] = False
        rep['errors'].append(f'缺批次文件：现有 {len(files)} 个（应为 2）')
        return rep
    allitems = []
    for f in files:
        t = f.read_text(encoding='utf-8')
        allitems += parse_batch(t, n)
    nums = [it['num'] for it in allitems]
    rep['counts']['题目总数'] = len(nums)
    expect = list(range(1, 21))
    if nums != expect:
        rep['ok'] = False
        rep['errors'].append(f'题号不连续/缺失：得到 {nums}，应为 1-20')
    seen = set()
    for it in allitems:
        if it['num'] in seen:
            rep['ok'] = False
            rep['errors'].append(f'题号重复：{n}-{it["num"]}')
        seen.add(it['num'])

    lv_ok = {'识记', '领会', '简单应用', '综合应用'}
    df_ok = {'易', '较易', '较难', '难'}
    four_ok = 0
    basis_ok = 0
    total = 0
    for it in allitems:
        total += 1
        body = it['text']
        head = body.split('\n')[0]
        # 2. 四行标注
        miss = [k for k in ('【答案】', '【层次】', '【难度】', '【依据】') if k not in body]
        if miss:
            rep['ok'] = False
            rep['errors'].append(f'{n}-{it["num"]}: 缺标注 {miss}')
        else:
            four_ok += 1
            # 2b. 四行标注：每行恰一次，且 层次/难度/依据 三行相邻有序
            lines = [l.strip() for l in body.split('\n') if l.strip()]
            pos = {}
            for k in ('【答案】', '【层次】', '【难度】', '【依据】'):
                p = [i for i, l in enumerate(lines) if l.startswith(k)]
                if len(p) != 1:
                    rep['ok'] = False
                    rep['errors'].append(f'{n}-{it["num"]}: {k} 出现 {len(p)} 次（应恰 1 次）')
                    break
                pos[k] = p[0]
            else:
                # 层次/难度/依据 必须是紧邻的三行（【答案】可跨多行）
                if not (pos['【层次】'] + 1 == pos['【难度】'] and pos['【难度】'] + 1 == pos['【依据】']):
                    rep['ok'] = False
                    rep['errors'].append(
                        f'{n}-{it["num"]}: 层次/难度/依据 三行不相邻或顺序不符（行号 {pos}）')
                # 【依据】之后不应再有内容行（允许尾部小标题行被下一题吸收的边界）
                tail = lines[pos['【依据】'] + 1:]
                if tail and not all(t.startswith('#') for t in tail):
                    rep['ok'] = False
                    rep['errors'].append(f'{n}-{it["num"]}: 【依据】之后仍有内容行 {tail[:2]}')
        # 8. 层次 / 难度合法值
        m_lv = re.search(r'【层次】\s*(\S+)', body)
        if m_lv and m_lv.group(1).strip() not in lv_ok:
            rep['ok'] = False
            rep['errors'].append(f'{n}-{it["num"]}: 层次值非法「{m_lv.group(1)}」')
        m_df = re.search(r'【难度】\s*(\S+)', body)
        if m_df and m_df.group(1).strip() not in df_ok:
            rep['ok'] = False
            rep['errors'].append(f'{n}-{it["num"]}: 难度值非法「{m_df.group(1)}」')
        # 3. 依据节号真实存在（解析该行引用的全部节号，支持 "ch6·6.3—6.6" 区间与多节并列）
        m_jy = re.search(r'【依据】\s*([^\n]*)', body)
        if not m_jy:
            rep['ok'] = False
            rep['errors'].append(f'{n}-{it["num"]}: 缺【依据】行')
        else:
            jline = m_jy.group(1)
            # 归一化：把 "ch6·6.3—6.6" 展开成 ch6·6.3 与 ch6·6.6
            expanded = jline
            for m_rng in re.finditer(r'ch(\d+)\s*[·\.]\s*(\d+)\.(\d+)\s*[—\-–~至]\s*(\d+)\.(\d+)', jline):
                c, a, b, x, y = int(m_rng.group(1)), int(m_rng.group(2)), int(m_rng.group(3)), \
                    int(m_rng.group(4)), int(m_rng.group(5))
                for k in range(x, y + 1):
                    expanded += f' ch{c}·{a}.{k}'
            found = re.findall(r'ch(\d+)\s*[·\.]\s*(\d+)\.(\d+)', expanded)
            if not found:
                rep['ok'] = False
                rep['errors'].append(f'{n}-{it["num"]}: 【依据】无法解析节号：「{jline.strip()}」')
            else:
                allok = True
                for c, a, b in found:
                    sec = f'{int(a)}.{int(b)}'
                    if int(c) != n:
                        rep['ok'] = False
                        allok = False
                        rep['errors'].append(f'{n}-{it["num"]}: 依据章号错 ch{c}（应为 ch{n}）')
                    elif sec not in secs:
                        rep['ok'] = False
                        allok = False
                        rep['errors'].append(f'{n}-{it["num"]}: 依据节号 {sec} 在 ch{n:02d}.md 中不存在')
                if allok:
                    basis_ok += 1
        # 4. 禁语
        for w in EXCLUDE_WORDS:
            if w in body:
                rep['ok'] = False
                rep['errors'].append(f'{n}-{it["num"]}: 禁语命中「{w}」')
        # 5. 口径字样
        for w in CALIBER_WORDS:
            if w in body:
                rep['ok'] = False
                rep['errors'].append(f'{n}-{it["num"]}: 口径字样命中「{w}」')
        # 6. 软件名 / 品牌名
        for w in SOFTWARE:
            if re.search(r'(?<![A-Za-z])' + re.escape(w) + r'(?![A-Za-z])', body):
                rep['ok'] = False
                rep['errors'].append(f'{n}-{it["num"]}: 软件名命中「{w}」')
        for w in BRANDS:
            if w in body:
                rep['ok'] = False
                rep['errors'].append(f'{n}-{it["num"]}: 品牌名命中「{w}」')
        # 7. 单选题：4 选项 A—D，答案 1 个字母
        mnum = re.match(r'^%d-(\d+)\.' % n, head)
        qnum = int(mnum.group(1)) if mnum else 99
        m_a = re.search(r'【答案】\s*([^\n]*)', body)
        # 完整答案块（可跨多行）：从【答案】行到【层次】行之前
        mblk = re.search(r'【答案】\s*(.*?)\n\s*【层次】', body, re.S)
        ans_blk = mblk.group(1) if mblk else (m_a.group(1) if m_a else '')
        if qnum <= 8:
            opts = re.findall(r'^([A-D])[\.．、]', body, re.M)
            if len(opts) != 4 or sorted(set(opts)) != ['A', 'B', 'C', 'D']:
                rep['ok'] = False
                rep['errors'].append(f'{n}-{it["num"]}: 单选题选项不是恰好 A—D 四个（得到 {opts}）')
            if m_a:
                a = m_a.group(1).strip()
                if not re.fullmatch(r'[A-D]', a):
                    rep['ok'] = False
                    rep['errors'].append(f'{n}-{it["num"]}: 单选题答案不是单一字母「{a}」')
        elif qnum in (9, 10):
            # 多选题：选项 4—5 个，答案 2—4 个
            opts = re.findall(r'^([A-E])[\.．、]', body, re.M)
            if not (4 <= len(opts) <= 5):
                rep['ok'] = False
                rep['errors'].append(f'{n}-{it["num"]}: 多选题选项数 {len(opts)} 不在 4—5 范围（{opts}）')
            if m_a:
                a = re.findall(r'[A-E]', m_a.group(1))
                if not (2 <= len(a) <= 4):
                    rep['ok'] = False
                    rep['errors'].append(f'{n}-{it["num"]}: 多选题答案个数 {len(a)} 不在 2—4 范围（「{m_a.group(1).strip()}」）')
                for x in a:
                    if x not in opts:
                        rep['ok'] = False
                        rep['errors'].append(f'{n}-{it["num"]}: 多选题答案字母 {x} 不在选项内')
        elif qnum in (11, 12):
            # 判断题：答案须以 对/错 开头
            if m_a:
                a = m_a.group(1).strip()
                if not a.startswith(('对', '错')):
                    rep['ok'] = False
                    rep['errors'].append(f'{n}-{it["num"]}: 判断题答案未以对/错开头「{a[:20]}」')
        elif qnum in (13, 14):
            # 填空题：题干须有 ____ 空位，答案长度 ≤30 字
            if '____' not in body and '＿＿' not in body:
                rep['ok'] = False
                rep['errors'].append(f'{n}-{it["num"]}: 填空题题干未见 ____ 空位')
            a = ans_blk.strip()
            if len(a) > 30:
                rep['ok'] = False
                rep['errors'].append(f'{n}-{it["num"]}: 填空题答案 {len(a)} 字，超过 30 字上限')
        elif qnum in (15, 16):
            # 名词解释：答案 60—120 字
            a = ans_blk.strip()
            if not (55 <= len(a) <= 140):
                rep['warn'].append(f'{n}-{it["num"]}: 名词解释答案 {len(a)} 字（规范 60—120）')
        elif qnum in (17, 18):
            # 简答：答案分条 ①②③④
            a = ans_blk.strip()
            if len(re.findall(r'[①②③④⑤]', a)) < 3:
                rep['warn'].append(f'{n}-{it["num"]}: 简答答案分条数少于 3 条')
        elif qnum in (19, 20):
            # 计算/案例/论述：计算题要有算式；论述题 300—400 字
            a = ans_blk.strip()
            if qnum == 19 and not re.search(r'[＝=×÷]', a):
                rep['warn'].append(f'{n}-{it["num"]}: 计算题答案未见算式符号')
            if qnum == 20 and not (250 <= len(a) <= 700):
                rep['warn'].append(f'{n}-{it["num"]}: 论述题答案 {len(a)} 字（规范 300—400）')
    rep['counts']['四行齐全'] = f'{four_ok}/{total}'
    rep['counts']['依据节号真实'] = f'{basis_ok}/{total}'
    # 层次/难度分布
    lvs, dfs = [], []
    for it in allitems:
        m_lv = re.search(r'【层次】\s*(\S+)', it['text'])
        m_df = re.search(r'【难度】\s*(\S+)', it['text'])
        if m_lv: lvs.append(m_lv.group(1))
        if m_df: dfs.append(m_df.group(1))
    rep['counts']['层次分布'] = {k: lvs.count(k) for k in lv_ok}
    rep['counts']['难度分布'] = {k: dfs.count(k) for k in df_ok}
    rep['counts']['读本节号全集'] = sorted(secs)
    # 9. 节覆盖：本章 6 节应至少各被引用 1 次
    sec_hits = {}
    for it in allitems:
        m_jy = re.search(r'【依据】\s*([^\n]*)', it['text'])
        if not m_jy:
            continue
        jline = m_jy.group(1)
        expanded = jline
        for m_rng in re.finditer(r'ch(\d+)\s*[·\.]\s*(\d+)\.(\d+)\s*[—\-–~至]\s*(\d+)\.(\d+)', jline):
            c, a, b, x, y = (int(m_rng.group(i)) for i in range(1, 6))
            for k in range(x, y + 1):
                expanded += f' ch{c}·{a}.{k}'
        for c, a, b in re.findall(r'ch(\d+)\s*[·\.]\s*(\d+)\.(\d+)', expanded):
            if int(c) == n:
                sec_hits[f'{int(a)}.{int(b)}'] = sec_hits.get(f'{int(a)}.{int(b)}', 0) + 1
    rep['counts']['节覆盖'] = {k: sec_hits.get(k, 0) for k in sorted(secs)}
    missing_sec = [k for k in sorted(secs) if sec_hits.get(k, 0) == 0]
    if missing_sec:
        rep['ok'] = False
        rep['errors'].append(f'ch{n:02d}: 以下小节未被任何题目引用为依据：{missing_sec}')
    return rep


def main():
    chs = [int(x) for x in sys.argv[1:]] or list(range(1, 7))
    reps = [check_chapter(n) for n in chs]
    print(json.dumps(reps, ensure_ascii=False, indent=1))
    bad = [r for r in reps if not r['ok']]
    print('=' * 60)
    for r in reps:
        print(f"ch{r['ch']:02d}: {'PASS' if r['ok'] else 'FAIL'}  题数={r['counts'].get('题目总数')} "
              f"四行={r['counts'].get('四行齐全')} 依据={r['counts'].get('依据节号真实')}")
        for e in r['errors']:
            print('   ! ' + e)
    print(f'== 总结：{len(reps) - len(bad)}/{len(reps)} 章通过 ==')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
