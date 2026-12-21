# -*- coding: utf-8 -*-
"""_mz_spec_check.py — MZ-L01—L12 规格 JSON 体检。"""
import json
from pathlib import Path

D = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\_labs\_mz_specs")
NEED = ("id", "ch_file", "page", "title", "exports", "min_extra", "refs")
BADWORDS = ("下料单", "工作模型", "缩尺模型", "深底", "底色 #10151c")
PAGES = {
    "MZ-L01": "biaoda_lab.html", "MZ-L02": "leixing_lab.html", "MZ-L03": "bilv_lab.html",
    "MZ-L04": "kailiao_lab.html", "MZ-L05": "gongwei_lab.html", "MZ-L06": "cailiao_lab.html",
    "MZ-L07": "denggao_lab.html", "MZ-L08": "waixie_lab.html", "MZ-L09": "jiaoji_lab.html",
    "MZ-L10": "zuzhuang_lab.html", "MZ-L11": "pouqie_lab.html", "MZ-L12": "buguang_lab.html",
}

ok_all = True
for i in range(1, 13):
    lid = f"MZ-L{i:02d}"
    p = D / f"{lid}.json"
    if not p.exists():
        print(lid, "MISSING")
        ok_all = False
        continue
    d = json.loads(p.read_text(encoding="utf-8"))
    miss = [k for k in NEED if k not in d]
    refs = d.get("refs", "")
    bad = [w for w in BADWORDS if w in refs]
    ex = d.get("exports", [])
    probs = []
    if miss:
        probs.append(f"缺字段{miss}")
    if d.get("page") != PAGES[lid]:
        probs.append(f"page={d.get('page')}")
    if not (800 <= len(refs) <= 2200):
        probs.append(f"refs {len(refs)} 字越界")
    if not (3 <= len(ex) <= 6):
        probs.append(f"exports {len(ex)} 个")
    if any(not e.replace("_", "").isalnum() or e != e.lower() for e in ex):
        probs.append(f"exports 命名 {ex}")
    if bad:
        probs.append(f"禁用词{bad}")
    if d.get("min_extra") not in (3, 4):
        probs.append(f"min_extra={d.get('min_extra')}")
    print(f"{lid} {len(refs):5d}字 exports={len(ex)} extra={d.get('min_extra')} "
          f"title={d.get('title','')[:26]} {'OK' if not probs else 'CHK: ' + '; '.join(probs)}")
    if probs:
        ok_all = False
print("ALL OK" if ok_all else "HAS ISSUES")
