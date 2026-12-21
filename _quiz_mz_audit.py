# -*- coding: utf-8 -*-
"""_quiz_mz_audit.py — 模型制作 随堂题全量审计（写 _quiz_mz_audit.json，含 md 字节＋SHA256）。"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
from _quiz_lib import COURSE, timing, validate  # noqa: E402

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
MD = ROOT / "模型制作" / "随堂测验题_v1.md"
items, probs = validate("mz")
txt = MD.read_text(encoding="utf-8")
ratios = [timing(x["seg"])["starts"][x["sent_no"] - 1] / timing(x["seg"])["total"] for x in items]
banned = [w for w in ("综上", "由此可见", "所谓", "具有重要意义", "高级感", "氛围感",
                      "视觉冲击力", "考研", "入职", "毋庸置疑", "不言而喻", "赋能", "抓手", "闭环")
          if w in txt]
soft = ["AutoCAD", "SketchUp", "Revit", "Photoshop", "3ds Max", "V-Ray", "Lumion", "Enscape",
        "Illustrator", "InDesign", "Rhino", "Blender", "CAD", "PS", "SU", "天正", "SolidWorks"]
software = [w for w in soft if w in txt]
eng = sorted(set(re.findall(r"[A-Za-z]{2,}", txt)))
res = {
    "course": COURSE["mz"],
    "segments": len(items),
    "questions": len(items),
    "dan": sum(1 for x in items if x["qtype"] == "单选"),
    "jian": sum(1 for x in items if x["qtype"] == "简答"),
    "md_bytes": MD.stat().st_size,
    "md_sha256": hashlib.sha256(MD.read_bytes()).hexdigest(),
    "time_ratio_min": round(min(ratios), 4),
    "time_ratio_max": round(max(ratios), 4),
    "sent_min": min(x["sent_no"] for x in items),
    "sent_max": max(x["sent_no"] for x in items),
    "sections": len(re.findall(r"^### ", txt, re.M)),
    "index_rows": len(re.findall(r"^\| \d+ \| mz-", txt, re.M)),
    "banned": banned,
    "software": software,
    "english_tokens": eng[:12],
    "problems": [f"{s}: {m}" for s, m in probs],
    "pass": not probs and not banned and not software,
}
(ROOT / "_quiz_mz_audit.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
