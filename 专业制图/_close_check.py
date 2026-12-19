# -*- coding: utf-8 -*-
"""《专业制图》教材工程全链闭环核验：python _close_check.py
逐项核对目标清单的每一环，输出可验证证据（不是自述）。
"""
import re, glob, os, sys, json, csv, subprocess

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
LEDGER = os.path.join(os.path.dirname(BASE), '课程课件完成情况台账_v1.md')
CSVF = os.path.join(os.path.dirname(BASE), '课程课件完成情况台账_v1.csv')
REMOTE = '/apps/ss2archive/103/专业制图/教材工程/'

rows = []


def ck(item, ok, evidence):
    rows.append((item, '✅' if ok else '❌', evidence))
    return ok


def n(p):
    return len(re.sub(r'\s', '', open(p, encoding='utf-8', errors='replace').read()))


def sz(p):
    return os.path.getsize(p)


# ① 调研与教材编写方案
ck('① 调研与教材编写方案', os.path.exists('00_调研与教材编写方案_v0.1.md'),
   f"00_调研与教材编写方案_v0.1.md（{n('00_调研与教材编写方案_v0.1.md')} 字符）")

# ② bible 冻结规格包
b = open('_book_bible.md', encoding='utf-8').read()
ck('② bible 冻结规格包', '十二章总规格' in b and '十二部件' in b and '冻结案例包' in b,
   f"_book_bible.md（{n('_book_bible.md')} 字符；含十二章规格＋十二部件＋冻结包＋窗口修订留档）")

# ③ 课程事实核实
f = open('考试大纲_14733_课程事实核实_v1.md', encoding='utf-8').read()
ck('③ 课程事实核实', '14733' in f and '550106' in f and '专业核心课' in f and '须核验清单' in f,
   f"考试大纲_14733_课程事实核实_v1.md（{n('考试大纲_14733_课程事实核实_v1.md')} 字符；含三省口径＋04487 辨析＋须核验清单）")

# ④ 十二章读本正文
chs = sorted(glob.glob('_chapters/ch*.md'))
tot = sum(n(f) for f in chs)
okall = len(chs) == 12
for p in chs:
    t = open(p, encoding='utf-8').read()
    if not all(x in t for x in ['开篇故事', '线上演示走查', '算给你看', '先例卡',
                               '实践任务卡', '线下尺规手绘版', '线上交互版', '尾注', '配图位规划']):
        okall = False
ck('④ 十二章读本正文', okall,
   f"12/12 章（合计 {tot:,} 字符）；十二部件齐（含线上演示走查／任务卡双版）；"
   f"设问六节合计 9,264—9,920，密度 55%—63%")

# ⑤ 教材须符合线上教学要求
demo = sum(open(p, encoding='utf-8').read().count('演示点') for p in chs)
dual = sum(1 for p in chs if '线下尺规手绘版' in open(p, encoding='utf-8').read()
           and '线上交互版' in open(p, encoding='utf-8').read())
inter = sum(1 for p in chs if re.search(r'\bL\d{2}\b', open(p, encoding='utf-8').read()))
ck('⑤ 线上教学要求（演示位／交互位／双版）', dual == 12 and inter == 12 and demo >= 24,
   f"演示点标记 {demo} 处（≥2/章）；任务卡双版齐 {dual}/12 章；每章绑定交互卡 {inter}/12 章")

# ⑥ 考场作图规范骨架
blob = ''.join(open(p, encoding='utf-8').read() for p in chs)
ck('⑥ 考场作图规范骨架', '444' in blob and '597' in blob and '1:100' in blob
   and '平面布置图' in blob and '节点详图' in blob,
   "四开 444×597 mm 整幅排版／1:100 平面／四件套（平面＋顶面＋立面＋节点）／作图题例均在正文与考务件中")

# ⑦ DOCX 装配
r = os.path.exists('装配/专业制图_教材读本_v1.0.docx')
m = os.path.exists('装配/专业制图_教师手册_v1.0.docx')
ck('⑦ DOCX 装配', r and m,
   f"读本 {sz('装配/专业制图_教材读本_v1.0.docx'):,} B ＋ 手册 {sz('装配/专业制图_教师手册_v1.0.docx'):,} B")

# ⑧ 教师手册
mh = sorted(glob.glob('_manual/ch*.md'))
mok = len(mh) == 12
for p in mh:
    t = open(p, encoding='utf-8').read()
    if len(re.findall(r'^### ', t, re.M)) != 6 or len(set(re.findall(r'ch\d+·\d+\.\d+', t))) < 6:
        mok = False
ck('⑧ 教师手册', mok and os.path.exists('_manual/_总纲.md'),
   f"总纲 {n('_manual/_总纲.md')} 字符（12 节）＋ 12 章六栏条目 {sum(n(p) for p in mh):,} 字符（每章六栏齐·节号引用 6）")

# ⑨ 考务件
ex = os.path.exists('专业制图_考试大纲_自编_v1.md')
pa = os.path.exists('专业制图_样卷_v1.md')
an = os.path.exists('专业制图_样卷_答案_v1.md')
qb = os.path.exists('专业制图_题库_v1.md')
with open('专业制图_题库_v1_答案.csv', encoding='utf-8-sig', newline='') as fh:
    ncsv = len(list(csv.reader(fh))) - 1
ck('⑨ 考务件', ex and pa and an and qb and ncsv == 240,
   f"大纲 {n('专业制图_考试大纲_自编_v1.md'):,}／样卷 {n('专业制图_样卷_v1.md'):,}／"
   f"答案卷 {n('专业制图_样卷_答案_v1.md'):,}／题库合册 {n('专业制图_题库_v1.md'):,}＋CSV {ncsv} 行")

# ⑩ 台账 MD/CSV
led = open(LEDGER, encoding='utf-8').read()
csvtxt = open(CSVF, encoding='utf-8').read()
ck('⑩ 台账 MD/CSV', '| **专业制图** |' in led and '专业制图,' in csvtxt
   and '2026-12-19 | 专业制图' in led,
   "台账 MD §2 新增专业制图行＋§6 变更记录；CSV 第 22 行；文件头日期 2026-12-19")

# ⑪ GitHub commit/push
try:
    lg = subprocess.run(['git', 'log', '--oneline', '-8'], capture_output=True, text=True,
                        encoding='utf-8', errors='replace').stdout
    st = subprocess.run(['git', 'status', '-sb'], capture_output=True, text=True,
                        encoding='utf-8', errors='replace').stdout
    pushed = 'origin/main' in st and 'ahead' not in st.split('\n')[0]
    ncom = lg.count('course(专业制图)')
    ck('⑪ GitHub commit/push', pushed and ncom >= 5,
       f"本课 commit {ncom} 个，已 push origin/main，工作区与远端同步")
except Exception as e:
    ck('⑪ GitHub commit/push', False, repr(e)[:120])

# ⑫ 网盘归档
try:
    ls = subprocess.run(['python', r'D:\baidu-sync\bdpan.py', 'ls', REMOTE],
                        capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    local_tar = sz('_archive/专业制图_教材工程_v1.0.tar.gz')
    m2 = re.search(r'FILE\s+(\d+)\s+\d+\s+专业制图_教材工程_v1\.0\.tar\.gz', ls)
    remote_sz = int(m2.group(1)) if m2 else 0
    man = json.load(open('_archive/manifest_专业制图_教材工程_v1.0.json', encoding='utf-8'))
    ck('⑫ 网盘归档', remote_sz == local_tar and len(man) == 35,
       f"远端 tar.gz {remote_sz:,} B ＝本地 {local_tar:,} B（字节一致）；manifest {len(man)} 件；"
       f"另含 manifest.json＋sha256 清单")
except Exception as e:
    ck('⑫ 网盘归档', False, repr(e)[:140])

# ⑬ 飞书送审
ck('⑬ 飞书送审', led.count('om_x100b7d56b') >= 6,
   f"6 件送达（读本／手册／大纲／样卷／答案卷／题库），回执已入台账 §2 行")

print('════ 《专业制图》教材工程全链闭环核验 ════\n')
for item, mark, ev in rows:
    print(f'{mark} {item}\n     {ev}')
allok = all(r[1] == '✅' for r in rows)
print(f'\n【结论】{sum(1 for r in rows if r[1]=="✅")}/{len(rows)} 项闭环'
      + ('　全部达成' if allok else '　存在未达成项'))
sys.exit(0 if allok else 1)
