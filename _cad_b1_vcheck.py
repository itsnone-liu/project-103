# -*- coding: utf-8 -*-
"""_cad_b1_vcheck.py — B1 批后质量核查：
1) 每段在 topic 对证位时间中点抽一帧存 _labs/（供 VLM 逐段验「教材图角标/浅底/零软件界面」）
2) 每段 storyboard 统计（句数/总字符/最长句——≥35 字标记待修）
产出：_labs/cad_b1_vcheck.md 报告表
"""
import json
import re
from pathlib import Path

import cv2

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
B1 = ["cad-00", "cad-1-01", "cad-1-02", "cad-1-03", "cad-1-04",
      "cad-2-01", "cad-2-02", "cad-2-03", "cad-2-04", "cad-2-05"]


def fig_window(topic_text: str):
    """从 topic 对证位板块抓「≈88.0—96.5s」或「≈155—162s」形态的时间窗。"""
    m = re.search(r"≈(\d+(?:\.\d+)?)\s*[—-]\s*(\d+(?:\.\d+)?)\s*s", topic_text)
    if m:
        return float(m.group(1)), float(m.group(2))
    return None


def sb_stats(sb_text: str):
    sents = [m.group(1) for m in re.finditer(r"^\d+\.\s*(.+)$", sb_text, re.M)
             if not re.fullmatch(r"[\d.\s−×=]+", m.group(1))]
    total = len("".join(sents))
    mx = max((len(s) for s in sents), default=0)
    return len(sents), total, mx


def main():
    rows = []
    for seg in B1:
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
                        out = ROOT / "_labs" / f"_cadv_{seg}.jpg"
                        cv2.imwrite(str(out), fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
                        row["shot"] = f"{mid:.0f}s"
                    else:
                        row["shot"] = "读帧失败"
                else:
                    row["shot"] = "topic 无时间窗"
        if sb.exists():
            n, total, mx = sb_stats(sb.read_text(encoding="utf-8-sig"))
            row.update(sentences=n, chars=total, max_sent=mx, need_fix=mx >= 35 or n > 52 or n < 50)
        rows.append(row)
    lines = ["| 段 | 成片 | 时长s | 字节 | 抽帧 | 句数 | 总字符 | 最长句 | 待修 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['seg']} | {'✓' if r['final'] else '—'} | {r.get('dur','-')} | "
                     f"{r.get('bytes','-')} | {r.get('shot','-')} | {r.get('sentences','-')} | "
                     f"{r.get('chars','-')} | {r.get('max_sent','-')} | "
                     f"{'⚠' if r.get('need_fix') else ''} |")
    out = ROOT / "_labs" / "cad_b1_vcheck.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print("\n报告 → _labs/cad_b1_vcheck.md；抽帧图 _labs/_cadv_<seg>.jpg")


if __name__ == "__main__":
    main()
