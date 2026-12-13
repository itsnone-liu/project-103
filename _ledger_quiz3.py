# -*- coding: utf-8 -*-
"""_ledger_quiz3.py — 三门课随堂测验（CAD/构成/设计表达）入账：CSV＋归档台账＋status_events"""
import csv
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
CSV = ROOT / "课程课件完成情况台账_v1.csv"
MD = ROOT / "文件存储与网盘归档台账_v1.md"
EV = ROOT / "_labs" / "status_events.json"
NOTE = "＋随堂 62 题（2026-12-13：1 题/段，单选 38＋简答 24，2 件/43 KB，SHA256 核对全对）"

rows = list(csv.reader(CSV.open(encoding="utf-8-sig")))
fixed = [rows[0]]
for r in rows[1:]:
    if r and r[0] == "计算机辅助设计" and len(r) > 12:
        net = "".join(r[9:20])
        r = r[:9] + [net] + r[20:]
    fixed.append(r)

out = [fixed[0]]
for r in fixed[1:]:
    if r and r[0] == "计算机辅助设计":
        r[9] = r[9] + NOTE
        r[6] = "缺（题库/样卷/大纲待产；随堂已交 62 题）"
        r[11] = "2026-12-13（随堂 62 题归档）"
    elif r and r[0] == "构成（平面、色彩、立体）":
        r[9] = r[9] + NOTE
        r[6] = "0（题库/样卷待产；随堂已交 62 题）"
        r[11] = "2026-12-13（随堂 62 题归档）"
    elif r and r[0] == "设计表达":
        r[9] = r[9] + NOTE
        r[6] = "缺（题库/样卷/大纲待产；随堂已交 62 题）"
        r[11] = "2026-12-13（随堂 62 题归档）"
    out.append(r)
with CSV.open("w", encoding="utf-8", newline="") as f:
    csv.writer(f).writerows(out)
bad = [i for i, r in enumerate(out) if len(r) != 12]
print("CSV OK；列数异常行:", bad)

# 归档台账：表格末尾（"## 5. 待办与风险" 之前）插三行
t = MD.read_text(encoding="utf-8-sig")
anchor = "\n## 5. 待办与风险"
assert anchor in t
new_rows = (
    "| 计算机辅助设计·随堂 | `103/计算机辅助设计/随堂/` | 2 | 43 KB | `随堂测验题_v1.md`（43,232 B，62 题＝1 题/段：单选 38＋简答 24；时间点取 `audio/timing_<段>.json` 句级起止；数字与口播逐字一致；零软件名）＋`manifest_suitang.json`（SHA256）；远端下载回比对 SHA256 一致 | 2026-12-13 |\n"
    "| 构成·随堂 | `103/构成/随堂/` | 2 | 44 KB | `随堂测验题_v1.md`（44,106 B，62 题＝单选 38＋简答 24，体例同 CAD）＋`manifest_suitang.json`；远端 SHA256 比对一致 | 2026-12-13 |\n"
    "| 设计表达·随堂 | `103/设计表达/随堂/` | 2 | 44 KB | `随堂测验题_v1.md`（44,123 B，62 题＝单选 38＋简答 24，体例同上）＋`manifest_suitang.json`；远端 SHA256 比对一致 | 2026-12-13 |\n"
)
t = t.replace(anchor, "\n" + new_rows + anchor.lstrip("\n"))

old_todo = "2. **仍缺随堂**：设计基础（11 段无随堂）；商业空间设计缺 17 段、室内构造与材料学缺 3 段、设计制图缺 2 段（drw-ca-01/02）。"
new_todo = ("2. **随堂缺口（2026-12-13 复核）**：计算机辅助设计、构成、设计表达三门已补 62 题/课并归档（网盘 `随堂/`，SHA256 核对）；"
            "余缺：现代设计史 66 题 vs 成片 82 段（疑分段口径 66 段，待比对分段方案）；设计概论无视频线。"
            "此前记录的「设计基础缺 11 段／商业空间缺 17 段／室内构造缺 3 段／设计制图缺 2 段」经逐份下载数题已全部补齐（56/67/44/41 题）。")
assert old_todo in t
t = t.replace(old_todo, new_todo)

top_anchor = "> **最近更新：2026-12-09"
add = ("> **2026-12-13 增量（三门课随堂测验上线）**：`103/计算机辅助设计/随堂/`、`103/构成/随堂/`、`103/设计表达/随堂/` 各 2 件"
       "（`随堂测验题_v1.md`＋`manifest_suitang.json`），共 6 件/131 KB，远端下载回比对 SHA256 全一致；"
       "62 题/课＝1 题/段（单选 38＋简答 24），时间点全部取自 `audio/timing_<段>.json` 句级起止、数字与口播逐字一致、全程不点名软件。\n")
assert top_anchor in t
t = t.replace(top_anchor, add + top_anchor, 1)
MD.write_text(t, encoding="utf-8")
print("归档台账 OK")

ev = json.loads(EV.read_text(encoding="utf-8-sig"))
ev.append({
    "time": "2026-12-13",
    "event": "三门课随堂测验收官：计算机辅助设计/构成/设计表达 各 62 题（1 题/段，单选 38＋简答 24）。"
             "产线＝文本出题（不用 sol）：子代理按 9 段/批串行派，读 storyboard 口播＋timing 句级起止＋topic 教学要点，"
             "产出 runs/_quiz_<course>/<seg>.json，脚本 _quiz_lib.py 统一校验（题型配额/句号/时间点 20%—85%/选项数/答案下标/"
             "解析引原句/数字越界/禁用套话），_quiz_build 装配成 随堂测验题_v1.md；三门 186 题全部一次过校验。"
             "归档 6 件/131 KB 至 103/<课程>/随堂/，远端下载 SHA256 逐件一致；台账与归档台账已更新。",
    "scope": "103/计算机辅助设计,103/构成,103/设计表达 随堂",
})
EV.write_text(json.dumps(ev, ensure_ascii=False, indent=2), encoding="utf-8")
print("status_events OK", len(ev))
