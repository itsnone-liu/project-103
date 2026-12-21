# -*- coding: utf-8 -*-
"""模型制作教师手册 v1.0 收官：CSV＋MD 课程台账、归档台账、status_events、统计表口径。"""
import csv, json, re, hashlib
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
MAN = ROOT / "模型制作" / "_manual"
ASM = ROOT / "模型制作" / "装配"
DOCX = ASM / "模型制作_教师手册_v1.0.docx"
MDM = ASM / "模型制作_教师手册_v1.0.md"
MF = ASM / "manifest_教师手册.json"


def nb(p):
    return len(re.sub(r"\s", "", p.read_text(encoding="utf-8")))


zg = nb(MAN / "_总纲.md")
chs = [nb(MAN / f"ch{i:02d}.md") for i in range(1, 13)]
tot, mn, mx = sum(chs), min(chs), max(chs)
docx_b, md_b, mf_b = DOCX.stat().st_size, MDM.stat().st_size, MF.stat().st_size
kb = round((docx_b + md_b + mf_b) / 1024, 1)
sha = hashlib.sha256(DOCX.read_bytes()).hexdigest()
print(f"总纲 {zg} 章合计 {tot}（{mn}—{mx}）docx {docx_b} md {md_b} mf {mf_b}")

# ---------- 1) CSV ----------
CSV = ROOT / "课程课件完成情况台账_v1.csv"
raw = CSV.read_bytes()
rows = list(csv.reader(raw.decode("utf-8-sig").splitlines()))
i = next(k for k, x in enumerate(rows) if x and x[0] == "模型制作")
r = rows[i]
assert "未立项" in r[2] or "○" in r[2], r[2][:60]
r[2] = (f"● v1.0 成稿（2026-12-22）：总纲 12 节（{zg:,} 非空白字符）＋12 章六栏条目（合计 {tot:,}，"
        f"各章 {mn:,}—{mx:,}）＝{zg + tot:,} 字符；`_audit_manual.py` 审计 PASS 12/12＋总纲 PASS；"
        f"DOCX 装配 模型制作_教师手册_v1.0.docx（{docx_b:,} B）＋合册 md（{md_b:,} B）；"
        f"网盘 /apps/ss2archive/103/模型制作/装配/ 3 件逐件字节核验 PASS")
old = "余：教师手册未立项（线上实践 12/12 已收官，2026-12-22）"
assert old in r[8]
r[8] = r[8].replace(
    old,
    f"＋教师手册 v1.0（2026-12-22：总纲 12 节 {zg:,} 字＋12 章六栏 {tot:,} 字，审计 PASS，"
    f"DOCX 装配 {docx_b:,} B，网盘 装配/ 归档）；六条产线全量收官（读本＋配图＋考务＋视频＋线上实践＋教师手册）")
r[9] += (f"；教师手册 3 件（2026-12-22：模型制作_教师手册_v1.0.docx {docx_b:,} B＋"
         f"模型制作_教师手册_v1.0.md {md_b:,} B＋manifest_教师手册.json {mf_b:,} B，远端逐件字节核验 PASS）")
r[10] += "；/apps/ss2archive/103/模型制作/装配/（教师手册 v1.0 DOCX＋合册 md＋manifest_教师手册.json）"
r[11] = ("2026-12-22（教师手册 v1.0 成稿：总纲 12 节＋12 章六栏，审计 PASS 12/12，"
         "DOCX 装配＋网盘 装配/ 归档；线上实践 L07—L12 批 2 → 12/12 卡全量上线同日收官）")
nl = "\r\n" if b"\r\n" in raw else "\n"
with CSV.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator=nl)
    w.writerows(rows)
print("CSV ok")

# ---------- 2) 课程台账 MD ----------
MD = ROOT / "课程课件完成情况台账_v1.md"
t = MD.read_text(encoding="utf-8")
a = "> 最近更新：2026-12-21"
assert a in t
t = t.replace(a, "> 最近更新：2026-12-22", 1)
a = "**12 门**（2026-12-21 口径："
assert a in t
t = t.replace(a, "**13 门**（2026-12-22 口径：", 1)
a = "设计表达／室内环境设计初步／专业制图／专业效果图；"
assert a in t
t = t.replace(a, "设计表达／室内环境设计初步／专业制图／专业效果图／模型制作；", 1)
a = "无手册 9 门＝计算机辅助设计、构成（待立项）＋装饰材料与构造、景观设计基础、模型制作（未立项）＋"
assert a in t
t = t.replace(a, "无手册 8 门＝计算机辅助设计、构成（待立项）＋装饰材料与构造、景观设计基础＋", 1)

lines = t.splitlines()
hit = [k for k, l in enumerate(lines) if l.startswith("| **模型制作**")]
assert len(hit) == 1, hit
cells = lines[hit[0]].split("|")
assert len(cells) == 10, len(cells)  # '', 读本, 手册, 配图, 视频, 考务, 线上, 综合, 备注, ''
cells[3] = (" ● **教师手册 v1.0 成稿（2026-12-22）**：总纲 12 节（"
            f"{zg:,} 非空白字符）＋12 章六栏条目（合计 {tot:,}，各章 {mn:,}—{mx:,}）"
            f"＝{zg + tot:,} 字符；六栏＝教学目标（对应考核要求）／重点与难点／线上课堂活动建议／"
            "参考答案要点／常见失误与纠正／作业反馈与评分建议；每章含演示暂停点＋L 卡投屏（/mzlab/）；"
            f"`_audit_manual.py` 审计 PASS 12/12＋总纲 PASS；DOCX 装配（{docx_b:,} B）＋合册 md（{md_b:,} B）；"
            "网盘 装配/ 3 件逐件字节核验 ")
assert "教师手册未立项" in cells[8]
cells[8] = cells[8].replace(
    "余：教师手册未立项（线上实践 12/12 已于 2026-12-22 收官）",
    f"＋教师手册 v1.0（2026-12-22：总纲 12 节＋12 章六栏，审计 PASS，DOCX 装配 {docx_b:,} B，网盘 装配/ 归档）")
assert "教师手册未立项" not in cells[8]
lines[hit[0]] = "|".join(cells)

# §6 变更记录：新行插到 2026-12-22 首行之前
k6 = next(k for k, l in enumerate(lines) if l.startswith("| 2026-12-22 | 模型制作（05420） | **线上实践 L07—L12"))
row6 = ("| 2026-12-22 | 模型制作（05420） | **教师手册 v1.0 成稿（总纲 12 节＋12 章六栏）→ 全链收官** | "
        f"① **总纲**：`模型制作/_manual/_总纲.md` 12 节 {zg:,} 非空白字符（课程定位与教学口径／全书知识地图／学时分配 64＋48／"
        f"能力链与 CP1—CP6／作业与过程反馈／作业评价量规／条目模板使用说明／线上课堂运行建议／工具与资料／差异化教学／"
        f"综合实训与收束／使用说明），口径沿用 `_book_bible.md` v1.0 冻结包；② **12 章六栏**：`_manual/ch01—ch12.md` 合计 {tot:,}"
        f"（各章 {mn:,}—{mx:,}，窗 8,000—9,000），六栏＝教学目标（对应考核要求）／重点与难点／线上课堂活动建议／参考答案要点／"
        f"常见失误与纠正／作业反馈与评分建议，含演示暂停点＋L 卡投屏（/mzlab/ 12 页）、想一想 4 题答案要点；"
        f"③ **审计**：`_audit_manual.py` PASS 12/12＋总纲 PASS（禁语 0、术语漂移 0、六栏齐、字数入窗）；"
        f"④ **装配**：`_assemble_docx_manual.py` → `装配/模型制作_教师手册_v1.0.docx`（{docx_b:,} B）＋合册 md（{md_b:,} B）；"
        f"⑤ **归档**：`/apps/ss2archive/103/模型制作/装配/` 3 件（DOCX＋md＋manifest_教师手册.json），REMOTE_CHECK 3/3 PASS；"
        "⑥ **台账**：CSV/MD（教师手册 12→13 门，模型制作缺手册→全链齐）＋归档台账＋status_events＋103 统计表口径 | 待填 |")
lines.insert(k6, row6)

# §7 归档行：插到模型制作 线上实践 行之后
k7 = next(k for k, l in enumerate(lines) if l.startswith("| 模型制作（05420） | 线上实践 L01—L12"))
row7 = ("| 模型制作（05420） | 教师手册 v1.0（总纲 12 节＋12 章六栏＋合册 md＋manifest） | **已归档（2026-12-22）** | "
        f"`/apps/ss2archive/103/模型制作/装配/`：3 件/{kb} KB——`模型制作_教师手册_v1.0.docx`（{docx_b:,} B，SHA256 `{sha[:12]}…`）＋"
        f"`模型制作_教师手册_v1.0.md`（{md_b:,} B，合册）＋`manifest_教师手册.json`（{mf_b:,} B，逐件 SHA256）；远端 ls 逐件字节核对 PASS |")
lines.insert(k7 + 1, row7)
MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("MD ok")

# ---------- 3) 归档台账 ----------
ARC = ROOT / "文件存储与网盘归档台账_v1.md"
a_lines = ARC.read_text(encoding="utf-8").splitlines()
k = next(k for k, l in enumerate(a_lines) if l.startswith("> **2026-12-22 增量（模型制作线上实践 L07—L12 批 2 收官"))
banner = (f"> **2026-12-22 增量（模型制作教师手册 v1.0 成稿归档）**：`103/模型制作/装配/` 3 件/{kb} KB——"
          f"`模型制作_教师手册_v1.0.docx`（{docx_b:,} B，总纲 12 节＋12 章六栏，审计 PASS 12/12）＋"
          f"`模型制作_教师手册_v1.0.md`（{md_b:,} B，合册）＋`manifest_教师手册.json`（{mf_b:,} B，逐件 SHA256）；"
          "REMOTE_CHECK：ls 逐件字节核对 **3/3 全对**。")
a_lines.insert(k, banner)
kr = next(k for k, l in enumerate(a_lines) if l.startswith("| 模型制作·线上实践 |"))
arow = (f"| 模型制作·装配（教师手册） | `103/模型制作/装配/` | 3 | {kb} KB | "
        f"`模型制作_教师手册_v1.0.docx`（{docx_b:,} B，总纲 12 节＋12 章六栏，`_audit_manual.py` PASS 12/12）＋"
        f"`模型制作_教师手册_v1.0.md`（{md_b:,} B，合册）＋`manifest_教师手册.json`（{mf_b:,} B，逐件 SHA256）；"
        "REMOTE_CHECK PASS 3 files | 2026-12-22 |")
a_lines.insert(kr + 1, arow)
ARC.write_text("\n".join(a_lines) + "\n", encoding="utf-8")
print("ARC ok")

# ---------- 4) status_events ----------
SE = ROOT / "_labs" / "status_events.json"
ev = json.loads(SE.read_text(encoding="utf-8"))
ev.append({"time": "2026-12-22", "event": (
    f"模型制作（05420）教师手册 v1.0 成稿收官：总纲 12 节（{zg:,} 非空白字符）＋ch01—ch12 六栏条目"
    f"（合计 {tot:,}，各章 {mn:,}—{mx:,}）＝{zg + tot:,} 字符；六栏＝教学目标（对应考核要求）／重点与难点／"
    "线上课堂活动建议／参考答案要点／常见失误与纠正／作业反馈与评分建议；`_audit_manual.py` PASS 12/12＋总纲 PASS；"
    f"DOCX 装配 模型制作_教师手册_v1.0.docx（{docx_b:,} B）＋合册 md（{md_b:,} B）；"
    "归档 /apps/ss2archive/103/模型制作/装配/ 3 件（REMOTE_CHECK PASS）；台账 CSV/MD＋归档台账＋103 统计表口径更新"
    "（教师手册 12→13 门，模型制作缺手册→全链齐）")})
SE.write_text(json.dumps(ev, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("status_events", len(ev))

# ---------- 5) 统计表生成器口径 ----------
MK = ROOT / "_labs" / "_mk_status_table.py"
s = MK.read_text(encoding="utf-8")
old = '"模型制作": "全链齐（视频 62/62＋随堂 62 题＋线上实践 12/12 卡，2026-12-22；缺教师手册）",'
assert old in s
s = s.replace(old, '"模型制作": "全链齐（读本 12 章＋配图 96＋视频 62/62＋随堂 62 题＋线上实践 12/12 卡＋教师手册 v1.0，2026-12-22）",')
MK.write_text(s, encoding="utf-8")
print("_mk_status_table ok")
