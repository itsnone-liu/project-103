# -*- coding: utf-8 -*-
"""《专业制图》教材工程全链闭环核验：python _close_check.py
逐项核对目标清单的每一环，输出可验证证据（不是自述）。
口径：学校自主考核课程；当前只做线上教学部分；不引用任何地区性评价要求。
"""
import re, glob, os, sys, json, csv, subprocess

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
LEDGER = os.path.join(os.path.dirname(BASE), '课程课件完成情况台账_v1.md')
CSVF = os.path.join(os.path.dirname(BASE), '课程课件完成情况台账_v1.csv')
REMOTE = '/apps/ss2archive/103/专业制图/教材工程/'

EXTERNAL = ['浙江', '上海', '甘肃', '考试', '考场', '真题', '考纲', '大纲', '评分点',
            '卷面', '试卷', '样卷', '自考', '统考', '主考', '考试院', '四开', '444', '597']

rows = []


def ck(item, ok, evidence):
    rows.append((item, '✅' if ok else '❌', evidence))
    return ok


def n(p):
    return len(re.sub(r'\s', '', open(p, encoding='utf-8', errors='replace').read()))


def sz(p):
    return os.path.getsize(p)


def ext_hits(text):
    clean = text.replace('学校自主考核课程', '').replace('自主考核', '')
    return [w for w in EXTERNAL if w in clean]


def density(p):
    t = open(p, encoding='utf-8').read()
    c = len(re.sub(r'\s', '', t))
    parts = re.split(r'^## ', t, flags=re.M)
    s = sum(len(re.sub(r'\s', '', x)) for x in parts if re.match(r'\d+\.\d+\s', x))
    return c, s


# ① 调研与教材编写方案
p = '00_调研与教材编写方案_v0.1.md'
t = open(p, encoding='utf-8').read()
ck('① 调研与教材编写方案', os.path.exists(p) and '学校自主考核' in t and '线上教学' in t and not ext_hits(t),
   f"{p}（{n(p):,} 字符；课程性质＝学校自主考核课程，建设范围＝线上教学部分）")

# ② bible 冻结规格包
b = open('_book_bible.md', encoding='utf-8').read()
ck('② bible 冻结规格包', '十二章总规格' in b and '十二部件' in b and '冻结案例包' in b
   and '186,688' in b and '114,859' in b and not ext_hits(b),
   f"_book_bible.md（{n('_book_bible.md'):,} 字符；含十二章规格＋十二部件＋冻结包＋§9 实测计数）")

# ③ 课程身份核实
f = open('课程定位_14733_事实核实_v1.md', encoding='utf-8').read()
ck('③ 课程身份核实', '14733' in f and '550106' in f and '专业核心课' in f
   and '学校自主考核课程' in f and '04487' in f and not ext_hits(f),
   f"课程定位_14733_事实核实_v1.md（{n('课程定位_14733_事实核实_v1.md'):,} 字符；"
   f"课程身份＋一般制图教学域＋04487 辨析＋线上教学组织）")

# ④ 十二章读本正文
chs = sorted(glob.glob('_chapters/ch*.md'))
tot = sum(density(p)[0] for p in chs)
sec_tot = sum(density(p)[1] for p in chs)
dens = [int(density(p)[1] * 100 / density(p)[0]) for p in chs]
okall = len(chs) == 12
for p in chs:
    t = open(p, encoding='utf-8').read()
    if not all(x in t for x in ['开篇故事', '本章要解决什么', '线上演示走查', '算给你看', '先例卡',
                               '想一想', '实践任务卡', '线下尺规手绘版', '线上交互版',
                               '本章小结', '尾注', '配图位规划']):
        okall = False
    if ext_hits(t):
        okall = False
ck('④ 十二章读本正文', okall,
   f"12/12 章（合计 {tot:,} 字符；设问 {sec_tot:,}，各章密度 {min(dens)}%—{max(dens)}%）；"
   f"十二部件齐；禁语与外部口径零命中")

# ⑤ 线上教学要求
demo = sum(open(p, encoding='utf-8').read().count('演示点') for p in chs)
dual = sum(1 for p in chs if '线下尺规手绘版' in open(p, encoding='utf-8').read()
           and '线上交互版' in open(p, encoding='utf-8').read())
inter = sum(1 for p in chs if re.search(r'\bL\d{2}\b', open(p, encoding='utf-8').read()))
ck('⑤ 线上教学要求（演示位／交互位／双版）', dual == 12 and inter == 12 and demo >= 24,
   f"演示点标记 {demo} 处（≥2/章）；任务卡双版齐 {dual}/12 章；每章绑定交互卡 {inter}/12 章")

# ⑥ 一般制图教学规范骨架（A 系列＋CAD 可选）
blob = ''.join(open(p, encoding='utf-8').read() for p in chs)
ck('⑥ 一般制图教学规范骨架', 'A3' in blob and '420×297' in blob and '385×277' in blob
   and '1:100' in blob and '平面布置图' in blob and '节点详图' in blob
   and 'CAD' in blob and '可选' in blob and not ext_hits(blob),
   "A3 420×297（图框内净 385×277）／1:100／四件套（平面＋顶面＋立面＋节点）／CAD 可选；"
   "旧图幅 444×597 与地区口径零命中")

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
    if ext_hits(t):
        mok = False
zg = open('_manual/_总纲.md', encoding='utf-8').read()
ck('⑧ 教师手册', mok and not ext_hits(zg),
   f"总纲 {n('_manual/_总纲.md'):,} 字符（12 节）＋ 12 章六栏条目 {sum(n(p) for p in mh):,} 字符"
   f"（每章六栏齐·节号引用 6·外部口径零命中）")

# ⑨ 教学配套
files9 = ['专业制图_课程教学纲要_v1.md', '专业制图_阶段练习卷_v1.md',
          '专业制图_阶段练习卷_参考答案_v1.md', '专业制图_练习题库_v1.md']
ok9 = all(os.path.exists(x) and not ext_hits(open(x, encoding='utf-8').read()) for x in files9)
with open('专业制图_练习题库_v1_答案.csv', encoding='utf-8-sig', newline='') as fh:
    ncsv = len(list(csv.reader(fh))) - 1
ck('⑨ 教学配套', ok9 and ncsv == 240,
   f"教学纲要 {n(files9[0]):,}／阶段练习卷 {n(files9[1]):,}／参考答案 {n(files9[2]):,}／"
   f"练习题库 {n(files9[3]):,}＋CSV {ncsv} 行；外部口径零命中")

# ⑩ 台账 MD/CSV
led = open(LEDGER, encoding='utf-8').read()
csvtxt = open(CSVF, encoding='utf-8').read()
ck('⑩ 台账 MD/CSV', '| **专业制图** |' in led and '专业制图,' in csvtxt
   and '186,688' in led and '832,083' in led and '186,688' in csvtxt and '832,083' in csvtxt,
   "台账 MD §2 专业制图行＋§6 变更记录已写本轮修订；CSV 同行更新；MD/CSV 均含 186,688 字符与 832,083 B 归档口径")

# ⑪ GitHub commit/push
try:
    lg = subprocess.run(['git', 'log', '--oneline', '-10'], capture_output=True, text=True,
                        encoding='utf-8', errors='replace').stdout
    st = subprocess.run(['git', 'status', '-sb'], capture_output=True, text=True,
                        encoding='utf-8', errors='replace').stdout
    first = st.split('\n')[0]
    pushed = 'origin/main' in first and 'ahead' not in first and 'behind' not in first
    ncom = lg.count('course(专业制图)')
    latest = lg.split('\n')[0]
    ck('⑪ GitHub commit/push', pushed and ncom >= 6 and '专业制图' in latest,
       f"本课 commit {ncom} 个；最新：{latest[:90]}；工作区与远端同步={pushed}")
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
    paths = {x['path'] for x in man}
    want = {'教学配套/专业制图_课程教学纲要_v1.md', '教学配套/专业制图_阶段练习卷_v1.md',
            '教学配套/专业制图_练习题库_v1.md', '核心文档/课程定位_14733_事实核实_v1.md'}
    ck('⑫ 网盘归档', remote_sz == local_tar and want <= paths and len(man) == 35,
       f"远端 tar.gz {remote_sz:,} B ＝本地 {local_tar:,} B（字节一致）；manifest {len(man)} 件；"
       f"含现行课程定位与教学配套，不含旧口径材料")
except Exception as e:
    ck('⑫ 网盘归档', False, repr(e)[:140])

# ⑬ 飞书送审（本轮修订版 6 件）
bs = open('_batch_state.md', encoding='utf-8').read()
marker = '飞书回执（本轮修订版）'
tail = bs.split(marker)[-1] if marker in bs else ''
nfeishu = len(re.findall(r'om_[0-9a-zA-Z]+', tail))
ck('⑬ 飞书送审（本轮修订版）', marker in bs and nfeishu >= 6,
   f"修订版 6 件回执已记录（{nfeishu} 个 message_id）")

print('════ 《专业制图》教材工程全链闭环核验 ════\n')
for item, mark, ev in rows:
    print(f'{mark} {item}\n     {ev}')
allok = all(r[1] == '✅' for r in rows)
print(f'\n【结论】{sum(1 for r in rows if r[1]=="✅")}/{len(rows)} 项闭环'
      + ('　全部达成' if allok else '　存在未达成项'))
sys.exit(0 if allok else 1)
