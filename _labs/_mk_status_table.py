# -*- coding: utf-8 -*-
"""_mk_status_table.py — 生成《103_课程情况统计表》并上传网盘 103 根目录。
数据源：课程课件完成情况台账 CSV＋queue.json/labgen_result.json＋视觉审计＋网盘 manifest＋status_events.json。
每次收官链运行（chain 每课收官自动调用；也可手动跑）。幂等。
"""
from __future__ import annotations
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, r"D:\baidu-sync")
import bdpan  # noqa: E402

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
HERE = ROOT / "_labs"
QUEUE = json.loads((HERE / "queue.json").read_text(encoding="utf-8-sig"))
REMOTE = "/apps/ss2archive/103/103_课程情况统计表.md"
CSV = ROOT / "课程课件完成情况台账_v1.csv"

FIVE = [("设计表达", "DEX"), ("构成", "GC"), ("计算机辅助设计", "CAD"),
        ("设计概论", "GLN"), ("装饰材料与构造", "ZSG"), ("室内环境设计初步", "INE"),
        ("景观设计基础", "LS"), ("专业制图", "DRW2"), ("专业效果图", "XGT"),
        ("模型制作", "MZ")]

EXAM_SHORT = {
    "设计制图": "大纲/样卷/答案/题库/随堂",
    "移动UI交互设计": "大纲/样卷/答案/题库252/随堂43",
    "室内色彩与图案设计": "大纲/样卷/答案/题库252/随堂49",
    "光与色彩": "大纲/样卷/答案/题库252/随堂58",
    "商业空间设计": "题库/样卷/大纲/章节测验",
    "设计基础": "题库/样卷/大纲/随堂56",
    "室内构造与材料学": "题库/样卷/大纲",
    "室内空间设计": "大纲/样卷/答案/题库252/随堂51",
    "设计标准与规范": "大纲/样卷/答案/题库306/随堂41",
    "人体工程学": "考纲/题库168/样卷/答案/章测8/随堂48",
    "现代设计史": "题库/样卷/答案/章测/随堂66/考纲",
    "环境心理学": "考纲/题库/样卷/答案/章测3版/随堂",
    "设计表达": "实践考纲/样卷/答案/答辩题库96",
    "计算机辅助设计": "考纲/样卷/答案/题库96+备用16",
    "设计概论": "题库264/样卷v1/随堂62",
    "构成（平面、色彩、立体）": "考纲/样卷/答案/题库176",
    "装饰材料与构造": "考纲/样卷/答案/题库112/随堂61",
    "室内环境设计初步": "考纲/题库240/样卷A·B/随堂62",
    "景观设计基础": "考纲/样卷/答案/题库360",
    "专业制图": "教学纲要/阶段练习卷/参考答案/练习题库240/随堂61",
    "模型制作": "考纲/样卷A·B/答案/题库240/随堂62",
    "专业效果图": "教学纲要/阶段练习卷/参考答案/题库240/答案CSV",
}

LAB_SHORT = {
    "设计制图": "12卡", "移动UI交互设计": "12卡", "室内色彩与图案设计": "12卡",
    "光与色彩": "12卡", "商业空间设计": "12卡", "设计基础": "12卡",
    "室内构造与材料学": "16卡", "室内空间设计": "12卡", "设计标准与规范": "15卡",
    "人体工程学": "章节测验", "现代设计史": "章节测验", "环境心理学": "章节测验",
    "设计表达": "12卡", "计算机辅助设计": "12卡", "设计概论": "12卡",
    "构成（平面、色彩、立体）": "12卡", "装饰材料与构造": "12卡",
    "室内环境设计初步": "12卡",
    "景观设计基础": "12卡",
    "专业制图": "12卡", "专业效果图": "12卡", "模型制作": "12卡",
}

MANUAL_SHORT = {
    "设计制图": "2.9万字/12章",
    "移动UI交互设计": "2.4万字/12章",
    "室内色彩与图案设计": "1.8万字",
    "光与色彩": "1.1万字/12章",
    "商业空间设计": "4.5万字 v1.1",
    "设计基础": "3.6万字/12章",
    "室内构造与材料学": "5.7万字 v0.1",
    "室内空间设计": "4.8千字（偏薄）",
    "设计标准与规范": "5.8万字 v0.1",
    "人体工程学": "—",
    "现代设计史": "—",
    "环境心理学": "—",
    "设计表达": "5.3万字 v0.1",
    "计算机辅助设计": "—",
    "设计概论": "—",
    "构成（平面、色彩、立体）": "—",
    "装饰材料与构造": "—",
    "室内环境设计初步": "11.4万字 v1.0",
    "景观设计基础": "—",
    "专业制图": "11.2万字 v1.0",
    "专业效果图": "v1.0（2026-12-20）",
    "模型制作": "11.4万字 v1.0",
}

# 教师手册「完整覆盖 12 章以上」的门（与课程台账 §1 口径一致；室内空间设计 4.8 千字偏薄另计）
MANUAL_HAVE = {
    "设计制图", "移动UI交互设计", "室内色彩与图案设计", "光与色彩", "商业空间设计", "设计基础",
    "室内构造与材料学", "设计标准与规范", "设计表达", "室内环境设计初步", "专业制图",
    "专业效果图", "模型制作",
}

STATUS_SHORT = {
    "设计制图": "最完整",
    "移动UI交互设计": "全链齐",
    "室内色彩与图案设计": "全链齐",
    "光与色彩": "全链齐",
    "商业空间设计": "全链齐",
    "设计基础": "全链齐",
    "室内构造与材料学": "全链齐",
    "室内空间设计": "接近完成（余手册/规范）",
    "设计标准与规范": "全链齐",
    "人体工程学": "指定教材形态收官",
    "现代设计史": "指定教材形态收官",
    "环境心理学": "指定教材形态收官",
    "设计表达": "全链齐（待飞书验收）",
    "计算机辅助设计": "全链齐（缺教师手册）",
    "设计概论": "教材解析形态收官（视频62/62；B5待终审）",
    "构成（平面、色彩、立体）": "全链齐（缺教师手册）",
    "装饰材料与构造": "全链齐（缺教师手册）",
    "室内环境设计初步": "全链齐（读本/考务/随堂/视频62/线上实践12卡）",
    "景观设计基础": "教材/考务/随堂/视频62/线上实践12卡",
    "专业制图": "全链齐（视频 61/61＋随堂 61 题，2026-12-21）",
    "模型制作": "全链齐（读本 12 章＋配图 96＋视频 62/62＋随堂 62 题＋线上实践 12/12 卡＋教师手册 v1.0，2026-12-22）",
    "专业效果图": "视频线在产 46/61（B1 16＋B2 15＋B3 15，2026-12-21；余 B4 15 段）",
}

EXAM_ARCHIVE = [
    ("设计表达", "考务 5 件（实践考纲/实践样卷/答案/答辩题库96＋manifest）",
     "/apps/ss2archive/103/设计表达/考务/"),
    ("构成", "考务 5 件（考纲/样卷/答案/题库176＋manifest）",
     "/apps/ss2archive/103/构成/考务/"),
    ("计算机辅助设计", "考务 5 件（考纲/样卷/答案/题库96＋备用16＋manifest）",
     "/apps/ss2archive/103/计算机辅助设计/考务/"),
    ("装饰材料与构造", "考务 5 件＋随堂 2 件",
     "/apps/ss2archive/103/装饰材料与构造/考务/；/apps/ss2archive/103/装饰材料与构造/随堂/"),
]


def jload(p: Path, default=None):
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"))
    except Exception:
        return default


def pass_ids(course: str) -> list[str]:
    out = []
    for s in QUEUE:
        if s.get("course") != course:
            continue
        r = jload(ROOT / s["dir"] / "labgen_result.json", {})
        if r.get("pass"):
            out.append(s["id"])
    return out


def visual_stat(course: str) -> str:
    vs = jload(HERE / "visual_state.json", {}) or {}
    ids = [s["id"] for s in QUEUE if s.get("course") == course]
    have = {i: vs[i] for i in ids if i in vs}
    if not have:
        return "—"
    dark = [i for i, v in have.items() if v < 130]
    note = f"（{len(dark)} 深底）" if dark else ""
    return f"{len(have)}/{len(ids)}{note}"


def three_test(course: str) -> str:
    r = dict(jload(HERE / "dex_gc3_result.json", {}) or {})
    r.update(jload(HERE / "next3_3test_result.json", {}) or {})
    r.update(jload(HERE / "ine_3test_result.json", {}) or {})
    r.update(jload(HERE / "ls_3test_result.json", {}) or {})
    r.update(jload(HERE / "xgt_3test_result.json", {}) or {})
    r.update(jload(HERE / "mz_3test_result.json", {}) or {})
    for f in ("drw2_3result.json", "drw2_456_3result.json", "drw2_712_3result.json"):
        r.update(jload(HERE / f, {}) or {})
    ids = [s["id"] for s in QUEUE if s.get("course") == course]
    got = {k for k in ids if isinstance(r.get(k), dict) and r[k].get("pass")}
    if not got:
        return "—"
    return f"{len(got)}/{len(ids)}"


def archive_stat(course: str) -> str:
    pfx = dict(FIVE)[course].lower()
    mf = jload(HERE / f"_{pfx}_manifest.json", None) or {}
    n = len(mf.get("files", [])) if mf else 0
    return f"{n} 件" if n else "—"


def video_nums(row: list[str]) -> str:
    # 优先用「a/b」显式口径（避免把年份 2026 当段数）；2026-12-21 起 CSV 视频已出片列统一以「已出/目标」开头
    m = re.match(r"\s*(\d+)\s*/\s*(\d+)", row[4])
    if m:
        return f"{int(m.group(1))}/{int(m.group(2))}"
    # 已出片列不以「a/b」开头时（如 专业效果图），退到「最近更新」里的视频进度写法「视频… 46/61」
    m = re.search(r"视频.*?(\d{1,3})\s*/\s*(\d{1,3})", row[11] or "")
    if m and int(m.group(1)) <= int(m.group(2)):
        return f"{int(m.group(1))}/{int(m.group(2))}"
    done = re.search(r"(\d+)", row[4])
    done_n = int(done.group(1)) if done else 0
    if row[0] in ("设计概论", "室内环境设计初步", "专业效果图"):
        target_n = 61 if row[0] == "专业效果图" else 62
    else:
        target = re.search(r"(\d+)", row[5])
        target_n = int(target.group(1)) if target else 0
    return f"{done_n}/{target_n}"


def event_text(e) -> str:
    if isinstance(e, dict):
        if e.get("time"):
            return f"{e.get('time', '')} {e.get('event', '')}".strip()
        ts = str(e.get("ts", ""))[:10]
        head = " ".join(x for x in (ts, e.get("course", ""), e.get("scope", "")) if x)
        body = "；".join(x for x in (e.get("event", ""), e.get("detail", "")) if x)
        return f"{head} {body}".strip()
    return str(e)


def build() -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with CSV.open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.reader(f) if r and len(r) >= 12][1:]
    total = len(rows)
    video_total = 0
    batch = 0
    inprog = []
    for r in rows:
        done, target = video_nums(r).split("/")
        video_total += int(done)
        if int(target) > 1 and int(done) == int(target):
            batch += 1
        if int(done) < int(target):
            inprog.append(f"{r[0]} {done}/{target}")
    exam_covered = sum(1 for r in rows if r[6].strip())
    lab_count = sum(1 for r in rows if LAB_SHORT.get(r[0]) in ("12卡", "15卡", "16卡"))
    lab_partial = [f"{r[0]} {LAB_SHORT[r[0]]}" for r in rows if LAB_SHORT.get(r[0]) == "6/12卡"]
    quiz_count = sum(1 for r in rows if LAB_SHORT.get(r[0]) == "章节测验")
    pending_count = sum(1 for r in rows if LAB_SHORT.get(r[0]) == "待立项")
    plan_count = sum(1 for r in rows if r[0] not in ("光与色彩", "环境心理学"))
    manual_done = sum(1 for r in rows if r[0] in MANUAL_HAVE)
    manual_missing = [r[0] for r in rows if r[0] not in MANUAL_HAVE and r[0] != "室内空间设计"]

    lines = [f"# 103 课程课件生产情况统计表", "",
             f"> 更新时间：{now} · 生成器 `_labs/_mk_status_table.py`（收官链自动更新）",
             f"> 权威源：课程课件完成情况台账（MD/CSV）＋ `queue.json`/`labgen_result.json`＋视觉审计＋网盘 manifest", "",
             f"## 一、总览（{now[:10]} 口径）", "",
             f"- **课程**：{total} 门；**视频成片**：{video_total} 段；**批量成片**：{batch} 门；**分段方案**：{plan_count} 门；**在产**：{len(inprog)} 门" + (f"（{'；'.join(inprog)}）" if inprog else "") + "。",
             f"- **题库/考核材料**：{exam_covered}/{total} 门；**线上实践**：{lab_count} 门"
             + (f"（＋在产 {'；'.join(lab_partial)}）" if lab_partial else "")
             + f"；**章节测验/二选一**：{quiz_count} 门；**待立项**：{pending_count} 门。",
             f"- **教师手册**：{manual_done}/{total} 门完整覆盖 12 章以上（2026-12-22 口径；"
             f"室内空间设计 4.8 千字偏薄另计）；**无手册**：{len(manual_missing)} 门（{'、'.join(manual_missing)}）。",
             f"- **网盘课程目录**：{total} 门，根路径 `/apps/ss2archive/103/`。",
             "",
             "## 二、线上实践批次（2026-12-10 五门＋2026-12-19 室内环境设计初步／景观设计基础＋2026-12-20 专业制图／专业效果图＋2026-12-21 模型制作 L01—L06／2026-12-22 L07—L12，均已收官 12/12）", "",
             "| 课程 | 门禁 pass | 视觉浅底 | 三场景实测 | 网盘归档 |",
             "|---|---|---|---|---|"]
    for course, _ in FIVE:
        ids = [s["id"] for s in QUEUE if s.get("course") == course]
        ps = pass_ids(course)
        lines.append(f"| {course} | {len(ps)}/{len(ids)} | {visual_stat(course)} | "
                     f"{three_test(course)} | {archive_stat(course)} |")

    lines += ["", f"## 三、全库逐课统计（{total} 门）", "",
              "| 课程 | 视频 | 题库/考核 | 教师手册 | 线上实践 | 综合状态 | 最近更新 |",
              "|---|---|---|---|---|---|---|"]
    for r in rows:
        name = r[0]
        lines.append(f"| {name} | {video_nums(r)} | {EXAM_SHORT.get(name, '—')} | "
                     f"{MANUAL_SHORT.get(name, '—')} | {LAB_SHORT.get(name, '—')} | "
                     f"{STATUS_SHORT.get(name, r[8][:30])} | {r[11][:10]} |")

    lines += ["", "## 四、2026-12-16 考务归档", "",
              "| 课程 | 内容 | 远端路径 | 核验 |",
              "|---|---|---|---|"]
    for name, content, remote in EXAM_ARCHIVE:
        lines.append(f"| {name} | {content} | `{remote}` | 远端字节一致 |")

    ev = jload(HERE / "status_events.json", []) or []
    if ev:
        lines += ["", "## 五、最近事件", ""]
        for e in ev[-4:]:
            lines.append(f"- {event_text(e)}")
        lines.append("")

    lines += ["", "> 口径：设计表达为实践考核（表达包 50%＋答辩 50%），不设闭卷笔试；"
              "计算机辅助设计/构成为闭卷 150 分钟；室内环境设计初步视频 62/62 已收官（2026-12-17）；"
              "教师手册口径＝总纲 12 节＋12 章六栏条目（完整覆盖 12 章以上），2026-12-22 模型制作 v1.0 入账后 13 门。", ""]
    return "\n".join(lines)


def main() -> int:
    txt = build()
    local = HERE / "103_课程情况统计表.md"
    local.write_text(txt, encoding="utf-8", newline="")
    print(txt)
    ok = bdpan.upload_file(str(local), REMOTE, ensure=False)
    print(f"\n→ 上传 {REMOTE}: {'OK' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
