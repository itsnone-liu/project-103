import io
import re
import sys

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs"
segs = sys.argv[1:]
for seg in segs:
    p = rf"{BASE}\{seg}\topic-{seg}.md"
    try:
        t = io.open(p, encoding="utf-8").read()
    except FileNotFoundError:
        print(f"{seg}: MISSING")
        continue
    heads = [h for h in ["## 成片规格", "## 六节时长预算", "## 必讲锚点", "## 画面分节", "## 对证位", "## 禁止事项"] if h in t]
    fig = sorted(set(re.findall(r"fig-(\d+-\d+)", t)))
    tags = sorted(set(re.findall(r"教材图\s*([0-9]+-[0-9]+)", t)))
    track = "真色" if "真色轨" in t and "灰阶轨（K''" not in t else "灰阶"
    chars = len(re.findall(r"[\u4e00-\u9fa5]", t))
    print(f"{seg}: {len(t)}B 汉字{chars} 板块{len(heads)}/6 fig={fig} 角标={tags} {track}")
    if len(heads) < 6:
        print("   缺:", [h for h in ["## 成片规格", "## 六节时长预算", "## 必讲锚点", "## 画面分节", "## 对证位", "## 禁止事项"] if h not in t])