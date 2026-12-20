# -*- coding: utf-8 -*-
"""把 _zt_b34_anchors_*.json 并回 _zt_b3_spec.json / _zt_b4_spec.json；顺带校验 math json 覆盖全 29 段。"""
import json
import sys
from pathlib import Path

D = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\专业制图")

anchors = {}
for p in sorted(D.glob("_zt_b34_anchors_*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    for k, v in d.items():
        assert k not in anchors, f"dup anchor key {k}"
        anchors[k] = v

maths = {}
for p in sorted(D.glob("_zt_b34_math_*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    for k, v in d.items():
        maths[k] = v

total = 0
for name in ("_zt_b3_spec.json", "_zt_b4_spec.json"):
    p = D / name
    spec = json.loads(p.read_text(encoding="utf-8"))
    for sp in spec["segments"]:
        seg = sp["seg"]
        a = anchors.get(seg)
        if not a:
            print(f"MISSING anchors: {seg}")
            sys.exit(1)
        assert 3 <= len(a) <= 5, (seg, len(a))
        long = [x for x in a if len(x) > 40]
        if long:
            print(f"LONG anchor {seg}: {long}")
        sp["anchors"] = a
        total += 1
    p.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

miss_math = [s for s in anchors if s not in maths]
print(f"merged anchors for {total} segs; math cover={len(maths)} missing_math={miss_math}")
print("extra keys not in specs:", sorted(set(anchors) - {s for n in ("_zt_b3_spec.json", "_zt_b4_spec.json")
                                                          for s in [x['seg'] for x in json.loads((D/n).read_text(encoding='utf-8'))['segments']]}))
for k, v in sorted(maths.items()):
    print(f"  {k}: {len(v)} -> {'；'.join(v)[:130]}")
