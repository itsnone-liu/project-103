# -*- coding: utf-8 -*-
"""mount_labs.py — 把实验室挂上 8861 路由并在 /labs.html 目录页登记（幂等，可反复运行）。

做法：在 _serve_t1.py 的 serve_forever 之前插入/替换一段带标记的代码块
（FILES 路由 + 两门课目录表 + 重载 _labs_page），然后重启 8861 进程。
用法：python _labs/mount_labs.py [--no-restart]
"""
from __future__ import annotations
import argparse, json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SERVER = ROOT / "_serve_t1.py"
QUEUE = json.loads((HERE / "queue.json").read_text(encoding="utf-8-sig"))
BEGIN = "# ======== LABS AUTO BEGIN (mount_labs.py) ========"
END = "# ======== LABS AUTO END ========"


# NEW5_CODE：注入到 server 块尾的代码（五门新课目录段＋_labs_page 包装）。__NEW5_SECTIONS__ 在 build 时替换为 JSON。
NEW5_CODE = '''
# ---- NEW5 五门新课目录（DEX/GC/CAD/GLN/ZSG，mount_labs 2026-12-10）----
_NEW5_SECTIONS = __NEW5_SECTIONS__
_prev = "{{DSSROWS}}</table>"
for _pfx, _title, _meta in _NEW5_SECTIONS:
    _tag = "{{" + _pfx + "ROWS}}"
    if _tag not in LABS_PAGE and _prev in LABS_PAGE:
        LABS_PAGE = LABS_PAGE.replace(
            _prev, _prev + "<h2>" + _title + "</h2>" +
            '<p class="meta">' + _meta + "</p>" +
            '<table><tr><th>编号</th><th>实验</th><th>教材锚点</th><th>状态</th></tr>' + _tag + "</table>", 1)
    _prev = _tag + "</table>"
LABS_PAGE = LABS_PAGE.replace("（《室内空间设计》＋《设计制图》＋《商业空间设计》）</h1>",
                              "（103 课程库 · 分课目录）</h1>", 1)

_orig_labs_page = _labs_page
def _labs_page():
    html = _orig_labs_page()
    for _pfx, _t_, _m_ in _NEW5_SECTIONS:
        _out = []
        for _id, _name, _ch, _st, _url in _NEW5_ROWS.get(_pfx, []):
            if _st == "online":
                _out.append(f'<tr><td><b>{_id}</b></td><td><a href="{_url}">{_name}</a></td>'
                            f'<td>{_ch}</td><td><span class="tag">✅ 可玩</span></td></tr>')
            else:
                _t = "试玩" if _st == "试玩" else "规划中"
                _out.append(f'<tr><td>{_id}</td><td>{_name}</td><td>{_ch}</td>'
                            f'<td><span class="tag todo">{_t}</span></td></tr>')
        html = html.replace("{{" + _pfx + "ROWS}}", "".join(_out))
    return html
'''


# 室内空间设计目录（编号/名称/章节）：L04K 与 L06P 是历史条目，保留
ISD_LABS = [
    ("L01", "观察与问题标注：居住摩擦证据图", "第1–2章"),
    ("L02", "人体尺度与动作包络叠加", "第3章"),
    ("L03", "居住需求档案与气泡图任务书", "第2章"),
    ("L04", "U90全户型功能组织与动线冲突", "第4章"),
    ("L04K", "厨房工作三角与折返计数", "第7章"),
    ("L05", "动线与通达：起终点与障碍路径", "第4章"),
    ("L06P", "U90 双档3D渲染预演（L06渲染层）", "第5–6章"),
    ("L06", "空间围合与视线分析", "第5–6章"),
    ("L07", "采光与照明四场景切换", "第8章"),
    ("L08", "材料色彩七属性对比", "第9章"),
    ("L09", "家具收纳与多情境切换", "第10章"),
    ("L10", "技术疑点三层分类与待核单", "第11章"),
    ("L11", "A/B 表达与同伴评议", "第12章"),
    ("L12", "综合项目作品包（承接各实验）", "第12章"),
]

DRW_META = {
    "DRW-L01": ("量你自己的房间（尺寸账·闭合检查）", "第1章"),
    "DRW-L02": ("尺寸标注工作台★（四要素·三层）", "第2章"),
    "DRW-L04": ("形体拆解实验（爆炸拆解·三视图）", "第4章"),
    "DRW-L05": ("轴测参数工作台（斜二测/正等测双窗）", "第5章"),
    "DRW-L07": ("建施图寻宝（分层·三问·跨图对数）", "第7章"),
    "DRW-L08": ("平面布置工作台★（家具·动线净宽）", "第8章"),
    "DRW-L09": ("剖切位置选择器（节点轮廓·索引闭环）", "第9章"),
    "DRW-L10": ("图纸目录拼装（五类错·版本账）", "第10章"),
    "DRW-L12": ("全套整合＋答辩导出（三笔账）", "第12章"),
}

BSD_META = {
    "BSD-L01": ("同场竞技（三店×指标×时段蹲点对照）", "第1章"),
    "BSD-L02": ("顾客旅程图（时间轴·情绪曲线·掉队标记）", "第2章"),
    "BSD-L03": ("商场平面读图（业态配比·主力店·走线）", "第3章"),
    "BSD-L04": ("品牌概念板★（三轨令牌·删词测试）", "第4章"),
    "BSD-L05": ("动线与坪效★（拖拽布局·三读数联动）", "第5章"),
    "BSD-L06": ("门面三视角（店招·橱窗·三秒可读）", "第6章"),
    "BSD-L07": ("陈列布点★（VP/PP/IP分层·五画像路径）", "第7章"),
    "BSD-L08": ("照明方案与验收★（三层光·E=I÷d²）", "第8章"),
    "BSD-L09": ("材料板与工艺方案★（样板·对色·全周期账）", "第9章"),
    "BSD-L10": ("触点地图与整改清单★（旅程×触点·硬规则排期）", "第10章"),
    "BSD-L11": ("开业倒排计划与预算表★（关键路径·延误代价）", "第11章"),
    "BSD-L12": ("课程总答辩★（方案总包·满月对账·一分钟版）", "第12章"),
}

DSS_META = {
    "DSS-L01": ("标准登记台★（5部×六项信息·检索渠道）", "第1章"),
    "DSS-L02": ("设计依据清单编制（六板块·冲突优先次序）", "第2章"),
    "DSS-L03": ("面积判定标注（2.20m分界·全面积/1/2）", "第3章"),
    "DSS-L04": ("新旧住宅指标对照卡（8组·旧值标废止）", "第4章"),
    "DSS-L05": ("图面符号自查（目录编排·符号必要性）", "第5章"),
    "DSS-L06": ("疏散宽度计算台★（四步同屏·双线核净宽）", "第6章"),
    "DSS-L07": ("无障碍路径核查（1:12·1.20·850/650·1.50）", "第7章"),
    "DSS-L08": ("照度实测比对（测点·均匀度·偏差整改）", "第8章"),
    "DSS-L09": ("材料环保验收计划（限量·报告·节点）", "第9章"),
    "DSS-L10": ("绿色建材选样表（认证·限量·节能）", "第10章"),
    "DSS-L11": ("家具净距校核（主通道900·次通道600）", "第11章"),
    "DSS-L12": ("分项工程验收计划（层级·隐蔽节点）", "第12章"),
    "DSS-L13": ("开工申报材料清单（材料·禁止行为·作业时间）", "第13章"),
    "DSS-L14": ("四阶段合规留痕（方案/初设/施工图/验收）", "第14章"),
    "DSS-L15": ("综合审查台★（四张表＋计算书＋四段报告）", "附录"),
}


LEGACY_ISD = {  # 已上线但不在本批队列里的历史实验
    "L03": ("室内空间设计/线上实践/labs/ISD-L03", "bubble_lab.html", "/isd-l03.html"),
    "L04": ("室内空间设计/线上实践/labs/ISD-L04", "unit_lab.html", "/isd-l04.html"),
    "L04K": ("室内空间设计/线上实践/labs/ISD-L04K", "kitchen_lab.html", "/isd-l04k.html"),
    "L06P": ("室内空间设计/线上实践/labs/ISD-L06", "render_preview.html", "/isd-l06-preview.html"),
}


def route_of(spec: dict) -> str:
    if spec["course"] == "设计制图":
        return f"/drwlab/{spec['page']}"
    if spec["course"] == "商业空间设计":
        return f"/bsdlab/{spec['page']}"
    if spec["course"] == "设计标准与规范":
        return f"/dsslab/{spec['page']}"
    if spec["course"] == "设计表达":
        return f"/deelab/{spec['page']}"
    if spec["course"] == "构成":
        return f"/gclab/{spec['page']}"
    if spec["course"] == "计算机辅助设计":
        return f"/cadlab/{spec['page']}"
    if spec["course"] == "设计概论":
        return f"/glnlab/{spec['page']}"
    if spec["course"] == "装饰材料与构造":
        return f"/zsglab/{spec['page']}"
    if spec["course"] == "室内环境设计初步":
        return f"/inelab/{spec['page']}"
    if spec["course"] == "景观设计基础":
        return f"/lslab/{spec['page']}"
    if spec["course"] == "专业制图":
        return f"/drw2lab/{spec['page']}"
    if spec["course"] == "专业效果图":
        return f"/xgtlab/{spec['page']}"
    if spec["course"] == "模型制作":
        return f"/mzlab/{spec['page']}"
    return f"/isd-{spec['id'].lower().replace('isd-', '', 1)}.html"


def gate_ok(d: Path) -> bool:
    q = d / "qa_result.json"
    if not q.exists():
        return False
    try:
        return bool(json.loads(q.read_text(encoding="utf-8")).get("pass"))
    except Exception:
        return False


def isd_status() -> dict[str, str]:
    st = {}
    for lid, (rel, page, _url) in LEGACY_ISD.items():
        d = ROOT / rel
        if lid == "L06P":
            st[lid] = "preview" if (d / page).exists() else "规划中"
        else:
            st[lid] = "online" if (d / page).exists() else "规划中"
    for s in QUEUE:
        if s["course"] != "室内空间设计":
            continue
        lid = s["id"].split("-")[1]
        d = ROOT / s["dir"]
        st[lid] = "online" if (d / s["page"]).exists() and gate_ok(d) else (
            "试玩" if (d / s["page"]).exists() else "规划中")
    return st


def build_block() -> str:
    L = [BEGIN, "# 本块由 _labs/mount_labs.py 生成，勿手改（重跑整块替换）"]
    # ---- 路由
    for s in QUEUE:
        page = ROOT / s["dir"] / s["page"]
        if not page.exists():
            continue
        L.append(f'FILES["{route_of(s)}"] = ROOT / "{page.relative_to(ROOT).as_posix()}"')
        qa = ROOT / s["dir"] / "qa_initial.png"
        if qa.exists():
            L.append(f'FILES["{route_of(s)[:-5]}-qa.png"] = ROOT / "{qa.relative_to(ROOT).as_posix()}"')
    # ---- ISD 目录状态
    st = isd_status()
    L.append("")
    L.append("_ISD_STATUS = " + json.dumps(st, ensure_ascii=False))
    L.append("_LAB_ROUTES = " + json.dumps(
        {lid: (LEGACY_ISD[lid][2] if lid in LEGACY_ISD else f"/isd-{lid.lower().replace('isd-', '', 1)}.html")
         for lid, *_ in ISD_LABS}, ensure_ascii=False))
    L.append(f"_ISD_LABS = {json.dumps([[a, b, c] for a, b, c in ISD_LABS], ensure_ascii=False)}")
    drw = []
    for s in QUEUE:
        if s["course"] != "设计制图":
            continue
        name, ch = DRW_META.get(s["id"], (s["id"], ""))
        d = ROOT / s["dir"]
        status = "online" if (d / s["page"]).exists() and gate_ok(d) else (
            "试玩" if (d / s["page"]).exists() else "规划中")
        drw.append([s["id"], name, ch, status, route_of(s)])
    L.append(f"_DRW_ROWS = {json.dumps(drw, ensure_ascii=False)}")
    bsd = []
    for s in QUEUE:
        if s["course"] != "商业空间设计":
            continue
        name, ch = BSD_META.get(s["id"], (s["id"], ""))
        d = ROOT / s["dir"]
        status = "online" if (d / s["page"]).exists() and gate_ok(d) else (
            "试玩" if (d / s["page"]).exists() else "规划中")
        bsd.append([s["id"], name, ch, status, route_of(s)])
    L.append(f"_BSD_ROWS = {json.dumps(bsd, ensure_ascii=False)}")
    dss = []
    for s_ in QUEUE:
        if s_["course"] != "设计标准与规范":
            continue
        name, ch = DSS_META.get(s_["id"], (s_["id"], ""))
        d_ = ROOT / s_["dir"]
        status = "online" if (d_ / s_["page"]).exists() and gate_ok(d_) else (
            "试玩" if (d_ / s_["page"]).exists() else "规划中")
        dss.append([s_["id"], name, ch, status, route_of(s_)])
    L.append(f"_DSS_ROWS = {json.dumps(dss, ensure_ascii=False)}")
    L.append('FILES["/dsslab/"] = ROOT / "_labs/dss_labs_index.html"')
    # ---- NEW5：五门新课（DEX/GC/CAD/GLN/ZSG）行数据 + 索引页路由（2026-12-10）
    NEW5 = [
        ("设计表达", "DEX", "deelab", "dex",
         "《设计表达》线上实践 · 实验目录",
         "配套读本 v0.2.1（12 章）· 推进线十二站 · 青禾巷冻结包只引用不另编 · 纸底亮色系；平台回传 COURSE_PRACTICE_SUBMIT；三层反馈分列，不合成总分。"),
        ("构成", "GC", "gclab", "gc",
         "《构成》线上实践 · 实验目录",
         "配套读本三篇 12 章 · 一章一实验 · L04–L08 真色训练 · 白底浅青灰；平台回传 COURSE_PRACTICE_SUBMIT；三层反馈分列。"),
        ("计算机辅助设计", "CAD", "cadlab", "cad",
         "《计算机辅助设计》线上实践 · 实验目录",
         "配套教材 v0.1.1（12 章 96/96 配图）· 一章一实验 · 青禾巷冻结包（沿用设计表达）只引用 · 浅青灰阶；平台回传 COURSE_PRACTICE_SUBMIT。"),
        ("设计概论", "GLN", "glnlab", "gln",
         "《设计概论》线上实践 · 实验目录",
         "指定教材 2025 年版 21 章＋考纲 · 12 卡分组覆盖 · 引文带页级锚注（印刷页＝PDF页−11）· 纸面；平台回传 COURSE_PRACTICE_SUBMIT。"),
        ("装饰材料与构造", "ZSG", "zsglab", "zsg",
         "《装饰材料与构造》线上实践 · 实验目录",
         "配套教材 v1.0 三篇 12 章 · 材料 9＋构造 3 · 数值区间只引教材不另编 · 白底墨灰；平台回传 COURSE_PRACTICE_SUBMIT。"),
        ("室内环境设计初步", "INE", "inelab", "ine",
         "《室内环境设计初步》线上实践 · 实验目录",
         "配套读本 v1.0（认知 4＋要素 6＋交付 2，12 章）· 一章一实验 · 青禾巷冻结包（89.4㎡ 面积账/CP1—CP6 作业链）只引用不另编 · L12 只串不重算 · 白底浅青灰（与课程配图一致）；平台回传 COURSE_PRACTICE_SUBMIT。"),
        ("景观设计基础", "LS", "lslab", "ls",
         "《景观设计基础》线上实践 · 实验目录",
         "配套读本 v1.0（认知 4＋要素 5＋方法 3，12 章）· 一章一实验 · 三角地冻结包（960㎡ 七块面积账/44 座/12 盏灯/52 万/45 天，CP1—CP6 作业链）只引用不另编 · L12 只串不重算 · 白底浅青灰（与课程配图一致）；平台回传 COURSE_PRACTICE_SUBMIT。"),
        ("专业制图", "DRW2", "drw2lab", "drw2",
         "《专业制图》线上实践 · 实验目录",
         "配套读本 v1.0（14733，制图认知 4＋轴网与尺寸 4＋室内交付 4，12 章）· 一章一实验 · 青禾巷 17 号冻结包（5600×4500 净形/三套尺寸/标高链/240 断面账/CP1—CP6 作业链）只引用不另编 · L12 只串不重算 · 浅青灰阶纸底；平台回传 COURSE_PRACTICE_SUBMIT。"),
        ("专业效果图", "XGT", "xgtlab", "xgt",
         "《专业效果图》线上实践 · 实验目录",
         "配套读本 v1.0（14731，认知 4＋表现 4＋成图 4，12 章）· 一章一实验 · 青禾巷 17 号冻结包（视高 1500／视距 4200／出图 1:25／60/30/10／40 分钟三重闸 15/15/10／A3 内框 390×267，CP1—CP6 作业链）只引用不另编 · L12 只串不重算 · 白底浅青灰（与课程配图一致）；平台回传 COURSE_PRACTICE_SUBMIT。"),
        ("模型制作", "MZ", "mzlab", "mz",
         "《模型制作》线上实践 · 实验目录",
         "配套读本 v1.0（05420，12 章）· 一章一实验 · 青禾巷一案三模冻结包（甲 1:100 底盘 400×240／乙 1:50 底盘 140×380／丙 1:25 底盘 240×300；草模 4h·研究模 16h·表现模 40h；预算 甲 40／乙 60／丙 120 元，CP1—CP6 作业链）只引用不另编 · 首批 L01—L06 · 白底浅青灰（与课程配图一致）；平台回传 COURSE_PRACTICE_SUBMIT。"),
    ]

    def _short(name: str) -> str:
        return name.split("：", 1)[0] if "：" in name else name

    def _chlabel(s: dict) -> str:
        import re as _re
        nums = []
        for c in s["chapter"]:
            b = c.rsplit("/", 1)[-1]
            m = _re.search(r"第(\d+)章", b) or _re.search(r"ch(\d+)", b)
            if m:
                nums.append(int(m.group(1)))
        if not nums:
            return "—"
        return f"第{nums[0]}章" if len(nums) == 1 else f"第{nums[0]}–{nums[-1]}章"

    new5_rows = {}
    for course, pfx, route, idx, title, meta in NEW5:
        rr = []
        for s in QUEUE:
            if s.get("course") != course:
                continue
            d = ROOT / s["dir"]
            status = "online" if (d / s["page"]).exists() and gate_ok(d) else (
                "试玩" if (d / s["page"]).exists() else "规划中")
            rr.append([s["id"], _short(s["plan_row"]), _chlabel(s), status, route_of(s)])
        new5_rows[pfx] = rr
        L.append(f"_{pfx}_ROWS = {json.dumps(rr, ensure_ascii=False)}")
        L.append(f'FILES["/{route}/"] = ROOT / "_labs/{idx}_labs_index.html"')
    L.append("_NEW5_ROWS = " + json.dumps(new5_rows, ensure_ascii=False))
    L.append('''
def _labs_page():
    rows, featured, drw, bsd, dss = [], [], [], [], []
    for _id, _name, _ch in _ISD_LABS:
        _status = _ISD_STATUS.get(_id, "规划中")
        _url = _LAB_ROUTES.get(_id, f"/isd-{_id.lower().replace('isd-', '', 1)}.html")
        if _status == "online":
            rows.append(f'<tr><td><b>{_id}</b></td><td><a href="{_url}">{_name}</a></td>'
                        f'<td>{_ch}</td><td><span class="tag">✅ 可玩</span></td></tr>')
            featured.append(f'<div class="item"><b><a href="{_url}">🎮 {_name}</a></b>'
                            f'<span class="tag">✅ 已上线</span>'
                            f'<span class="meta"> · {_ch}</span></div>')
        elif _status == "preview":
            rows.append(f'<tr><td><b>{_id}</b></td><td><a href="{_url}">{_name}</a></td>'
                        f'<td>{_ch}</td><td><span class="tag">🧪 可体验</span></td></tr>')
        else:
            _t = "试玩" if _status == "试玩" else "规划中"
            rows.append(f'<tr><td>{_id}</td><td>{_name}</td><td>{_ch}</td>'
                        f'<td><span class="tag todo">{_t}</span></td></tr>')
    for _id, _name, _ch, _st, _url in _DRW_ROWS:
        if _st == "online":
            drw.append(f'<tr><td><b>{_id}</b></td><td><a href="{_url}">{_name}</a></td>'
                       f'<td>{_ch}</td><td><span class="tag">✅ 可玩</span></td></tr>')
        else:
            _t = "试玩" if _st == "试玩" else "规划中"
            drw.append(f'<tr><td>{_id}</td><td>{_name}</td><td>{_ch}</td>'
                       f'<td><span class="tag todo">{_t}</span></td></tr>')
    for _id, _name, _ch, _st, _url in _BSD_ROWS:
        if _st == "online":
            bsd.append(f'<tr><td><b>{_id}</b></td><td><a href="{_url}">{_name}</a></td>'
                       f'<td>{_ch}</td><td><span class="tag">✅ 可玩</span></td></tr>')
        else:
            _t = "试玩" if _st == "试玩" else "规划中"
            bsd.append(f'<tr><td>{_id}</td><td>{_name}</td><td>{_ch}</td>'
                       f'<td><span class="tag todo">{_t}</span></td></tr>')
    for _id, _name, _ch, _st, _url in _DSS_ROWS:
        if _st == "online":
            dss.append(f'<tr><td><b>{_id}</b></td><td><a href="{_url}">{_name}</a></td>'
                       f'<td>{_ch}</td><td><span class="tag">✅ 可玩</span></td></tr>')
        else:
            _t = "试玩" if _st == "试玩" else "规划中"
            dss.append(f'<tr><td>{_id}</td><td>{_name}</td><td>{_ch}</td>'
                       f'<td><span class="tag todo">{_t}</span></td></tr>')
    return (LABS_PAGE.replace("{{ROWS}}", "".join(rows))
                     .replace("{{FEATURED}}", "".join(featured))
                     .replace("{{DRWROWS}}", "".join(drw))
                     .replace("{{BSDROWS}}", "".join(bsd))
                     .replace("{{DSSROWS}}", "".join(dss)))


_H1_OLD = "<h1>《室内空间设计》线上实践 · 实验目录</h1>"
_H1_NEW = "<h1>线上实践 · 交互实验目录（《室内空间设计》＋《设计制图》）</h1>"
if _H1_OLD in LABS_PAGE:
    LABS_PAGE = LABS_PAGE.replace(_H1_OLD, _H1_NEW)
LABS_PAGE = LABS_PAGE.replace("（《室内空间设计》＋《设计制图》）</h1>", "（《室内空间设计》＋《设计制图》＋《商业空间设计》）</h1>", 1)
_TBL_ANCHOR = ("<table><tr><th>编号</th><th>实验</th><th>教材锚点</th><th>状态</th></tr>"
               "{{ROWS}}</table>")
if "{{DRWROWS}}" not in LABS_PAGE and _TBL_ANCHOR in LABS_PAGE:
    LABS_PAGE = LABS_PAGE.replace(
        _TBL_ANCHOR,
        _TBL_ANCHOR + '\\n<h2>《设计制图》线上实践 · 实验目录</h2>'
        '<p class="meta">配套读本 v1.0（12章）· 一章一实验 · 青枫里401冻结包；'
        '导出契约 drw-lab-v1；三层反馈分列，不合成总分。</p>'
        '<table><tr><th>编号</th><th>实验</th><th>教材锚点</th><th>状态</th></tr>{{DRWROWS}}</table>')
if "{{BSDROWS}}" not in LABS_PAGE and "{{DRWROWS}}</table>" in LABS_PAGE:
    LABS_PAGE = LABS_PAGE.replace(
        "{{DRWROWS}}</table>",
        "{{DRWROWS}}</table>"
        '\\n<h2>《商业空间设计》线上实践 · 实验目录</h2>'
        '<p class="meta">配套读本审阅版 v1（12章）· 一章一实验 · 梧桐市集云梧广场店冻结包；'
        '导出契约 lab-submit-v1（window.LAB.submit）· 提交栏常驻可部分提交；三层反馈分列，不合成总分。</p>'
        '<table><tr><th>编号</th><th>实验</th><th>教材锚点</th><th>状态</th></tr>{{BSDROWS}}</table>', 1)
if "{{DSSROWS}}" not in LABS_PAGE and "{{BSDROWS}}</table>" in LABS_PAGE:
    LABS_PAGE = LABS_PAGE.replace(
        "{{BSDROWS}}</table>",
        "{{BSDROWS}}</table>"
        '\\n<h2>《设计标准与规范》线上实践 · 实验目录</h2>'
        '<p class="meta">配套教材 14 章 ＋ 附录综合实训（15 个实验，一章一实训）· 云岫路18号 200㎡餐饮空间教学案例；'
        '统一契约 lab-submit-v1（window.LAB.submit）· 提交栏常驻可部分提交；三层反馈分列，不合成总分。</p>'
        '<table><tr><th>编号</th><th>实验</th><th>教材锚点</th><th>状态</th></tr>{{DSSROWS}}</table>', 1)
''')
    L.append(NEW5_CODE.replace("__NEW5_SECTIONS__", json.dumps(
        [[p, t, m] for _, p, _, _, t, m in NEW5], ensure_ascii=False)))
    L.append(END)
    return "\n".join(L) + "\n"


def patch_server() -> bool:
    src = SERVER.read_text(encoding="utf-8")
    block = build_block()
    if BEGIN in src and END in src:
        pre = src.split(BEGIN)[0]
        post = src.split(END, 1)[1]
        new = pre + block + post
    else:
        anchor = "socketserver.TCPServer.allow_reuse_address = True"
        if anchor not in src:
            raise SystemExit("未找到插入锚点")
        new = src.replace(anchor, block + "\n\n" + anchor, 1)
    if new != src:
        SERVER.write_text(new, encoding="utf-8")
        return True
    return False


def restart_server() -> str:
    try:
        out = subprocess.run(["netstat", "-ano"], capture_output=True, text=True).stdout
    except Exception:
        out = ""
    pids = {line.split()[-1] for line in out.splitlines()
            if ":8861" in line and "LISTEN" in line.upper()}
    killed = []
    for pid in pids:
        if pid.isdigit():
            subprocess.run(["taskkill", "/PID", pid, "/F"], capture_output=True)
            killed.append(pid)
    time.sleep(1.5)
    logf = open(HERE / "server_8861.log", "ab")
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    subprocess.Popen([sys.executable, "-X", "utf8", str(SERVER)], cwd=str(ROOT), env=env,
                     stdout=logf, stderr=logf, creationflags=0x00000008)  # DETACHED_PROCESS
    time.sleep(2.5)
    return ",".join(killed) or "none"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-restart", action="store_true")
    a = ap.parse_args()
    print("patched" if patch_server() else "unchanged")
    if not a.no_restart:
        print("killed:", restart_server())
    return 0


if __name__ == "__main__":
    sys.exit(main())
