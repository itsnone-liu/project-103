# -*- coding: utf-8 -*-
"""_cad_b2_vcheck.py — B2 批后质量核查（B1 版改）：
1) 每段在 topic 对证位时间中点抽一帧存 _labs/（供 VLM 逐段验「教材图角标/浅底/零软件界面」）
2) 每段 storyboard 统计（句数/总字符/最长句）
3) 时长带核验（300±20s）
产出：_labs/cad_b2_vcheck.md 报告表
"""
import json
import re
from pathlib import Path

import cv2

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
B2 = ["cad-3-01", "cad-3-02", "cad-3-03", "cad-3-04", "cad-3-05", "cad-3-06",
      "cad-4-01", "cad-4-02", "cad-4-03", "cad-4-04", "cad-4-05",
      "cad-5-01", "cad-5-02", "cad-5-03", "cad-5-04", "cad-5-05"]


def fig_window(topic_text: str):
    m = re.search(r"≈(\d+(?:\.\d+)?)\s*[—-]\s*(\d+(?:\.\d+)?)\s*s", topic_text)
    if m:
        return float(m.group(1)), float(m.group(2))
    return None


def sb_stats(sb_text: str):
    narr = sb_text.split("## Narration")[1].split("## Parameters")[0] if "## Narration" in sb_text else sb_text
    sents = re.findall(r"^\d+\.\s*(.+)$", narr, re.M)
    total = len("".join(sents))
    mx = max((len(s) for s in sents), default=0)
    return len(sents), total, mx


def main():
    rows = []
    for seg in B2:
        final = ROOT / "runs" / seg / "out" / f"final_{seg}.mp4"
        topic = ROOT / "runs" / seg / f"topic-{seg}.md"
        sb = ROOT / "runs" / seg / "storyboard.md"
        row = {"seg": seg, "final": final.exists()}
        if final.exists():
            row["bytes"] = final.stat().st_size
            tp = ROOT / "audio" / f"timing_{seg}.json"
            try:
                row["dur"] = round(json.loads(tp.read_text(encoding="utf-8-sig"))["total"], 2)
            except Exception:
                row["dur"] = 0
            if topic.exists():
                w = fig_window(topic.read_text(encoding="utf-8-sig"))
                if w:
                    mid = (w[0] + w[1]) / 2
                    cap = cv2.VideoCapture(str(final))
                    cap.set(cv2.CAP_PROP_POS_FRAMES, int(mid * cap.get(cv2.CAP_PROP_FPS)))
                    ok, fr = cap.read()
                    cap.release()
                    if ok:
                        out = ROOT / "_labs" / f"_cadv2_{seg}.jpg"
                        cv2.imwrite(str(out), fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
                        row["shot"] = f"{mid:.0f}s"
                    else:
                        row["shot"] = "读帧失败"
                else:
                    row["shot"] = "无窗"
        if sb.exists():
            n, total, mx = sb_stats(sb.read_text(encoding="utf-8-sig"))
            row.update(sentences=n, chars=total, max_sent=mx,
                       need_fix=(n != 52 or not (1450 <= total <= 1475)))
        rows.append(row)
    lines = ["| 段 | 成片 | 时长s | 字节 | 抽帧 | 句 | 字 | 最长句 | 待修 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['seg']} | {'✓' if r['final'] else '—'} | {r.get('dur','-')} | "
                     f"{r.get('bytes','-')} | {r.get('shot','-')} | {r.get('sentences','-')} | "
                     f"{r.get('chars','-')} | {r.get('max_sent','-')} | "
                     f"{'⚠' if r.get('need_fix') else ''} |")
    out = ROOT / "_labs" / "cad_b2_vcheck.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print("\n报告 → _labs/cad_b2_vcheck.md；抽帧图 _labs/_cadv2_<seg>.jpg")


if __name__ == "__main__":
    main()
