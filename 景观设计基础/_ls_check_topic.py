# -*- coding: utf-8 -*-
"""_ls_check_topic.py — 景观设计基础 topic 稿门禁（B1 起通用）。

用法：python 景观设计基础/_ls_check_topic.py ls-00 ls-1-01 …
      不带参数 = 检查 _ls_b1_spec.json 里全部 16 段。
检查：54 句连号／字数 1420—1490／禁语 0／六节表覆盖 1—54／对证图与 spec 一致带角标／
      必讲数字锚（spec.anchors）齐全／片尾落"下一段"路标。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
# 2026-12-18 B2 起：合并所有 _ls_b*_spec.json；图类从配图清单读，不再手抄
_segs = []
for _sp in sorted((ROOT / "景观设计基础").glob("_ls_b*_spec.json")):
    _segs += json.loads(_sp.read_text(encoding="utf-8"))["segments"]
SEGS = {s["seg"]: s for s in _segs}
SPEC = {"segments": _segs}
BANNED = ["综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感", "氛围",
          "视觉冲击力", "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "闭环", "抓手"]
_mf = json.loads((ROOT / "景观设计基础" / "_figures" / "_manifest_figs_v1.0.json").read_text(encoding="utf-8"))
FIG_CLASS = {it["fig"]: it["cls"] for it in _mf["files"]}


def check(seg: str):
    sp = SEGS[seg]
    p = ROOT / "runs" / seg / f"topic-{seg}.md"
    if not p.exists():
        return ["topic 文件不存在"], None
    t = p.read_text(encoding="utf-8")
    errs = []

    # 1 口播稿
    if "## 口播稿" not in t:
        return ["缺口播稿节"], None
    body = t.split("## 口播稿")[1]
    lines = [l.strip() for l in body.splitlines() if re.match(r"^\s*\d+\.\s", l)]
    nums = [int(re.match(r"^\s*(\d+)\.", l).group(1)) for l in lines]
    if nums != list(range(1, 55)):
        miss = sorted(set(range(1, 55)) - set(nums))[:5]
        errs.append(f"句号不是 1—54（共 {len(nums)} 句，缺 {miss}）")
    sents = [re.sub(r"^\s*\d+\.\s*", "", l).strip() for l in lines]
    chars = sum(len(s) for s in sents)
    # 2026-12-18 B3 起：用户定「增加字数」——默认语速（rate_base=0）下把目标抬到 1,460—1,520
    # （B2 实测 0.205 s/字 → 1,460 字≈299 s，1,520 字≈312 s，离 280 s 下限留 ≥19 s 余量）
    if not (1460 <= chars <= 1520):
        errs.append(f"字数 {chars} 不在 1460—1520")
    short = [i + 1 for i, s in enumerate(sents) if len(s) < 6]
    if short:
        errs.append(f"过短句 {short[:6]}")
    long = [(i + 1, len(s)) for i, s in enumerate(sents) if len(s) > 84]
    if long:
        errs.append(f"超长句(>84字) {long[:5]}")

    # 2 禁语
    hit = [w for w in BANNED if w in t]
    if hit:
        errs.append(f"禁语命中 {hit}")

    # 3 六节表
    sec_rows = []
    for l in t.splitlines():
        if not l.startswith("|"):
            continue
        cells = [c.strip() for c in l.strip("|").split("|")]
        if len(cells) >= 5:
            m = re.match(r"^(\d+)\s*[—\-–]\s*(\d+)$", cells[1])
            if m:
                sec_rows.append((int(m.group(1)), int(m.group(2)), cells[0]))
    if len(sec_rows) != 6:
        errs.append(f"六节表行数={len(sec_rows)}（应为 6）")
    else:
        cur = 1
        for a, b, name in sec_rows:
            if a != cur or b < a:
                errs.append(f"六节句区间不连续：{name} {a}—{b}（应从 {cur} 起）")
                break
            cur = b + 1
        if cur != 55:
            errs.append(f"六节句区间收尾={cur - 1}（应为 54）")

    # 4 对证图
    want = sorted(sp["figures"])
    found = sorted(set(re.findall(r"fig-\d\d-\d\d", t)))
    if found != want:
        errs.append(f"对证图不符：文件 {found} vs spec {want}")
    for f in want:
        cls = FIG_CLASS.get(f, "?")
        if not re.search(re.escape(f) + r"[\s\S]{0,160}?·\s*" + cls + r"类", t):
            errs.append(f"{f} 缺角标「图 N-M · {cls}类」")
    if not want and "对证位" not in t:
        errs.append("缺对证位节（本段无图也应写明不设对证位）")

    # 5 数字锚
    miss_anchor = [a for a in sp["anchors"] if a not in t]
    if miss_anchor:
        errs.append(f"必讲锚缺失 {miss_anchor}")

    # 6 片尾路标
    if "下一段" not in t:
        errs.append("缺片尾「下一段」路标")
    if sp.get("next") and sp["next"] not in t:
        errs.append(f"未互链下一段 {sp['next']}")

    # 7 六节字数打印
    info = {
        "chars": chars, "sents": len(sents),
        "sec": [(n, a, b, sum(len(x) for x in sents[a - 1:b])) for a, b, n in sec_rows] if sec_rows else [],
    }
    return errs, info


def main():
    args = sys.argv[1:] or [s["seg"] for s in SPEC["segments"]]
    bad = 0
    for seg in args:
        errs, info = check(seg)
        if errs:
            bad += 1
            print(f"FAIL {seg}: " + "; ".join(errs))
        else:
            sec = " ".join(f"{n[:2]}{c}" for n, a, b, c in info["sec"])
            print(f"PASS {seg} chars={info['chars']} sents={info['sents']} | {sec}")
    print("BAD", bad)


if __name__ == "__main__":
    main()
