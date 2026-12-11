# _tcheck_b2.py — B2 topic 独立盘验（不信子代理自报）：八板块/字窗/对证位/互链/禁点/软件名泄漏
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FIGS = ROOT / "计算机辅助设计" / "_figures" / "png"

B2 = ["cad-3-01", "cad-3-03", "cad-3-04", "cad-3-05", "cad-3-06",
      "cad-4-01", "cad-4-02", "cad-4-03", "cad-4-04", "cad-4-05",
      "cad-5-01", "cad-5-02", "cad-5-03", "cad-5-04", "cad-5-05"]

NEEDED = ["## 成片规格", "## 六节时长预算", "## 必讲锚点", "## 画面分节", "## 对证位", "## 禁止事项"]
# 软件品牌名（G'' 泄漏扫描；「CAD/计算机辅助设计」课程名除外）
BRANDS = ["AutoCAD", "SketchUp", "3ds Max", "3Ds Max", "Revit", "中望", "Rhino", "犀牛",
          "Blender", "Cinema 4D", "V-Ray", "Corona", "Enscape", "Lumion", "Photoshop", "Illustrator",
          "InDesign", "CorelDRAW", "SolidWorks", "CATIA", "UG NX", "FreeCAD", "LibreCAD", "CAD 软件"]
BRAND_PATTERNS = [r"(?<!今)天正"]
bad = 0
for seg in B2:
    p = ROOT / "runs" / seg / f"topic-{seg}.md"
    if not p.exists():
        print(f"{seg}: 缺文件!!")
        bad += 1
        continue
    t = p.read_text(encoding="utf-8-sig")
    probs = []
    # 1 八板块
    miss = [h for h in NEEDED if h not in t]
    if miss:
        probs.append("缺板块:" + "/".join(miss))
    # 2 字窗声明
    if not re.search(r"1450[—\-–\s]*1475", t):
        probs.append("字数窗未声明 1450—1475")
    # 3 对证位：教材图X-M＋≈时间窗＋句号（节内）；fig ascii 名（全文——stage_assets 全文提取）
    m = re.search(r"## 对证位(.{0,1200})", t, re.S)
    if m:
        seg_text = m.group(1)
        if not re.search(r"教材图\s*\d-\d", seg_text):
            probs.append("对证位节无 教材图X-M")
        win = re.search(r"≈\s*\d+(?:\.\d+)?\s*[—–-]\s*\d+(?:\.\d+)?s", seg_text)
        if not win:
            probs.append("对证位无 ≈ 时间窗")
        if not re.search(r"第\s*\d+", seg_text):
            probs.append("对证位无句号")
        figs = set(re.findall(r"fig-(\d-\d)", t))
        if not figs:
            probs.append("全文无 fig ascii 名（预置失效）")
        for f in figs:
            if not (FIGS / f"fig-{f}.png").exists():
                probs.append(f"fig-{f}.png 源缺")
    else:
        probs.append("无对证位节")
    # 4 句区间连续（六节表 6 行）
    spans = re.findall(r"\|\s*\d+\s*[—–-]\s*(\d+)\s*\|", t)
    if spans:
        top = int(spans[-1])
        if top not in (50, 51, 52):
            probs.append(f"末节句号={top} 非 50—52")
    # 5 互链
    if not re.search(r"下一张|下一段|下一章|尾接|片尾预告", t):
        probs.append("无片尾预告链")
    # 6 禁点名段 ID
    zb = re.search(r"## 禁止事项(.{0,1500})", t, re.S)
    if not zb or not re.search(r"cad-\d", zb.group(1)):
        probs.append("禁止事项未点名段 ID")
    # 7 软件名泄漏
    for b in BRANDS:
        if b in t:
            probs.append(f"品牌名泄漏:{b}")
    for pat in BRAND_PATTERNS:
        if re.search(pat, t):
            probs.append(f"品牌名泄漏:{pat}")
    # 8 时长合计
    tot = 0
    for m2 in re.finditer(r"\|\s*\d+—\d+\s*\|\s*(\d+(?:\.\d+)?)\s*\|", t):
        tot += float(m2.group(1))
    if tot and not (270 <= tot <= 320):
        probs.append(f"六节合计={tot:.0f}s 出带")
    if probs:
        print(f"{seg}: " + "；".join(probs))
        bad += 1
    else:
        print(f"{seg}: ✓（{p.stat().st_size:,}B）")
print("---")
print("盘验结果：", "全绿" if bad == 0 else f"{bad} 段有问题")
sys.exit(1 if bad else 0)
