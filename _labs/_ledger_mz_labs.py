# -*- coding: utf-8 -*-
"""模型制作线上实践 L01—L06 入账：CSV＋课程台账 MD（§1 总览＋§2 行＋§6 变更记录＋§7 归档）＋归档台账＋visual_state＋status_events。"""
import csv
import json
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
CSV = ROOT / "课程课件完成情况台账_v1.csv"
LEDGER = ROOT / "课程课件完成情况台账_v1.md"
ARCH = ROOT / "文件存储与网盘归档台账_v1.md"
EV = ROOT / "_labs" / "status_events.json"
VS = ROOT / "_labs" / "visual_state.json"
NAME = "模型制作"

MF = json.loads((ROOT / "_labs" / "_mz_manifest.json").read_text(encoding="utf-8"))
N_FILES = len(MF["files"])
TOT_B = sum(f["bytes"] for f in MF["files"])
TOT_MB = round(TOT_B / 1048576, 2)
T3 = json.loads((ROOT / "_labs" / "mz_3test_result.json").read_text(encoding="utf-8"))
assert len(T3) == 6 and all(v.get("pass") for v in T3.values()), "3test not 6/6"
Q = json.loads((ROOT / "_labs" / "queue.json").read_text(encoding="utf-8-sig"))
SPECS = [s for s in Q if s.get("course") == NAME]
assert len(SPECS) == 6
for s in SPECS:
    r = json.loads((ROOT / s["dir"] / "labgen_result.json").read_text(encoding="utf-8"))
    assert r.get("pass") is True, s["id"]
print(f"manifest {N_FILES} 件 / {TOT_B:,} B / {TOT_MB} MB；3test 6/6；labgen 6/6")

VIS = {"MZ-L01": 234.2, "MZ-L02": 234.4, "MZ-L03": 235.0, "MZ-L04": 234.1, "MZ-L05": 231.1, "MZ-L06": 234.5}
LAB_CELL = ("◐ 6/12 卡已上线（2026-12-21 首批 L01—L06：模型制作/线上实践/labs/MZ-L01—L06，gpt-6.2-sol 高推理 labgen 产线，"
            "QA 12/12×6＋selftest 90/90＋三场景 6/6＋视觉 6/6，正文 576,618 B，挂 8861 /mzlab/；L07—L12 待产）")
ARC_CELL = (f"；线上实践 {N_FILES} 件（2026-12-21：labs/MZ-L01—L06 各 5 件＋实验方案_v0.1.md＋线上实践_token台账.md＋"
            "mz_labs_index.html＋mz_3test_result.json＋manifest.json，逐件字节核验 PASS）")
PATH_CELL = "；/apps/ss2archive/103/模型制作/线上实践/（labs/MZ-L01—L06/ 6×5 件＋实验方案＋token 台账＋索引＋三场景＋manifest）"
RECENT_CELL = ("2026-12-21（线上实践首批 L01—L06 交付：6/12 卡，sol 高推理 495,299 tok，QA 12/12×6，挂 /mzlab/；"
               "同日随堂测验 62 题交付；视频线 62/62 已于 12-19 收官）")

# ---------- CSV ----------
rows = list(csv.reader(CSV.open(encoding="utf-8-sig", newline="")))
out = [rows[0]]
hit = 0
for r in rows[1:]:
    if r and r[0] == NAME:
        hit += 1
        assert len(r) == 12, len(r)
        assert "6/12" not in r[7] and "未立项" in r[7], r[7]
        old8 = r[8]
        assert "线上实践 12 卡未立项" in old8
        old8 = old8.replace("余：教师手册未立项、线上实践 12 卡未立项；",
                            "余：教师手册未立项、线上实践 L07—L12 待产（首批 L01—L06 已交付，2026-12-21）；")
        old8 = old8.replace("＋视频 62/62（B1—B4＋种子，4,310,461 tok）",
                            "＋视频 62/62（B1—B4＋种子，4,310,461 tok）＋线上实践 L01—L06 6 卡（2026-12-21，sol 高推理 495,299 tok，"
                            "QA 12/12×6、三场景 6/6、视觉 6/6，挂 /mzlab/）", 1)
        assert "线上实践 L01—L06 6 卡" in old8 and "L07—L12 待产" in old8
        r[8] = old8
        r[7] = LAB_CELL
        r[9] = r[9] + ARC_CELL
        r[10] = r[10] + PATH_CELL
        r[11] = RECENT_CELL
    out.append(r)
assert hit == 1, hit
with CSV.open("w", encoding="utf-8", newline="") as f:
    csv.writer(f).writerows(out)
print("CSV OK", CSV.stat().st_size, "B")

# ---------- 课程台账 MD ----------
t = LEDGER.read_text(encoding="utf-8-sig")
lines = t.splitlines()

# §1 总览：有线上实验（≥12 卡）
h1 = [i for i, ln in enumerate(lines) if ln.startswith("| 有线上实验（≥12 卡） |")]
assert len(h1) == 1, h1
assert "模型制作未立项" in lines[h1[0]]
lines[h1[0]] = lines[h1[0]].replace(
    "模型制作未立项；",
    "模型制作首批 6/12 卡在产（2026-12-21 MZ-L01—L06 上线，L07—L12 待产，不满 12 卡未计入本行门数）；", 1)

# §2 分课程明细行
hit2 = [i for i, ln in enumerate(lines) if ln.startswith("| **模型制作** |")]
assert len(hit2) == 1, hit2
i = hit2[0]
cells = lines[i].split("|")
assert len(cells) == 10, len(cells)
assert "○ 未立项（分型＝笔试课" in cells[7], cells[7]
cells[7] = (" ◐ **6/12 卡已上线（2026-12-21 首批 L01—L06）**：MZ-L01 表达工具决策／MZ-L02 类型与深度决策／"
            "MZ-L03 比例换算器／MZ-L04 开料单与预算账／MZ-L05 工位安全找茬／MZ-L06 纸材选择与切割参数——"
            "gpt-6.2-sol 高推理 labgen 产线（12 次 LLM 调用 495,299 tok＝设计 226,442＋生成 268,857＋重试 0，首版 6/6 过门禁），"
            "QA 12/12×6、selftest 90/90、`debug.extra()` 6—7 条、smoke 5—9 步、三场景 6/6、视觉 6/6（lum 231.1—235.0、"
            "`#10151c` 0.00%），正文 576,618 B（91,467／99,384／101,426／93,708／97,496／93,137），挂 8861 `/mzlab/`＋"
            "`/labs.html` 分课目录；L07—L12 待产（bible §8.2 已冻结定位）；分型＝笔试课·章节测验线二选一已达标 ")
old8 = cells[8]
assert "线上实践 12 卡未立项" in old8 and "**四产线全量收官（2026-12-19）**" in old8
old8 = old8.replace("**四产线全量收官（2026-12-19）**", "**四产线全量收官（2026-12-19）＋线上实践首批 6 卡（2026-12-21）**", 1)
old8 = old8.replace("＋视频 62/62（B1—B4＋种子，4,310,461 tok，网盘 67 件/958.3 MB）",
                    "＋视频 62/62（B1—B4＋种子，4,310,461 tok，网盘 67 件/958.3 MB）"
                    f"＋线上实践 L01—L06（6/12，495,299 tok，网盘 {N_FILES} 件/{TOT_MB} MB）", 1)
old8 = old8.replace("余：教师手册未立项、线上实践 12 卡未立项",
                    "余：教师手册未立项、线上实践 L07—L12 待产（首批 L01—L06 已于 2026-12-21 交付）", 1)
assert "线上实践 L01—L06（6/12" in old8 and "L07—L12 待产" in old8
cells[8] = old8
lines[i] = "|".join(cells)

# §6 变更记录：插到最上
anchor = "| 2026-12-21 | 模型制作（05420） | **随堂测验 62 题交付"
j = [k for k, ln in enumerate(lines) if ln.startswith(anchor)]
assert len(j) == 1, j
newrow = (
    "| 2026-12-21 | 模型制作（05420） | **线上实践首批 L01—L06 交付（6/12，gpt 直连 sol 高推理）** | "
    "① **规格**：`_labs/_mz_specs/MZ-L01—L06.json`（一章一卡，读 ch01—ch06＋bible §4/§5/§6/§8.2，refs 1,865—1,897 字，六段式，数字只引不编）；"
    "② **入队**：`_labs/_add_mz_labs.py --cards 1-6`（queue 206→212，端口 8990—8995；L01 因本机 8990 被其它进程占用改 9005 复跑门禁，复用 HTML 0.1 分钟）；"
    "③ **批产**：`LABGEN_MODEL=sol`＋`run_batch.py --ids MZ-L01..L06 --workers 3`，19:55:07→20:25:39（墙钟 30.5 分钟；每卡 14.4—15.8 分钟；设计任务书 14,318—15,826 字；重试 0）；"
    "④ **门禁**：QA 12 关×6 全过、selftest 90/90（15／13／14／18／15／15）、`debug.extra()` 6—7 条全 true、`debug.smoke()` 5—9 步全过；"
    f"⑤ **三场景**：`_labs/_mz_3test.py` 6/6 PASS（iframe＋parentOrigin 收 1 条且 resultHtml 7,562—16,759 字／无参 0 条／file:// rc=0）；"
    f"⑥ **视觉**：`_labs/_mz_visual_audit.py` 6/6 PASS（1600×1000，lum 231.1—235.0，禁用底 `#10151c` 0.00%）；"
    "⑦ **体积**：正文 576,618 B（91,467／99,384／101,426／93,708／97,496／93,137）；"
    "⑧ **挂载**：`mount_labs.py`（`route_of` 增模型制作分支＋`NEW5` 条目）→ 8861 `/mzlab/` 目录页＋`/labs.html` 分课目录 6 链接，8 条 URL 探活 200；"
    f"⑨ **归档**：`/apps/ss2archive/103/模型制作/线上实践/` {N_FILES} 件/{TOT_MB} MB（6 卡×5 件＋实验方案 v0.1＋token 台账＋索引＋三场景结果＋manifest.json 逐件 SHA256），REMOTE_CHECK PASS；"
    "⑩ **台账**：CSV/MD 双写、归档台账、`_labs/status_events.json`、`_labs/103_课程情况统计表.md` 重生成并上传。"
    "**范围说明：按用户令「先做 1-6」，L07—L12 未入队未生成，口径记 6/12** | 本次提交（push origin/main） |")
lines.insert(j[0], newrow)

# §7 归档表：模型制作行后插入线上实践行
k7 = [k for k, ln in enumerate(lines) if ln.startswith("| 模型制作（05420） | 教材 tar v2")]
assert len(k7) == 1, k7
lines.insert(k7[0] + 1,
             "| 模型制作（05420） | 线上实践首批 L01—L06（6 卡×5 件＋实验方案＋token 台账＋索引＋三场景结果＋manifest） | "
             f"**已归档（2026-12-21）** | `/apps/ss2archive/103/模型制作/线上实践/`：{N_FILES} 件/{TOT_B:,} B（{TOT_MB} MB）——"
             "`labs/MZ-L01—L06/{page}.html｜设计任务书.md｜qa_result.json｜labgen_result.json｜qa_initial.png`＋`实验方案_v0.1.md`（10,045 B）＋"
             "`线上实践_token台账.md`（2,827 B）＋`mz_labs_index.html`（3,859 B）＋`mz_3test_result.json`（3,381 B）＋`manifest.json`（5,447 B，逐件 SHA256）；"
             "远端 ls 逐件字节核对 PASS |")

t = "\n".join(lines) + ("\n" if t.endswith("\n") else "")
LEDGER.write_text(t, encoding="utf-8")
print("课程台账 MD OK", LEDGER.stat().st_size, "B")

# ---------- 归档台账 ----------
a = ARCH.read_text(encoding="utf-8-sig")
banner = (
    "> **2026-12-21 增量（模型制作线上实践 L01—L06 首批 6 卡上线归档）**：`103/模型制作/线上实践/` "
    f"{N_FILES} 件/{TOT_MB} MB——`labs/MZ-L01—L06/` 各 5 件（`{{page}}.html`＋`设计任务书.md`＋`qa_result.json`＋"
    "`labgen_result.json`＋`qa_initial.png`）＋`实验方案_v0.1.md`（10,045 B）＋`线上实践_token台账.md`（2,827 B）＋"
    "`mz_labs_index.html`（3,859 B）＋`mz_3test_result.json`（3,381 B）＋`manifest.json`（5,447 B，逐件 SHA256）；"
    "`_mz_archive.py` 单文件直传（禁 tar），REMOTE_CHECK PASS；token 495,299（设计 226,442／生成 268,857／重试 0）。\n")
top = "> **2026-12-21 增量（模型制作随堂测验上线）**"
assert top in a
a = a.replace(top, banner + top, 1)

old_recent = ("> 最近更新：2026-12-21（模型制作随堂测验 62 题上线并归档 2 件/52,847 B，SHA256 核对一致；"
              "同日补录专业制图随堂 61 题明细行；专业效果图视频线 B2 批产归档 16 件≈240.9 MB，REMOTE_CHECK 16/16；token 610,882）")
new_recent = (f"> 最近更新：2026-12-21（**模型制作线上实践 L01—L06 归档 {N_FILES} 件/{TOT_MB} MB，REMOTE_CHECK PASS；token 495,299**；"
              "模型制作随堂测验 62 题归档 2 件/52,847 B，SHA256 核对一致；同日补录专业制图随堂 61 题明细行；"
              "专业效果图视频线 B2 批产归档 16 件≈240.9 MB，REMOTE_CHECK 16/16；token 610,882）")
assert old_recent in a
a = a.replace(old_recent, new_recent, 1)

al = a.splitlines()
kr = [x for x, ln in enumerate(al) if ln.startswith("| 模型制作·随堂 |")]
assert len(kr) == 1, kr
al.insert(kr[0] + 1,
          "| 模型制作·线上实践 | `103/模型制作/线上实践/` | "
          f"{N_FILES} | {TOT_MB} MB | 首批 MZ-L01—L06：`labs/MZ-L0N/{{page}}.html｜设计任务书.md｜qa_result.json｜labgen_result.json｜qa_initial.png`（6 卡×5 件）＋"
          "`实验方案_v0.1.md`＋`线上实践_token台账.md`＋`mz_labs_index.html`＋`mz_3test_result.json`＋`manifest.json`（逐件 SHA256）；"
          "QA 12/12×6、selftest 90/90、三场景 6/6、视觉 6/6；REMOTE_CHECK PASS | 2026-12-21 |")
a = "\n".join(al) + ("\n" if a.endswith("\n") else "")
ARCH.write_text(a, encoding="utf-8")
print("归档台账 OK", ARCH.stat().st_size, "B")

# ---------- visual_state ----------
vs = json.loads(VS.read_text(encoding="utf-8-sig"))
vs.update(VIS)
VS.write_text(json.dumps(vs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("visual_state OK", len(vs))

# ---------- status_events ----------
ev = json.loads(EV.read_text(encoding="utf-8-sig"))
ev.append({
    "time": "2026-12-21",
    "event": ("模型制作（05420）线上实践首批交付：按用户令「先做 1-6」只交付 MZ-L01—L06（6/12 卡），L07—L12 未入队未生成；"
              "15 张规格→6 份 spec（_labs/_mz_specs/MZ-L01—L06.json，refs 1,865—1,897 字）→入队（端口 8990—8995，L01 改 9005）→"
              "labgen sol 高推理批产（workers 3，19:55—20:25，30.5 分钟，重试 0，12 次 LLM 调用 495,299 tok）→"
              "QA 12 关×6 全过、selftest 90/90、extra 6—7、smoke 5—9 步；三场景 6/6（mz_3test_result.json）；视觉 6/6"
              "（lum 231.1—235.0、#10151c 0.00%）；正文 576,618 B；挂载 8861 /mzlab/＋/labs.html 分课目录 6 链接（8 URL 200）；"
              f"归档 /apps/ss2archive/103/模型制作/线上实践/ {N_FILES} 件/{TOT_MB} MB，逐件字节核验 PASS；"
              "台账 CSV/MD（§1 总览＋§2 行＋§6 变更记录＋§7 归档表）、文件存储与网盘归档台账、_labs/visual_state.json、"
              "_labs/status_events.json、_labs/103_课程情况统计表.md 同轮更新。口径：6/12 卡（L07—L12 待产），不写 12/12 齐全。"),
    "scope": "103/模型制作/线上实践",
})
EV.write_text(json.dumps(ev, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("status_events OK", len(ev))
