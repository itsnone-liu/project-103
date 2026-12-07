import json

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\audio"
for seg, ts in [("gc-3-03", [14, 60, 92, 160, 240, 300]),
                ("gc-3-04", [14, 55, 99, 160, 240, 298]),
                ("gc-4-01", [14, 60, 180, 260, 310])]:
    d = json.load(open(rf"{BASE}\timing_{seg}.json", encoding="utf-8"))
    print("==", seg)
    for t in ts:
        i = max(k for k, s in enumerate(d["starts"]) if s <= t)
        print(f"  {t:>3}s #{i+1}: {d['texts'][i][:60]}")