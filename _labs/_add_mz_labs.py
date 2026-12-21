# -*- coding: utf-8 -*-
"""_add_mz_labs.py — 《模型制作》线上实践卡入队（本轮先做 MZ-L01—L06）。

锚点：模型制作/_chapters/chNN_*.md ＋ 模型制作/_book_bible.md
      （§4 青禾巷一案三模冻结包／§5 CP1—CP6／§6 术语锁定／§8.2 L 卡冻结清单）。
规格正文在 _labs/_mz_specs/MZ-L0N.json（逐卡 6 份，数字只引读本不另编）。
端口 8990—8995（L07—L12 待做时再入队 8996—9001）。
用法：python -X utf8 _labs/_add_mz_labs.py [--cards 1-6]
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUEUE = HERE / "queue.json"
SPECS = HERE / "_mz_specs"

COURSE = "模型制作"
DIRP = "模型制作/线上实践/labs"
TEXT = "模型制作/_chapters"
BIBLE = "模型制作/_book_bible.md"
PORT0 = 8990

# 视觉语汇（照 bible §8.3 灰阶轨；强制）
PAL = ("‖视觉语汇（强制，与课程配图灰阶轨一致）：底色 #E4EFEC、卡底 #F1F6F4、墨 #253736、"
       "次级墨 #3D5450／#5B7370／#8AA3A0、点缀深青 #0E7C6B（只标正例/关键数）、ERR #C0392B 仅『错在哪』侧；"
       "禁用深底 #10151c（不存在任何深底契约；页面外壳/背景/面板一律浅底，深色仅允许图内小面积对比示例）。")


def parse_cards(s: str) -> list[int]:
    out: list[int] = []
    for part in s.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            out += list(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cards", default="1-6")
    a = ap.parse_args()
    want = parse_cards(a.cards)

    q = json.loads(QUEUE.read_text(encoding="utf-8"))
    have = {s["id"] for s in q}
    n = 0
    for i in want:
        lid = f"MZ-L{i:02d}"
        f = SPECS / f"{lid}.json"
        if not f.exists():
            print(f"缺规格 {f}")
            continue
        if lid in have:
            print(f"已在队列：{lid}（跳过）")
            continue
        sp = json.loads(f.read_text(encoding="utf-8"))
        q.append({
            "id": lid,
            "course": COURSE,
            "dir": f"{DIRP}/{lid}",
            "page": sp["page"],
            "chapter": [f"{TEXT}/{sp['ch_file']}", BIBLE],
            "plan_row": sp["title"],
            "refs": sp["refs"] + " " + PAL,
            "exports": sp["exports"],
            "min_extra": sp["min_extra"],
            "port": PORT0 + i - 1,
        })
        n += 1
    QUEUE.write_text(json.dumps(q, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"入队 {n} 张卡（MZ-L{min(want):02d}—L{max(want):02d}，端口 {PORT0 + min(want) - 1}–{PORT0 + max(want) - 1}）；队列总数 {len(q)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
