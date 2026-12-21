# -*- coding: utf-8 -*-
"""_quiz_lib.py — 随堂题产线公共库：段序、题量配额、校验、装配

课程代号：cad＝计算机辅助设计，gc＝构成，dex＝设计表达，gl＝设计概论
出题 JSON：runs/_quiz_<course>/<seg>.json
"""
import json
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
COURSE = {"cad": "计算机辅助设计", "gc": "构成", "dex": "设计表达", "gl": "设计概论", "ine": "室内环境设计初步",
          "ls": "景观设计基础", "zt": "专业制图", "mz": "模型制作"}
FORBID = ("综上", "由此可见", "所谓")


def natkey(seg):
    return [(0, int(t)) if t.isdigit() else (1, t) for t in re.split(r"[-_]", seg)]


def seg_list(course):
    """有 storyboard＋timing 的段，自然序"""
    segs = []
    for d in (ROOT / "runs").glob(f"{course}-*"):
        seg = d.name
        if not (d / "storyboard.md").exists():
            continue
        if not (ROOT / "audio" / f"timing_{seg}.json").exists():
            continue
        segs.append(seg)
    return sorted(segs, key=natkey)


def timing(seg):
    return json.loads((ROOT / "audio" / f"timing_{seg}.json").read_text(encoding="utf-8-sig"))


def title(seg):
    p = ROOT / "runs" / seg / f"topic-{seg}.md"
    if p.exists():
        first = p.read_text(encoding="utf-8-sig").splitlines()[0]
        m = re.match(r"#\s*topic-" + re.escape(seg) + r"\s+(.+)$", first.strip())
        if m:
            t = m.group(1).split("——")[0].strip()
            return t if len(t) <= 34 else t[:33] + "…"
    return seg


def mmss(s):
    total = int(round(max(0.0, float(s))))
    return f"{total // 60:02d}:{total % 60:02d}"


def qtype_plan(course):
    """每 5 段 3 单选 2 简答"""
    return {seg: ("单选" if i % 5 in (0, 1, 2) else "简答") for i, seg in enumerate(seg_list(course))}


def norm(t):
    return re.sub(r"[，。、；：？！“”‘’（）()\s·—\-…\.]", "", t)


def validate(course, only=None):
    segs = only or seg_list(course)
    plan = qtype_plan(course)
    probs, items = [], []
    for seg in segs:
        p = ROOT / "runs" / f"_quiz_{course}" / f"{seg}.json"
        if not p.exists():
            probs.append((seg, "缺文件"))
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8-sig"))
        except Exception as e:
            probs.append((seg, f"JSON 解析失败 {e}"))
            continue
        tj = timing(seg)
        texts, starts, ends, total = tj["texts"], tj["starts"], tj["ends"], tj["total"]
        if d.get("seg") != seg:
            probs.append((seg, f"seg 字段不符 {d.get('seg')}"))
        qt = d.get("qtype")
        if qt not in ("单选", "简答"):
            probs.append((seg, f"题型非法 {qt}"))
        elif qt != plan[seg]:
            probs.append((seg, f"题型与配额不符 期望{plan[seg]} 实为{qt}"))
        sn = d.get("sent_no")
        if not isinstance(sn, int) or not (1 <= sn <= len(texts)):
            probs.append((seg, f"句号越界 {sn}/{len(texts)}"))
            continue
        ratio = starts[sn - 1] / total
        if not (0.20 <= ratio <= 0.85):
            probs.append((seg, f"时间点不在中段 {ratio:.0%}"))
        stem = str(d.get("stem", "")).strip()
        if not (8 <= len(stem) <= 80):
            probs.append((seg, f"题干长度 {len(stem)}"))
        if any(w in stem + str(d.get("analysis", "")) for w in FORBID):
            probs.append((seg, "禁用套话"))
        opts = d.get("options") or []
        ai = d.get("answer_index")
        if qt == "单选":
            if len(opts) != 4:
                probs.append((seg, f"选项数 {len(opts)}≠4"))
            if len(set(opts)) != len(opts):
                probs.append((seg, "选项重复"))
            if not isinstance(ai, int) or not (0 <= ai < len(opts)):
                probs.append((seg, f"答案下标 {ai}"))
            if any(len(o) > 42 for o in opts):
                probs.append((seg, "选项过长"))
        else:
            pts = d.get("answer_points") or []
            if len(pts) < 2:
                probs.append((seg, f"简答要点 {len(pts)}<2"))
            if any(len(x) > 46 for x in pts):
                probs.append((seg, "要点过长"))
        an = str(d.get("analysis", ""))
        sent = texts[sn - 1]
        core = norm(sent)[:10]
        if core and core not in norm(an):
            probs.append((seg, "解析未引用该句原文"))
        # 数字逐字：阿拉伯数字 token 必须出现在本段口播
        allnarr = "".join(texts)
        for tok in set(re.findall(r"\d+(?:\.\d+)?", stem + "".join(opts) + "".join(d.get("answer_points") or []) + an)):
            if tok not in allnarr:
                probs.append((seg, f"数字越界 {tok}"))
        items.append({"seg": seg, "qtype": qt, "sent_no": sn,
                      "t0": mmss(starts[sn - 1]), "t1": mmss(ends[sn - 1]),
                      "title": title(seg), "stem": stem, "options": opts,
                      "answer_index": ai, "answer_points": d.get("answer_points") or [],
                      "analysis": an})
    return items, probs


def build(course, out_dir=None):
    segs = seg_list(course)
    items, probs = validate(course)
    if len(items) != len(segs):
        raise SystemExit(f"题数 {len(items)}≠段数 {len(segs)}；问题：{probs[:5]}")
    by = {x["seg"]: x for x in items}
    items = [by[s] for s in segs]
    n_dan = sum(1 for x in items if x["qtype"] == "单选")
    name = COURSE[course]
    L = [f"# 《{name}》课件视频随堂测验题（{len(items)} 段 × 每段 1 题）", ""]
    L.append("> 出题依据：每段视频口播原文（`audio/timing_<段>.json` 的 texts[]）＋该段 topic 教学要点；"
             "数字与术语与口播逐字一致，不引入口播以外的数值。")
    L.append(f"> 题型分布：单选 {n_dan} 题 / 简答 {len(items) - n_dan} 题（约六四开）。")
    L.append("> 时间点＝答案要点所在口播句的起止（MM:SS–MM:SS），与该段 timing 逐句对齐。")
    L.append("> 口径：一题只考本段核心教学点；画面/工具一律称「绘图软件」「建模软件」，不点名具体软件；"
             "涉及造价、面积、工时等按「教学假设」表述；教材口径与直接计算冲突处只考口播给出的直接计算值。")
    L.append("")
    L.append("## 总索引表")
    L.append("")
    L.append("| # | 段名 | 视频标题 | 题型 | 答案所在时间点 |")
    L.append("|---|---|---|---|---|")
    for i, x in enumerate(items, 1):
        L.append(f"| {i} | {x['seg']} | {x['title']} | {x['qtype']} | {x['t0']}–{x['t1']} |")
    L.append("")
    L.append("---")
    L.append("")
    for x in items:
        L.append(f"### {x['seg']}｜{x['title']}")
        L.append(f"- 题型：{x['qtype']}")
        L.append(f"- 时间点：{x['t0']}–{x['t1']}")
        L.append(f"- 题目：{x['stem']}")
        if x["qtype"] == "单选":
            for k, o in enumerate(x["options"]):
                L.append(f"  - {'ABCD'[k]}. {o}")
            L.append(f"- 答案：{'ABCD'[x['answer_index']]}")
        else:
            L.append("- 答案：")
            for k, p in enumerate(x["answer_points"], 1):
                L.append(f"  {k}. {p}")
        L.append(f"- 依据：{x['t0']}–{x['t1']} 提到“{timing(x['seg'])['texts'][x['sent_no'] - 1]}”；{x['analysis']}")
        L.append("")
    txt = "\n".join(L) + "\n"
    out = Path(out_dir) if out_dir else ROOT / name / "随堂测验题_v1.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(txt, encoding="utf-8")
    return out, len(items), n_dan, probs
