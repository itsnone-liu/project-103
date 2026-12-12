# -*- coding: utf-8 -*-
"""_cad_b3_vcheck.py — B3 批后质量核查：
1) 每段按 timing 的教材图位中点抽帧存 _labs/（供 VLM 逐段验「教材图角标/浅底/零软件界面」）
2) 每段 storyboard 统计（句数/总字符/最长句）
3) 时长带核验（290—330s）
产出：_labs/cad_b3_vcheck.md
"""
import json
import re
from pathlib import Path

import cv2

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
B3 = [f"cad-6-0{i}" for i in range(1, 6)] + [f"cad-7-0{i}" for i in range(1, 6)] + [f"cad-8-0{i}" for i in range(1, 6)]


def sb_stats(sb_text: str):
    narr = sb_text.split("## Narration")[1].split("## Parameters")[0]
    sents = re.findall(r"^\d+\.\s*(.+)$", narr, re.M)
    total = len("".join(sents))
    mx = max((len(s) for s in sents), default=0)
    return len(sents), total, mx


def fig_shot(seg: str, final: Path):
    """按 timing 里最长平段（近似教材图停留）中点抽帧"""
    tp = ROOT / "audio" / f"timing_{seg}.json"
    try:
        d = json.loads(tp.read_text(encoding="utf-8-sig"))
        starts, ends = d["starts"], d["ends"]
        idx = max(range(len(starts)), key=lambda i: ends[i] - starts[i])
        mid = (starts[idx] + ends[idx]) / 2
    except Exception:
        return None, "无 timing"
    cap = cv2.VideoCapture(str(final))
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(mid * cap.get(cv2.CAP_PROP_FPS)))
    ok, fr = cap.read()
    cap.release()
    if not ok:
        return None, "读帧失败"
    out = ROOT / "_labs" / f"_cadv3_{seg}.jpg"
    cv2.imwrite(str(out), fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
    return out, f"{mid:.0f}s"


def main():
    rows = []
    for seg in B3:
        final = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
        sb = ROOT / "runs" / seg / "storyboard.md"
        row = {"seg": seg, "final": final.exists() and final.stat().st_size > 1_000_000}
        if row["final"]:
            row["bytes"] = final.stat().st_size
            try:
                row["dur"] = round(json.loads((ROOT / "audio" / f"timing_{seg}.json").read_text(encoding="utf-8-sig"))["total"], 2)
            except Exception:
                row["dur"] = 0
            _, row["shot"] = fig_shot(seg, final)
        if sb.exists():
            n, total, mx = sb_stats(sb.read_text(encoding="utf-8-sig"))
            row.update(sentences=n, chars=total, max_sent=mx,
                       need_fix=(not (50 <= n <= 52) or not (1450 <= total <= 1475) or not (290 <= row.get("dur", 0) <= 330)))
        rows.append(row)
    lines = ["| 段 | 成片 | 时长s | 字节 | 抽帧 | 句 | 字 | 最长句 | 待修 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['seg']} | {'✓' if r['final'] else '—'} | {r.get('dur','-')} | "
                     f"{r.get('bytes','-')} | {r.get('shot','-')} | {r.get('sentences','-')} | "
                     f"{r.get('chars','-')} | {r.get('max_sent','-')} | "
                     f"{'⚠' if r.get('need_fix') else ''} |")
    out = ROOT / "_labs" / "cad_b3_vcheck.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
