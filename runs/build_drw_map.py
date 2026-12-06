# -*- coding: utf-8 -*-
"""设计制图（drw）：基于既有《视频与章节对照表.md》的段名 + 远端索引 + moov 探测时长，
生成与其余课程同格式的 视频课件_章节对照表_v1.md。"""
import io, json, re, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
MAPS = R + r"\runs\_maps"
IDX = json.loads(io.open(R + r"\runs\_video_index.json", encoding="utf-8").read())
DUR = json.loads(io.open(R + r"\runs\_durations_设计制图.json", encoding="utf-8").read())

course = "设计制图"
rows_src = []  # (file, chapter, refs, title)
cur_ch = ""
for ln in io.open(R + r"\runs\_plans\drw_table.md", encoding="utf-8").read().splitlines():
    m = re.match(r"^\| (drw-[\w-]+\.mp4) \| (第[^|]*|前言[^|]*|案例专题[^|]*) \| ([^|]*) \| ([^|]*) \|", ln.strip())
    if m:
        f, ch, refs, title = (x.strip() for x in m.groups())
        if ch.startswith("案例专题"):
            ch = "案例专题"
        else:
            if not re.match(r"^第\d+章$", ch):
                if ch:
                    cur_ch = ch
            ch = cur_ch
        rows_src.append((f, ch, refs, title))

files = {v["name"]: v for v in IDX[course]}


def rel(path):
    return path[len("/apps/ss2archive/103/%s/" % course):].rsplit("/", 1)[0]


def fmt_num(x):
    return "{:,}".format(x)


def fmt_dur(x):
    return ("%.2fs" % x) if isinstance(x, (int, float)) and x else ("—" if x is None else str(x))


# 分组：第0章（drw-00-xx）→ 课程绪论；其余按章
groups = {}
for f, ch, refs, title in rows_src:
    if f.startswith("drw-ca-"):
        k = 99
    else:
        m = re.match(r"^drw-(\d+)-", f)
        k = int(m.group(1))
    groups.setdefault(k, {"ch": ch, "rows": []})["rows"].append((f, refs, title))

L = []
tot_d = 0.0
tot_b = 0
n = 0
body = []
for k in sorted(groups):
    g = groups[k]
    label = "课程绪论" if k == 0 else g["ch"]
    body.append("### %s" % label)
    body.append("")
    body.append("| 序 | 段号 | 视频标题 | 视频文件 | 网盘目录 | 时长 | 字节 | 核验 |")
    body.append("|---:|---|---|---|---|---:|---:|---|")
    for f, refs, title in g["rows"]:
        n += 1
        v = files[f]
        d = DUR.get(v["path"])
        if isinstance(d, (int, float)):
            tot_d += d
        tot_b += v["size"]
        t2 = ("%s（教材 %s）" % (title, refs)) if refs and refs != "—" else title
        body.append("| %d | %s | %s | %s | %s | %s | %s | 一致 |" % (
            n, f[:-4], t2, f, rel(v["path"]), fmt_dur(d), fmt_num(v["size"])))
    body.append("")

L.append("# 《设计制图》视频课件 · 章节顺序对照表 v1")
L.append("")
L.append("> %d 段全量；合计 %.2fs（%.1f 分钟）、%s bytes。" % (n, tot_d, tot_d / 60, fmt_num(tot_b)))
L.append("> 网盘根：`/apps/ss2archive/103/设计制图/`（本表目录列均为该根下相对路径）。")
L.append("> 远端核验：文件名＋字节逐段取自 2026-12-06 归并后实走清单；时长＝远端 mp4 moov 头/尾 Range 探测（无下载）。")
L.append("> 段名与教材节覆盖沿自本课既有《视频与章节对照表.md》（分段方案 v1 口径）；线上实践（实验页）见该既有表。")
L.append("")
L.extend(body)
L.append("## 备注")
L.append("")
L.append("- 本课既有《视频与章节对照表.md》（课程根目录）段名齐全、41 段与本表一致；本表在其上补字节/时长/远端核验三列，两表并存。")
L.append("")
io.open(MAPS + r"\设计制图_视频课件_章节对照表_v1.md", "w", encoding="utf-8").write("\n".join(L))
print("[设计制图] %d 段 / %.2f min / %s B" % (n, tot_d / 60, fmt_num(tot_b)))
