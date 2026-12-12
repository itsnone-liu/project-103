# -*- coding: utf-8 -*-
"""_cad_b5_vcheck.py — B5 批后质量核查（ch12＋ca1/ca2 共 7 段）"""
import json
import re
from pathlib import Path

import cv2

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
B5 = [f"cad-12-0{i}" for i in range(1, 6)] + ["cad-ca1", "cad-ca2"]


def sb_stats(sb_text: str):
    narr = sb_text.split("## Narration")[1].split("## Parameters")[0]
    sents = re.findall(r"^\d+\.\s*(.+)$", narr, re.M)
    return len(sents), len("".join(sents)), max((len(s) for s in sents), default=0)


def shot(seg: str, final: Path):
    tp = ROOT / "audio" / f"timing_{seg}.json"
    try:
        d = json.loads(tp.read_text(encoding="utf-8-sig"))
        starts, ends = d["starts"], d["ends"]
        idx = max(range(len(starts)), key=lambda i: ends[i] - starts[i])
        mid = (starts[idx] + ends[idx]) / 2
    except Exception:
        return "无 timing"
    cap = cv2.VideoCapture(str(final))
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(mid * cap.get(cv2.CAP_PROP_FPS)))
    ok, fr = cap.read()
    cap.release()
    if not ok:
        return "读帧失败"
    cv2.imwrite(str(ROOT / "_labs" / f"_cadv5_{seg}.jpg"), fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
    return f"{mid:.0f}s"


def main():
    rows = []
    for seg in B5:
        final = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
        sb = ROOT / "runs" / seg / "storyboard.md"
        r = {"seg": seg, "ok": final.exists() and final.stat().st_size > 1_000_000}
        if r["ok"]:
            r["bytes"] = final.stat().st_size
            r["dur"] = round(json.loads((ROOT / "audio" / f"timing_{seg}.json").read_text(encoding="utf-8-sig"))["total"], 2)
            r["shot"] = shot(seg, final)
        if sb.exists():
            n, total, mx = sb_stats(sb.read_text(encoding="utf-8-sig"))
            r.update(n=n, chars=total, mx=mx)
            r["fix"] = not (50 <= n <= 52 and 1450 <= total <= 1475 and 290 <= r.get("dur", 0) <= 330)
        rows.append(r)
    lines = ["| 段 | 成片 | 时长s | 字节 | 抽帧 | 句 | 字符 | 最长句 | 待修 |", "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['seg']} | {'✓' if r['ok'] else '—'} | {r.get('dur','-')} | {r.get('bytes','-')} | "
                     f"{r.get('shot','-')} | {r.get('n','-')} | {r.get('chars','-')} | {r.get('mx','-')} | "
                     f"{'⚠' if r.get('fix') else ''} |")
    (ROOT / "_labs" / "cad_b5_vcheck.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
