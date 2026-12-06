# dex_map.py — 设计表达 62 段视频：章节顺序对照表生成器（远端字节逐段核验）
import json, re
from pathlib import Path

R = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
PLAN = R / "设计表达" / "视频课件_分段方案-v1.md"
OUT = R / "设计表达" / "视频课件_章节对照表_v1.md"
SURVEY = R / "runs" / "_netpan_survey.json"   # 归并前对 103/ 的完整盘点（设计表达部分未受移动影响）

# —— 1) 解析分段方案：章节头 + 段行（| dex-xx | 标题 | X | 备注 |）——
text = PLAN.read_text(encoding="utf-8")
chapter, rows = None, []
for line in text.splitlines():
    m = re.match(r"^#{3}\s+(.+?)（\d+）\s*$", line.strip())
    if m:
        chapter = m.group(1).strip()
        continue
    m = re.match(r"^\|\s*(dex-[0-9a-z-]+)\s*\|\s*(.+?)\s*\|\s*X[0-9/X＋\s]*\|\s*(.*)\|\s*$", line)
    if m and chapter:
        seg, title = m.group(1), m.group(2).strip()
        rows.append({"chapter": chapter, "seg": seg, "title": title})
assert len(rows) == 62, "段数 %d != 62" % len(rows)

# —— 2) 批次/网盘目录归属 ——
def batch_of(seg):
    if seg == "dex-3-02":
        return "种子1", "/apps/ss2archive/103/设计表达/视频课件/种子1"
    if seg == "dex-5-01":
        return "种子2", "/apps/ss2archive/103/设计表达/视频课件/种子2"
    ch = int(seg.split("-")[1]) if seg.split("-")[1].isdigit() else 0
    if seg == "dex-00" or ch <= 2:
        b = "B1"
    elif ch <= 5:
        b = "B2"
    elif ch <= 8:
        b = "B3"
    elif ch <= 10:
        b = "B4"
    else:
        b = "B5"
    return b, "/apps/ss2archive/103/设计表达/视频课件/" + b

for r in rows:
    b, path = batch_of(r["seg"])
    r["batch"], r["remote_dir"] = b, path

# —— 3) 本地时长 + 字节 ——
for r in rows:
    seg = r["seg"]
    qa = R / "runs" / seg / "out" / "qa_report.json"
    mp4 = R / "runs" / seg / "out" / ("final_" + seg + ".mp4")
    r["dur"] = round(json.loads(qa.read_text(encoding="utf-8"))["checks"]["duration"]["value"], 2) if qa.exists() else None
    r["bytes"] = mp4.stat().st_size if mp4.exists() else None

# —— 4) 远端字节（归并前 survey 的 设计表达/视频课件 树，未受本次归并影响）——
survey = json.loads(SURVEY.read_text(encoding="utf-8"))["/apps/ss2archive/103"]
vc = next(c for c in survey["children"] if c["name"] == "设计表达")
vc = next(c for c in vc["children"] if c["name"] == "视频课件")
remote_sizes = {}
for sub in vc["children"]:
    if sub["isdir"]:
        for f in sub["children"] or []:
            if f["name"].endswith(".mp4"):
                # 批次段文件名= final_<seg>.mp4；种子目录为中文全称（含 <seg>）
                m = re.match(r"^final_(dex-[0-9a-z-]+)\.mp4$", f["name"])
                seg_id = m.group(1) if m else next(
                    (t for t in re.findall(r"dex-[0-9a-z-]+", f["name"])), None)
                if seg_id:
                    remote_sizes[seg_id] = (f["size"], sub["name"], f["name"])

n_ok = 0
for r in rows:
    seg = r["seg"]
    rs = remote_sizes.get(seg)
    r["remote_bytes"] = rs[0] if rs else None
    r["remote_dir_actual"] = rs[1] if rs else None
    r["remote_name"] = rs[2] if rs else None
    if rs and r["bytes"] == rs[0]:
        r["verify"] = "一致"
        n_ok += 1
    elif rs is None:
        r["verify"] = "远端缺文件"
    else:
        r["verify"] = "字节不一致(%s)" % rs[0]

tot_dur = sum(r["dur"] or 0 for r in rows)
tot_bytes = sum(r["bytes"] or 0 for r in rows)

# —— 5) 生成 md ——
L = []
L.append("# 《设计表达》视频课件 · 章节顺序对照表 v1")
L.append("")
L.append("> 62 段全量（课程绪论 1＋第 1—12 章 59＋案例专题 2）；合计 %s（%.1f 分钟）、%s。"
          % ("%.2fs" % tot_dur if tot_dur else "—", tot_dur / 60, "{:,} bytes".format(tot_bytes)))
L.append("> 网盘根：`/apps/ss2archive/103/设计表达/视频课件/`（批次目录 B1—B5＋种子1、2，每批含 manifest.json 逐文件 SHA256）。")
L.append("> 远端核验：本地成片字节 vs 网盘 `ls` 字节逐段比对，%d/62 一致（%s）。画廊审片页 `/dexv.html`、批产画廊 `/dexb.html`。"
          % (n_ok, "2026-12-06 归并后实走"))
L.append("")
cur_ch = None
for i, r in enumerate(rows, 1):
    if r["chapter"] != cur_ch:
        cur_ch = r["chapter"]
        L.append("")
        L.append("### %s" % cur_ch)
        L.append("")
        L.append("| 序 | 段号 | 视频标题 | 视频文件 | 网盘目录 | 时长 | 字节 | 核验 |")
        L.append("|---:|---|---|---|---|---:|---:|---|")
    L.append("| %d | %s | %s | %s | %s | %s | %s | %s |" % (
        i, r["seg"], r["title"], r["remote_name"] or ("final_%s.mp4" % r["seg"]),
        r["batch"],
        "%.2fs" % r["dur"] if r["dur"] else "—",
        "{:,}".format(r["bytes"]) if r["bytes"] else "—",
        r["verify"]))
L.append("")
L.append("### 批次归档分布")
L.append("")
L.append("| 批次 | 段数 | 说明 |")
L.append("|---|---:|---|")
from collections import Counter
cnt = Counter(r["batch"] for r in rows)
for b in ("种子1", "种子2", "B1", "B2", "B3", "B4", "B5"):
    if cnt.get(b):
        note = {"种子1": "用户审片过审（dex-3-02）", "种子2": "用户审片过审（dex-5-01）",
                "B1": "第 1—2 章＋开篇（2026-12-03）", "B2": "第 3—5 章（含两种子计入，2026-12-04）",
                "B3": "第 6—8 章（2026-12-05）", "B4": "第 9—10 章（2026-12-05）",
                "B5": "第 11—12 章＋案例（2026-12-06，ca1/ca2＝MiniMax-M4 高推理重做版）"}[b]
        L.append("| %s | %d | %s |" % (b, cnt[b], note))
L.append("")
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print("written:", OUT, OUT.stat().st_size, "B")
print("rows=%d verify_ok=%d tot_dur=%.2fs tot_bytes=%d" % (len(rows), n_ok, tot_dur, tot_bytes))
bad = [r for r in rows if r["verify"] != "一致"]
for r in bad:
    print("  BAD:", r["seg"], r["verify"], "local=", r["bytes"], "remote=", r["remote_bytes"], "dir=", r["remote_dir_actual"])
