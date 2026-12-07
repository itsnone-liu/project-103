import json

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\audio"
for seg, ts in [("gc-3-01", [14, 60, 103, 175, 260, 340]),
                ("gc-3-02", [14, 55, 107, 160, 240, 300])]:
    d = json.load(open(rf"{BASE}\timing_{seg}.json", encoding="utf-8"))
    print("==", seg)
    for t in ts:
        i = max(k for k, s in enumerate(d["starts"]) if s <= t)
        print(f"  {t:>3}s #{i+1}: {d['texts'][i][:64]}")