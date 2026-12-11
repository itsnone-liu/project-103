# -*- coding: utf-8 -*-
"""_cad_b1_topic_check.py — B1 五份 topic 自检：板块齐全/句区间闭合/对证位/互链链/关键数字。"""
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
SEGS = ["cad-2-01", "cad-2-02", "cad-2-03", "cad-2-04", "cad-2-05"]
NEXT = {"cad-2-01": "cad-2-02", "cad-2-02": "cad-2-03", "cad-2-03": "cad-2-04",
        "cad-2-04": "cad-2-05", "cad-2-05": "cad-3-01"}

# 关键数字抽查（每段必须出现的教材口径数字/算式）
KEY = {
    "cad-2-01": ["五百", "一百", "五张", "第三轮", "三下", "一小时", "cad-1-04", "教材图 2-1"],
    "cad-2-02": ["23", "25", "24", "27", "86", "900", "89.4", "M-03", "六窗洞", "教材图 2-2"],
    "cad-2-03": ["420×297", "16.54", "11.69", "1191", "842", "4961", "3508", "一百万", "一千七百四十万",
                 "十七倍", "3MB", "50MB", "300 dpi", "教材图 2-6", "CAD-L02"],
    "cad-2-04": ["329", "14", "86", "23", "41", "118", "47", "1.4", "2.5", "320", "61", "84", "教材图 2-7"],
    "cad-2-05": ["三块黑斑", "凌晨三点", "五分钟", "四代工具", "cad-3-01", "教材图 2-4"],
}

ok_all = True
for seg in SEGS:
    p = ROOT / "runs" / seg / f"topic-{seg}.md"
    t = p.read_text(encoding="utf-8")
    errs = []
    # 1 八板块
    for h in ["## 成片规格", "## 六节时长预算", "## 必讲锚点", "## 画面分节", "## 对证位", "## 禁止事项"]:
        if h not in t:
            errs.append(f"缺板块 {h}")
    # 2 句区间（六节表行）
    rows = re.findall(r"\|\s*[一二三四五六]\s*\|\s*(\d+)[—-](\d+)\s*\|\s*(\d+)s", t)
    if len(rows) != 6:
        errs.append(f"六节表行数={len(rows)}")
    else:
        spans = [(int(a), int(b)) for a, b, _ in rows]
        tot = sum(b - a + 1 for a, b in spans)
        contig = all(spans[i][1] + 1 == spans[i + 1][0] for i in range(5))
        first1 = spans[0][0] == 1
        dur = sum(int(c) for _, _, c in rows)
        if not (50 <= tot <= 52):
            errs.append(f"句数总和={tot}")
        if not (contig and first1):
            errs.append(f"句区间不连续 {[s for s in spans]}")
        if not (270 <= dur <= 320):
            errs.append(f"六节时长合计={dur}s")
    # 3 规格声明
    if "50—52 句" not in t:
        errs.append("缺 50—52 句声明")
    if "1450—1550" not in t:
        errs.append("缺 1450—1550 字声明")
    # 4 对证位行：图号＋时间＋句号
    m = re.search(r"教材图 2-\d[^\n]*?出现一次：\*\*≈([\d.]+)—([\d.]+)s（第\s*(\d+)[—-]\s*(\d+)\s*句）", t)
    if not m:
        errs.append("对证位时间/句号格式不符")
    # 5 互链（下一张）
    if NEXT[seg] not in t:
        errs.append(f"缺下一张 {NEXT[seg]}")
    # 6 红线点名（G'' 代称族：二维制图软件/建模软件/渲染器，任一命中即可）
    if not re.search(r"二维制图软件|建模软件|渲染器", t):
        errs.append("G'' 工具代称缺失（二维制图软件/建模软件族）")
    for kw in ["零软件界面", "深底", "#E9F0EE", "字幕", "教学假设"]:
        if kw not in t:
            errs.append(f"禁止事项/红线缺关键词 {kw}")
    # 7 关键数字
    miss = [k for k in KEY[seg] if k not in t]
    if miss:
        errs.append(f"缺关键数字/锚 {miss}")
    st = "PASS" if not errs else "FAIL"
    if errs:
        ok_all = False
    span_txt = ""
    if rows and len(rows) == 6:
        span_txt = f"｜句={rows[0][0]}—{rows[-1][1]} 区间连续｜六节={sum(int(c) for _, _, c in rows)}s"
    ev = ""
    if m:
        ev = f"｜对证位 {m.group(0)[:60]}"
    print(f"[{seg}] {st}{span_txt}{ev}")
    for e in errs:
        print(f"    - {e}")

print("=" * 60)
print("总判：", "全部 PASS" if ok_all else "存在 FAIL——修后再报")
