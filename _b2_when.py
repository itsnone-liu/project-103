import json
import sys

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\audio"
seg = sys.argv[1]
idx = int(sys.argv[2])
d = json.load(open(rf"{BASE}\timing_{seg}.json", encoding="utf-8"))
print(seg, "starts", d["starts"][idx - 1], "->", d["starts"][idx] if len(d["starts"]) > idx else d.get("duration"))
print("text:", d["texts"][idx - 1])