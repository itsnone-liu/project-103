# build_course_maps.py — 11 门课视频课件·章节对照表生成器
# 数据源：分段方案/随堂测验（标题）+ _video_index.json（远端文件/字节）+ _durations_*.json（moov 探测）
# 输出：runs/_maps/<课程>_视频课件_章节对照表_v1.md
import sys, os, re, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

R = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
PLANS = R + r"\runs\_plans"
MAPS = R + r"\runs\_maps"
os.makedirs(MAPS, exist_ok=True)

IDX = json.loads(open(R + r"\runs\_video_index.json", encoding="utf-8").read())
TREE = json.loads(open(R + r"\runs\_netpan_final.json", encoding="utf-8").read())


def dur_of(course, path):
    f = R + r"\runs\_durations_%s.json" % course
    if os.path.exists(f):
        return json.loads(open(f, encoding="utf-8").read()).get(path)
    return None


def tree_find(path_parts):
    node = TREE
    for p in path_parts:
        nxt = next((c for c in node.get("children") or [] if c["name"] == p), None)
        if nxt is None:
            return None
        node = nxt
    return node


def parse_rows(text):
    """md 表格行 -> list[str, ...]，跳过分隔行"""
    rows = []
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("|") and not re.match(r"^\|[\s:|-]+\|?$", s):
            cells = [c.strip() for c in s.strip("|").split("|")]
            rows.append(cells)
    return rows


def read(path):
    return open(path, encoding="utf-8").read()


def fmt_num(x):
    return "{:,}".format(x)


def fmt_dur(x):
    return "%.2fs" % x if isinstance(x, float) else ("—" if x is None else "?")


def emit(course, title, root_dir, chapters, footer_notes):
    """chapters: [(chapter_label, rows)]，row=(序, 段号, 标题, 文件名, 相对目录, 时长, 字节, 核验)"""
    allrows = [r for _, rs in chapters for r in rs]
    tot_d = sum(r[5] for r in allrows if isinstance(r[5], float))
    tot_b = sum(r[6] for r in allrows)
    L = []
    L.append("# 《%s》视频课件 · 章节顺序对照表 v1" % title)
    L.append("")
    L.append("> %d 段全量；合计 %.2fs（%.1f 分钟）、%s bytes。" % (
        len(allrows), tot_d, tot_d / 60, fmt_num(tot_b)))
    L.append("> 网盘根：`/apps/ss2archive/103/%s/`（本表目录列均为该根下相对路径）。" % course)
    L.append("> 远端核验：文件名＋字节逐段取自 2026-12-06 归并后实走清单；时长＝远端 mp4 moov 头/尾 Range 探测（无下载）。")
    L.append("")
    for label, rows in chapters:
        L.append("### %s" % label)
        L.append("")
        L.append("| 序 | 段号 | 视频标题 | 视频文件 | 网盘目录 | 时长 | 字节 | 核验 |")
        L.append("|---:|---|---|---|---|---:|---:|---|")
        for r in rows:
            L.append("| %d | %s | %s | %s | %s | %s | %s | %s |" % (
                r[0], r[1], r[2], r[3], r[4], fmt_dur(r[5]), fmt_num(r[6]), r[7]))
        L.append("")
    if footer_notes:
        L.append("## 备注")
        L.append("")
        for n in footer_notes:
            L.append("- %s" % n)
        L.append("")
    out = MAPS + "\\%s_视频课件_章节对照表_v1.md" % course
    open(out, "w", encoding="utf-8").write("\n".join(L))
    print("[%s] %d 段 / %.2f min / %s B -> %s" % (course, len(allrows), tot_d / 60, fmt_num(tot_b), out))
    return out


def vids(course):
    return IDX.get(course) or []


def by_name(course):
    d = {}
    for v in vids(course):
        d[v["name"]] = v
    return d


def rel(path, course):
    return path[len("/apps/ss2archive/103/%s/" % course):].rsplit("/", 1)[0]


# ────────────────────────── 人体工程学 erg ──────────────────────────
def build_erg():
    course = "人体工程学"
    text = read(PLANS + "\\erg.md")
    segs = []  # (seg_id, title, 教材节)
    for c in parse_rows(text):
        if len(c) >= 4 and re.match(r"^(INTRO|CA-\d|\d+-\d+)$", c[0]):
            segs.append((c[0], c[2], c[1]))
    # 章节标题：课件源码/chapters/chNN_*.md
    chnode = tree_find([course, "课件源码", "chapters"])
    cht = {}
    if chnode:
        for ch in chnode["children"]:
            m = re.match(r"ch(\d+)_(.+)\.md", ch["name"])
            if m:
                cht["%s" % int(m.group(1))] = m.group(2)
    files = {}
    for v in vids(course):
        m = re.match(r"final_erg-(.+)\.mp4", v["name"])
        if m:
            files[m.group(1)] = v
    plan_map = {s: t for s, t, _ in segs}
    chapters = []
    def chap_rows(key, label):
        rows = []
        n0 = 0
        for seg, title, _sec in segs:
            if seg == key:
                v = files.get(seg if seg != "INTRO" else "INTRO",
                              files.get(seg.replace("CA-", "CA")))
                if v:
                    rows.append((0, "erg-" + seg.replace("CA-", "CA"), title, v["name"],
                                 rel(v["path"], course), dur_of(course, v["path"]), v["size"], "一致"))
        return rows
    # 分组
    def group():
        groups = []
        groups.append(("课程绪论", [s for s, t, _ in segs if s == "INTRO"]))
        for k in sorted(cht, key=lambda x: int(x)):
            groups.append(("第%s章 %s" % (k, cht[k]), [s for s, t, _ in segs if re.match(r"^%s-\d+$" % k, s)]))
        groups.append(("案例专题", [s for s, t, _ in segs if s.startswith("CA-")]))
        return groups
    seq = 0
    chapters = []
    missing = []
    secs = {s: sec for s, t, sec in segs}
    for label, seglist in group():
        rows = []
        for seg in seglist:
            title = plan_map[seg]
            fkey = "INTRO" if seg == "INTRO" else seg.replace("CA-", "CA")
            v = files.get(fkey)
            seq += 1
            sec = secs.get(seg, "—")
            t2 = ("%s（教材 %s）" % (title, sec)) if sec != "—" else title
            if v:
                rows.append((seq, "erg-" + seg, t2, v["name"], rel(v["path"], course),
                             dur_of(course, v["path"]), v["size"], "一致"))
            else:
                missing.append(seg)
                rows.append((seq, "erg-" + seg, t2, "（无对应远端文件）", "—", None, 0, "缺文件"))
        if rows:
            chapters.append((label, rows))
    extra = [k for k in files if k not in {("INTRO" if s == "INTRO" else s.replace("CA-", "CA")) for s in plan_map}]
    notes = []
    if missing:
        notes.append("方案段无远端文件：%s" % missing)
    if extra:
        notes.append("远端文件无方案段：%s" % extra)
    return emit(course, "人体工程学", "视频课件", chapters, notes)


# ────────────────────────── 室内构造与材料学 ijc ──────────────────────────
def build_ijc():
    course = "室内构造与材料学"
    text = read(PLANS + "\\ijc.md")
    segs = []
    for c in parse_rows(text):
        if len(c) >= 4 and re.match(r"^(INTRO|CA-\d|\d+-\d+)$", c[0]):
            segs.append((c[0], c[2], c[1]))
    outline = read(PLANS + "\\ijc_outline.md")
    cht = {}
    for ln in outline.splitlines():
        m = re.match(r"^##\s*第(\d+)章\s+(.+)$", ln.strip())
        if m:
            cht["%s" % int(m.group(1))] = m.group(2)
    files = {}
    for v in vids(course):
        m = re.match(r"final_ijc-(.+)\.mp4", v["name"])
        if m:
            files[m.group(1)] = v
    plan_map = {s: t for s, t, _ in segs}
    groups = [("课程绪论", [s for s in plan_map if s == "INTRO"])]
    for k in sorted(cht, key=lambda x: int(x)):
        groups.append(("第%s章 %s" % (k, cht[k]), [s for s in plan_map if re.match(r"^%s-\d+$" % k, s)]))
    groups.append(("案例专题", [s for s in plan_map if s.startswith("CA-")]))
    seq = 0
    chapters = []
    missing = []
    secs = {s: sec for s, t, sec in segs}
    for label, seglist in groups:
        rows = []
        for seg in seglist:
            fkey = "intro" if seg == "INTRO" else seg.replace("CA-", "ca-")
            v = files.get(fkey)
            seq += 1
            sec = secs.get(seg, "—")
            t2 = ("%s（教材 %s）" % (plan_map[seg], sec)) if sec != "—" else plan_map[seg]
            if v:
                rows.append((seq, "ijc-" + seg, t2, v["name"], rel(v["path"], course),
                             dur_of(course, v["path"]), v["size"], "一致"))
            else:
                missing.append(seg)
                rows.append((seq, "ijc-" + seg, t2, "（无对应远端文件）", "—", None, 0, "缺文件"))
        if rows:
            chapters.append((label, rows))
    extra = [k for k in files if k not in {("intro" if s == "INTRO" else s.replace("CA-", "ca-")) for s in plan_map}]
    notes = []
    if missing:
        notes.append("方案段无远端文件：%s" % missing)
    if extra:
        notes.append("远端文件无方案段：%s" % extra)
    return emit(course, "室内构造与材料学", "视频课件", chapters, notes)


# ───────────── bsd / isd / color / mui（粗体章节段＋| # | 段名 | 表） ─────────────
# ───────────── bsd / isd / color / mui（粗体章节行内分句＝分段） ─────────────
def build_bold_course(course, title, code, has_r=False):
    text = read(PLANS + "\\%s.md" % code)
    cht = {}          # ch# -> 章标题
    segs = {}         # 'N-SS' -> (标题, 教材节) ；'0-00' 绪论；'caN' 案例专题
    for ln in text.splitlines():
        s = ln.strip()
        m = re.match(r"^\*\*第(\d+)章\s+([^（(]+?)\s*[（(]\d+(?:[^）)]*)?[）)]\**\s*[：:]\s*(.+)$", s)
        if m:
            k = int(m.group(1))
            cht["%s" % k] = m.group(2).strip()
            clauses = [c.strip() for c in m.group(3).split("；") if c.strip()]
            for i, cl in enumerate(clauses, 1):
                m2 = re.match(r"^([\d.]+(?:\+[\d.]+)*)\s+(.*)$", cl)
                refs, t = (m2.group(1), m2.group(2)) if m2 else ("—", cl)
                seed = ""
                mseed = re.search(r"\*\*种子(\d)\*\*", t)
                if mseed:
                    seed = "〔种子%s〕" % mseed.group(1)
                t = re.sub(r"\([A-Z]\d[^)]*\)", "", t).replace("**", "").strip(" ·")
                t = re.sub(r"\([A-Z]\d[^)]*$", "", t).strip(" ·")
                segs["%s-%02d" % (k, i)] = (t + seed, refs)
    # 绪论表 + 案例专题表：| 00 | 段名 | … / | CA-1 | 段名 | …
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) >= 2:
                m3 = re.match(r"^(?:CA|ca)[-]?(\d+)$", cells[0])
                if m3:
                    segs["ca%s" % int(m3.group(1))] = (cells[1], "案例专题")
                elif cells[0] == "00" and "绪论" in cells[1]:
                    segs["0-00"] = (cells[1], "前言")
    files = {}
    for v in vids(course):
        files[v["name"]] = v

    def seg_of_file(name):
        m = re.match(r"%s-(.+)\.mp4" % code, name)
        if not m:
            return None
        s = m.group(1)
        if s in ("00", "0-00"):
            return "0-00"
        if re.match(r"^r\d+$", s):
            return s
        if re.match(r"^ca\d+$", s):
            return s
        m2 = re.match(r"^(\d+)-(\d+)$", s)
        if m2:
            return "%s-%02d" % (int(m2.group(1)), int(m2.group(2)))
        return None

    fname_by_seg = {}
    for v in vids(course):
        sid = seg_of_file(v["name"])
        if sid:
            fname_by_seg[sid] = v
    seq = 0
    chapters = []
    planned = set(segs)
    covered = set(fname_by_seg)
    ch13_is_ca = any(re.match(r"^13-\d+$", s) for s in covered)
    chs = sorted({int(sid.split("-")[0]) for sid in covered if re.match(r"^\d+-\d+$", sid)}
                 | {int(k) for k in cht if k != "0"})
    chs = [k for k in chs if not (k == 13 and ch13_is_ca)]
    for k in chs:
        ids = sorted({sid for sid in covered if re.match(r"^%d-\d+$" % k, sid)},
                     key=lambda x: int(x.split("-")[1]))
        if not ids:
            ids = sorted({sid for sid in planned if re.match(r"^%d-\d+$" % k, sid)},
                         key=lambda x: int(x.split("-")[1]))
        rows = []
        for sid in ids:
            seq += 1
            title, refs = segs.get(sid, ("（方案未载该段，标题未入档）", "—"))
            t2 = ("%s（教材 %s）" % (title, refs)) if refs != "—" else title
            v = fname_by_seg.get(sid)
            if v:
                rows.append((seq, "%s-%s" % (code, sid), t2, v["name"], rel(v["path"], course),
                             dur_of(course, v["path"]), v["size"], "一致"))
            else:
                rows.append((seq, "%s-%s" % (code, sid), t2, "（无对应远端文件）", "—", None, 0, "缺文件"))
        if rows:
            chapters.append(("第%d章 %s" % (k, cht.get("%s" % k, "")), rows))
        if has_r:
            rid = "r%d" % k
            v = fname_by_seg.get(rid)
            if v:
                seq += 1
                chapters.append(("第%d章 %s · 章末纲要片" % (k, cht.get("%s" % k, "")), [(
                    seq, "%s-r%d" % (code, k), "章末一张图：本章核心画面复现→三句话结论→想一想一题→任务卡收口（纲要片）",
                    v["name"], rel(v["path"], course), dur_of(course, v["path"]), v["size"], "一致")]))
    # 案例专题：bsd 用 caN；isd/color/mui 用 13-SS（对齐方案 CA-1..）
    ca_rows = []
    if any(re.match(r"^ca\d+$", s) for s in covered):
        for sid in sorted({s for s in covered if re.match(r"^ca\d+$", s)}, key=lambda x: int(x[2:])):
            seq += 1
            title, refs = segs.get(sid, ("（方案未载该段，标题未入档）", "—"))
            v = fname_by_seg[sid]
            ca_rows.append((seq, "%s-%s" % (code, sid), title, v["name"], rel(v["path"], course),
                            dur_of(course, v["path"]), v["size"], "一致"))
    elif any(re.match(r"^13-\d+$", s) for s in covered):
        for i, sid in enumerate(sorted({s for s in covered if re.match(r"^13-\d+$", s)},
                                       key=lambda x: int(x.split("-")[1])), 1):
            seq += 1
            title, refs = segs.get("ca%s" % i, ("（方案未载该段，标题未入档）", "案例专题"))
            v = fname_by_seg[sid]
            ca_rows.append((seq, "%s-%s" % (code, sid), title, v["name"], rel(v["path"], course),
                            dur_of(course, v["path"]), v["size"], "一致"))
    if ca_rows:
        chapters.append(("案例专题", ca_rows))
    notes = []
    pm = planned - covered
    fm = covered - planned
    if any(re.match(r"^13-\d+$", s) for s in covered):
        for i in range(1, 9):
            if ("ca%d" % i) in pm and ("13-%02d" % i) in covered:
                pm.discard("ca%d" % i)
        fm = {s for s in fm if not re.match(r"^13-\d+$", s)}
    if pm:
        notes.append("方案段无远端文件：%s" % sorted(pm))
    if fm:
        notes.append("远端文件无方案段：%s（按章序录入，标题未入档）" % sorted(fm))
    return emit(course, title, "视频课件", chapters, notes)


# ────────────────────────── 现代设计史 dh ──────────────────────────
def build_dh():
    course = "现代设计史"
    text = read(PLANS + "\\dh.md")
    quiz = read(PLANS + "\\dh_quiz.md")
    # quiz 索引表：| 序 | ID | 标题 | 题型 | 状态 |
    qmap = {}
    for c in parse_rows(quiz):
        if len(c) >= 3 and re.match(r"^[Cc]\d+-\d+$", c[1]):
            qmap[c[1].upper()] = c[2]
    # plan ### 章节
    cht = {}
    order = []
    cur = None
    for ln in text.splitlines():
        s = ln.strip()
        m = re.match(r"^###\s+(C0|第(\d+)章|CA)", s)
        if m:
            if m.group(1) == "C0":
                cur = "C0"; order.append(("课程总绪论", "C0"))
            elif m.group(1).startswith("CA"):
                cur = "CA"; order.append(("案例片", "CA"))
            else:
                cur = m.group(2); order.append((s[4:].strip(), cur))
            continue
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) >= 2 and re.match(r"^[Cc]\d+-\d+$", cells[0]):
                qmap.setdefault(cells[0].upper(), cells[1])
    files = {}
    for v in vids(course):
        m = re.match(r"final_dh-(.+)\.mp4", v["name"])
        if m:
            files[m.group(1).upper()] = v
    seq = 0
    chapters = []
    unmatched = []
    # 文件驱动：按章节分组
    def chap_key(sid):
        if sid.startswith("C0"):
            return "C0"
        if sid.startswith("CA"):
            return "CA"
        return sid[1:].split("-")[0]
    by_ch = {}
    for k, v in files.items():
        by_ch.setdefault(chap_key(k), []).append((k, v))
    groups = [("C0", "课程总绪论"), ("1", "第1章 现代设计的萌芽"), ("2", "第2章 现代设计的早期发展与变革"),
              ("3", "第3章 艺术与手工艺运动、新艺术运动"), ("4", "第4章 早期现代设计运动与设计商业化发展"),
              ("5", "第5章 两次世界大战间的现代主义设计运动"), ("6", "第6章 战后重建与设计新格局"),
              ("7", "第7章 丰裕社会的消费文化及其批判"), ("8", "第8章 后现代设计与多元转向"), ("CA", "案例片")]
    for key, label in groups:
        rows = []
        for sid, v in sorted(by_ch.get(key, []), key=lambda x: (int(x[0].split("-")[1]) if x[0].split("-")[1].isdigit() else 999, x[0])):
            seq += 1
            t = qmap.get(sid)
            if not t:
                unmatched.append(sid)
                t = "（分段方案 v1 外·生产扩产段，标题未入档）"
            rows.append((seq, "dh-" + sid.lower(), t, v["name"], rel(v["path"], course),
                         dur_of(course, v["path"]), v["size"], "一致"))
        if rows:
            chapters.append((label, rows))
    notes = []
    if unmatched:
        notes.append("以下 %d 段为分段方案 v1 之外的生产扩产段（标题未入档，仅知章序）：`%s`" % (len(unmatched), " ".join(sorted(unmatched))))
    pm = set(qmap) - set(files)
    if pm:
        notes.append("方案/随堂段无成片：%s" % sorted(pm))
    return emit(course, "现代设计史", "视频", chapters, notes)


# ────────────────────────── 设计标准与规范 dss ──────────────────────────
def build_dss():
    course = "设计标准与规范"
    text = read(PLANS + "\\dss.md")
    segs = {}
    for c in parse_rows(text):
        if len(c) >= 3 and re.match(r"^dss-(\d+-\d+|附-\d+)$", c[0]):
            segs[c[0][4:]] = c[1]
    files = {}
    for v in vids(course):
        m = re.match(r"final_dss-(.+)\.mp4", v["name"])
        if m:
            files[m.group(1)] = v
    seq = 0
    chapters = []
    def num_k(s):
        if s.startswith("附"):
            return 99
        return int(s.split("-")[0])
    by_ch = {}
    for k, v in files.items():
        by_ch.setdefault(num_k(k), []).append((k, v))
    for k in sorted(by_ch):
        label = "第%s章" % k if k != 99 else "附录"
        rows = []
        for sid, v in sorted(by_ch[k], key=lambda x: int(x[0].split("-")[1])):
            seq += 1
            t = segs.get(sid)
            rows.append((seq, "dss-" + sid, t or "（分段方案 v1 外·生产扩产段，标题未入档）", v["name"],
                         rel(v["path"], course), dur_of(course, v["path"]), v["size"],
                         "一致" if t else "一致（标题未入档）"))
        chapters.append((label, rows))
    notes = []
    pm = set(segs) - set(files)
    fm = set(files) - set(segs)
    if pm:
        notes.append("方案段无成片：%s" % sorted(pm))
    if fm:
        notes.append("成片无方案段：%s" % sorted(fm))
    return emit(course, "设计标准与规范", "视频课件", chapters, notes)


# ────────────────────────── 光与色彩 lightcolor ──────────────────────────
def build_lightcolor():
    course = "光与色彩"
    quiz = read(PLANS + "\\lightcolor_quiz.md")
    segs = {}
    for c in parse_rows(quiz):
        if len(c) >= 3 and re.match(r"^lightcolor-\d+-\d+$", c[1]):
            segs[c[1]] = c[2]
    # 章节标题：_staging_v1 第NN章_标题_副题.md
    stg = tree_find([course, "_staging_v1"])
    cht = {}
    if stg:
        for ch in stg["children"]:
            m = re.match(r"第(\d+)章_(.+?)\.md", ch["name"])
            if m and "_" in m.group(2):
                t, sub = m.group(2).split("_", 1)
                cht["%s" % int(m.group(1))] = "%s——%s" % (t, sub)
            elif m:
                cht["%s" % int(m.group(1))] = m.group(2)
    files = {}
    feishu = {}
    for v in vids(course):
        if v["name"].endswith("_feishu.mp4"):
            feishu[v["name"]] = v
        else:
            files[v["name"].replace(".mp4", "")] = v
    seq = 0
    chapters = []
    by_ch = {}
    for k, v in files.items():
        by_ch.setdefault(int(k.split("-")[1]), []).append((k, v))
    for k in sorted(by_ch):
        label = "第%s章 %s" % (k, cht.get("%s" % k, "")) if cht.get("%s" % k) else "第%s章" % k
        rows = []
        for sid, v in sorted(by_ch[k], key=lambda x: int(x[0].split("-")[2])):
            seq += 1
            t = segs.get(sid)
            rows.append((seq, sid, t or "（标题未入档）", v["name"] + ".mp4" if not v["name"].endswith(".mp4") else v["name"],
                         rel(v["path"], course), dur_of(course, v["path"]), v["size"],
                         "一致" if t else "一致（标题未入档）"))
        chapters.append((label, rows))
    notes = ["另 1 件 `%s`（%s B）为 lightcolor-1-01 的飞书导出版副本，非课程段，不入表。" % (
        list(feishu)[0] if feishu else "—", fmt_num(list(feishu.values())[0]["size"]) if feishu else 0)]
    pm = set(segs) - set(files)
    if pm:
        notes.append("随堂索引段无文件：%s" % sorted(pm))
    return emit(course, "光与色彩", "视频课件", chapters, notes)


# ────────────────────────── 设计基础 dsb ──────────────────────────
def build_dsb():
    course = "设计基础"
    text = read(R + "\\设计基础\\视频课件_分段方案-v1.md")
    segs = {}
    for ln in text.splitlines():
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        m = re.match(r"^dsb-(\d+-\d+|00|ca\d+)$", cells[0]) if cells else None
        if m and len(cells) >= 4:
            sid = m.group(1)
            if sid == "00":
                sid = "0-00"
            else:
                m2 = re.match(r"^(\d+)-(\d+)$", sid)
                if m2:
                    sid = "%s-%02d" % (int(m2.group(1)), int(m2.group(2)))
            t = cells[1]
            anchor = cells[3]
            refs = ""
            anchor2 = re.sub(r"\*\*种子[^；;]*[；;]?", "", anchor)
            m3 = re.match(r"^([^；;]{2,28})", anchor2)
            if m3 and re.search(r"\d", m3.group(1)):
                refs = m3.group(1).strip("＋ ").rstrip("；")
            seed = ""
            ms = re.search(r"\*\*种子\s*(\d)", anchor)
            if ms:
                seed = "〔种子%s〕" % ms.group(1)
            segs[sid] = (t + seed, refs)
    files = {}
    for v in vids(course):
        m = re.match(r"final_dsb-(.+)\.mp4", v["name"])
        if m:
            s = m.group(1)
            if s == "00":
                files["0-00"] = v
            else:
                m2 = re.match(r"^(\d+)-(\d+)$", s)
                files["%s-%02d" % (int(m2.group(1)), int(m2.group(2))) if m2 else s] = v
        elif "种子" in v["name"]:
            m = re.search(r"dsb-(\d+)-(\d+)", v["name"])
            if m:
                files["%s-%02d" % (int(m.group(1)), int(m.group(2)))] = v

    def dur_local(sid):
        cands = [sid]
        if sid == "0-00":
            cands.append("00")
        if sid.endswith("-00"):
            cands.append(sid.rsplit("-", 1)[0] + "-0")
        for c in cands:
            q = R + "\\runs\\dsb-%s\\out\\qa_report.json" % c
            if os.path.exists(q):
                sid = c
                break
        q = R + "\\runs\\dsb-%s\\out\\qa_report.json" % sid
        if os.path.exists(q):
            try:
                j = json.loads(open(q, encoding="utf-8").read())
                dv = j.get("checks", {}).get("duration", {}).get("value")
                if dv:
                    return round(float(dv), 2)
            except Exception:
                pass
        return None

    seq = 0
    chapters = []

    def num_k(s):
        if s.startswith("ca"):
            return 98
        return int(s.split("-")[0])

    def seg_sort(sid):
        p = sid.split("-")
        return int(p[1]) if len(p) > 1 and p[1].isdigit() else 0

    by_ch = {}
    for k, v in files.items():
        by_ch.setdefault(num_k(k), []).append((k, v))
    for k in sorted(by_ch):
        label = "课程绪论" if k == 0 else ("案例专题" if k == 98 else "第%d章" % k)
        rows = []
        for sid, v in sorted(by_ch[k], key=lambda x: seg_sort(x[0])):
            seq += 1
            title, refs = segs.get(sid, ("（方案未载该段，标题未入档）", ""))
            t2 = ("%s（教材 %s）" % (title, refs)) if refs else title
            rows.append((seq, "dsb-" + sid, t2, v["name"], rel(v["path"], course),
                         dur_local(sid), v["size"], "一致"))
        chapters.append((label, rows))
    notes = ["时长取自本地 runs/dsb-*/out/qa_report.json（与远端同名成片一一对应）；核验＝远端实走字节。",
             "种子段成片为长名交付件（设计基础_种子N_dsb-…_.mp4，存于 视频课件/种子N/）。"]
    pm = set(segs) - set(files)
    fm = set(files) - set(segs)
    if pm:
        notes.append("方案段无成片：%s" % sorted(pm))
    if fm:
        notes.append("成片无方案段：%s" % sorted(fm))
    return emit(course, "设计基础", "视频课件", chapters, notes)


# ────────────────────────── 环境心理学 envpsy ──────────────────────────
def build_envpsy():
    import glob
    course = "环境心理学"
    LR = R + "\\lesson-runtime\\course"
    lessons = []  # (chapter_id, lesson_id, title, duration)
    ch_titles = {}
    for chdir in sorted(glob.glob(LR + "\\chapter-*")):
        cid = chdir.rsplit("\\", 1)[1]  # chapter-XX
        chnum = int(cid.split("-")[1])
        for ldir in sorted(glob.glob(chdir + "\\lesson-*")):
            lid = ldir.rsplit("\\", 1)[1]
            jf = ldir + "\\lesson.json"
            if not os.path.exists(jf):
                continue
            j = json.loads(open(jf, encoding="utf-8").read())
            title = re.sub(r"（[^（）]*）$", "", j.get("title", "")).strip()
            dur = j.get("duration")
            if lid.endswith("chapter-intro"):
                # 章标题：第一章 章绪论——知觉：环境设计的入口
                mm = re.match(r"^第([一二三四五六七八九十\d]+)章\s+章绪论[—-]*(.+)$", title)
                if mm:
                    ch_titles[chnum] = mm.group(2).strip()
                title = "章绪论：" + (mm.group(2).strip() if mm else title)
            lessons.append((chnum, lid, title, dur))
    # 远端
    remote = {}
    for v in vids(course):
        m = re.search(r"lesson-runtime/course/(chapter-\d+)/(lesson-[^/]+)/video\.mp4$", v["path"])
        if m:
            remote[m.group(2)] = v
    # 本地 video.mp4 字节比对
    def local_size(lid):
        for g in glob.glob(LR + "\\chapter-*\\%s\\video.mp4" % lid):
            return os.path.getsize(g)
        return None
    seq = 0
    chapters = []
    cur_ch = None
    rows = []
    mism = []
    for chnum, lid, title, dur in lessons:
        if chnum != cur_ch:
            if rows:
                chapters.append((label, rows))
            cur_ch = chnum
            label = ("课程绪论" if chnum == 0 else "第%d章 %s" % (chnum, ch_titles.get(chnum, "")))
            rows = []
        seq += 1
        v = remote.get(lid)
        ls = local_size(lid)
        ok = "一致" if v and ls == v["size"] else ("字节存疑" if v else "缺文件")
        if v and ls != v["size"]:
            mism.append(lid)
        rows.append((seq, lid, title, "video.mp4", rel(v["path"], course) if v else "—",
                     dur, v["size"] if v else 0, ok))
    if rows:
        chapters.append((label, rows))
    notes = ["时长取自各 lesson 目录 lesson.json（本地 lesson-runtime 与远端同一结构）。",
             "核验＝本地 video.mp4 字节 vs 远端同路径 video.mp4 字节；%d 处不一致已标注。"
             % len(mism) + ("（清单：%s）" % mism if mism else ""),
             "网盘中「02-与课件重复的run成片」（48 件）为同内容重复副本、「03-旧版实验」（6 件）、「04-案例研究成片」（11 件）不在本表（非课件正片）。"]
    return emit(course, "环境心理学", "视频在正片/01-课件正片-lesson-runtime完整快照/lesson-runtime", chapters, notes)


BUILDERS = {
    "erg": build_erg,
    "ijc": build_ijc,
    "bsd": lambda: build_bold_course("商业空间设计", "商业空间设计", "bsd", has_r=True),
    "isd": lambda: build_bold_course("室内空间设计", "室内空间设计", "isd"),
    "color": lambda: build_bold_course("室内色彩与图案设计", "室内色彩与图案设计", "color"),
    "mui": lambda: build_bold_course("移动UI交互设计", "移动UI交互设计", "mui"),
    "dh": build_dh,
    "dss": build_dss,
    "lightcolor": build_lightcolor,
    "dsb": build_dsb,
    "envpsy": build_envpsy,
}

if __name__ == "__main__":
    todo = sys.argv[1:] or list(BUILDERS)
    for k in todo:
        try:
            BUILDERS[k]()
        except Exception as e:
            import traceback
            print("[%s] ERROR %s" % (k, e))
            traceback.print_exc()


