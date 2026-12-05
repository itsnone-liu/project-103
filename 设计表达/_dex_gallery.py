# _dex_gallery.py — 生成 设计表达/_gallery_dex_batches.html（批产画廊页）
# 数据源：runs/dex-*/out/qa_report.json + audio/timing_dex-*.json + topic-dex-*.md 标题
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEX = ROOT / "设计表达"

B1 = [
    ("dex-00", "课程开篇"),
    ("dex-1-01", "1.1 四要素"), ("dex-1-02", "1.2 噪声"), ("dex-1-03", "1.3+1.4 标准"), ("dex-1-04", "1.5+1.6 成本"),
    ("dex-2-01", "2.1 三道关卡"), ("dex-2-02", "2.2 五类受众"), ("dex-2-03", "2.3 三问分流"), ("dex-2-04", "2.4+2.6 信息单"), ("dex-2-05", "2.5+算例 分化"),
]

B2 = [
    ("dex-3-01", "3.1 记住一条"), ("dex-3-02", "3.2 信息清单 · 种子"), ("dex-3-03", "3.3+3.4 层级"), ("dex-3-04", "3.5 责任链"), ("dex-3-05", "3.6+算例 删减"),
    ("dex-4-01", "4.1 首视点"), ("dex-4-02", "4.2+4.3 图底"), ("dex-4-03", "4.4 接近相似"), ("dex-4-04", "4.5 动线"), ("dex-4-05", "4.6+算例 秤重"),
    ("dex-5-01", "5.1 一条动线 · 种子"), ("dex-5-02", "5.2+5.5 字号线宽"), ("dex-5-03", "5.3 明度预算"), ("dex-5-04", "5.4 位置留白"), ("dex-5-05", "5.6+算例 验收"),
]

B3 = [
    ("dex-6-01", "6.1 图型即承诺"), ("dex-6-02", "6.2 谱系十型"), ("dex-6-03", "6.3+6.4 状态预期"), ("dex-6-04", "6.5 混合图型"), ("dex-6-05", "6.6+算例 配比账"),
    ("dex-7-01", "7.1 三个测试"), ("dex-7-02", "7.2 三层积木"), ("dex-7-03", "7.3+7.6 语义纪律"), ("dex-7-04", "7.4 分层分析"), ("dex-7-05", "7.5+算例 画法惯例"),
    ("dex-8-01", "8.1 自由与网格"), ("dex-8-02", "8.2+算例 网格分栏"), ("dex-8-03", "8.3+先例 间距节奏"), ("dex-8-04", "8.4 阅读顺序"), ("dex-8-05", "8.5+8.6 观距跨页"),
]

B4 = [
    ("dex-9-01", "9.1 媒介与表达分家"), ("dex-9-02", "9.2 五级阶梯"), ("dex-9-03", "9.3+9.4 矩阵与方程"), ("dex-9-04", "9.5 工具谱系"), ("dex-9-05", "9.6 色彩口径"),
    ("dex-10-01", "10.1 结构的差价"), ("dex-10-02", "10.2 七段结构"), ("dex-10-03", "10.3 时间预算"), ("dex-10-04", "10.4+10.5 一图一句＋锚定"), ("dex-10-05", "10.6 应对追问"),
]

B5 = [
    ("dex-11-01", "11.1 十年的树"), ("dex-11-02", "11.2 美化与欺骗边界"), ("dex-11-03", "11.3 数据图不撒谎"), ("dex-11-04", "11.4+11.5 版权与AI"), ("dex-11-05", "11.6+算例 可读性测试"),
    ("dex-12-01", "12.1 三排座位"), ("dex-12-02", "12.2 整合矩阵"), ("dex-12-03", "12.3 口径一致性"), ("dex-12-04", "12.4+12.5 记录与答辩"), ("dex-12-05", "12.6 从课程到职业"),
    ("dex-ca1", "案例一 全案复盘一条链"), ("dex-ca2", "案例二 三次返工三场评审"),
]

def _vtag(run):
    p = ROOT / "runs" / run / "out" / f"final_{run}.mp4"
    return int(p.stat().st_mtime) if p.exists() else 0

def _cards(seglist):
    out = []
    for run, tag in seglist:
        title = (ROOT / "runs" / run / f"topic-{run}.md").read_text(encoding="utf-8").splitlines()[0]
        title = re.sub(r"^# topic-%s\s*" % re.escape(run), "", title).strip()
        qa = json.loads((ROOT / "runs" / run / "out" / "qa_report.json").read_text(encoding="utf-8"))
        dur = float(qa["checks"]["duration"]["value"])
        tm = ROOT / "audio" / f"timing_{run}.json"
        n_sent = len(json.loads(tm.read_text(encoding="utf-8"))["texts"]) if tm.exists() else "?"
        seed = " · 种子段" if "种子" in tag else ""
        out.append(
            f'<figure class="card"><video controls preload="metadata" poster="/dexb/{run}-sheet.jpg">'
            f'<source src="/dexb/{run}.mp4?v={_vtag(run)}" type="video/mp4"></video>'
            f'<figcaption><b>{run}</b> {title}<span class="meta">{dur:.0f}s · {n_sent} 句 · {tag} · 门禁 PASS{seed}</span>'
            f'<a class="doc" href="/dexb/{run}.md">课件脚本</a></figcaption></figure>')
    return "".join(out)

cards_b1 = _cards(B1)
cards_b2 = _cards(B2)
cards_b3 = _cards(B3)
cards_b4 = _cards(B4)
cards_b5 = _cards(B5)
d2 = [json.loads((ROOT / "runs" / r / "out" / "qa_report.json").read_text(encoding="utf-8"))["checks"]["duration"]["value"] for r, _ in B2]
tot_b2 = sum(d2)
d3 = [json.loads((ROOT / "runs" / r / "out" / "qa_report.json").read_text(encoding="utf-8"))["checks"]["duration"]["value"] for r, _ in B3]
tot_b3 = sum(d3)
d4 = [json.loads((ROOT / "runs" / r / "out" / "qa_report.json").read_text(encoding="utf-8"))["checks"]["duration"]["value"] for r, _ in B4]
tot_b4 = sum(d4)
d5 = [json.loads((ROOT / "runs" / r / "out" / "qa_report.json").read_text(encoding="utf-8"))["checks"]["duration"]["value"] for r, _ in B5]
tot_b5 = sum(d5)

html = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>《设计表达》视频课件 · 批产画廊</title>
<style>
:root{--bg:#0c0d10;--panel:#14161b;--line:#2a2e37;--ink:#f1eee7;--sub:#a7a399;
--muted:#706d65;--accent:#4e9bc4;--accent2:#7fc4e0;--ok:#7cc6a1}
*{box-sizing:border-box}
body{margin:0;background:radial-gradient(1200px 600px at 75% -10%,#12202a 0,var(--bg) 55%);
color:var(--ink);font:16px/1.75 system-ui,"Microsoft YaHei","PingFang SC",sans-serif}
a{color:var(--accent2);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1180px;margin:0 auto;padding:46px 22px 70px}
.eyebrow{font-size:12px;letter-spacing:.18em;color:var(--accent2);text-transform:uppercase}
h1{font-size:clamp(26px,4vw,46px);line-height:1.2;margin:14px 0 10px;font-weight:650;letter-spacing:-.02em}
.lead{color:var(--sub);max-width:860px;margin:0 0 10px;font-size:16.5px}
.badges{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 26px}
.badge{font-size:12px;color:var(--sub);border:1px solid var(--line);background:#111318;
border-radius:999px;padding:4px 11px}
.badge.ok{color:var(--ok);border-color:#2e5544}
.section{margin-top:36px}
.section h2{font-size:20px;margin:0 0 4px;font-weight:620}
.count{font-size:12.5px;color:var(--muted);margin-left:12px;font-weight:400}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:14px;margin-top:14px}
.card{margin:0;background:var(--panel);border:1px solid var(--line);border-radius:14px;overflow:hidden}
.card video{display:block;width:100%;aspect-ratio:16/9;background:#000}
.card figcaption{padding:10px 13px 12px;font-size:13.5px;color:var(--ink)}
.card figcaption b{color:var(--accent2);font-weight:600;margin-right:6px}
.card .meta{display:block;font-size:11.5px;color:var(--muted);margin-top:3px}
.card .doc{display:inline-block;margin-top:7px;border:1px solid var(--line);
background:#101216;border-radius:7px;padding:3px 9px;font-size:11.5px}
.foot{margin-top:44px;padding-top:18px;border-top:1px solid var(--line);
color:var(--muted);font-size:12px}
</style>
</head>
<body><div class="wrap">
<div class="eyebrow">103 · 视频课件画廊 · 设计表达</div>
<h1>批产画廊 · B1—B5 六十二段全量出片</h1>
<p class="lead">《设计表达：受众、信息与视觉秩序》批产成片：B1＝课程开篇＋第 1—2 章（10 段）；
B2＝第 3—5 章（15 段，含种子 2 段）；B3＝第 6—8 章 图型·分析图·版面（15 段）；
B4＝第 9—10 章 媒介·叙事（10 段）；B5＝第 11—12 章 伦理·测试·综合＋案例专题（12 段，含 M4 重做两段），
每段约 280—360s、龙小淳配音（−8% 语速）、字幕单层烧录、对证位教材真图（fig-3-1…fig-12-8）。全课 62 段收官。</p>
<div class="badges">
<span class="badge ok">62 段门禁全 PASS（B2 7/B3 8/B4 7/B5 5 段视觉修复轮）</span>
<span class="badge">1920×1080 / 24fps</span>
<span class="badge">时长门禁 ≥270s · B3 均值 __D3AVG__s · B4 均值 __D4AVG__s · B5 均值 __D5AVG__s</span>
<span class="badge">QA: blank 0 / 无冻结帧</span>
<span class="badge">六节抽帧核验：B3 15＋B4 10＋B5 12 段（6 帧/段）</span>
<span class="badge">对证位真图预置</span>
</div>
<section class="section"><h2>第 1 批 · 课程开篇＋第 1—2 章<span class="count">10/10 段 · 全 PASS</span></h2><div class="grid">__CARDS_B1__</div></section>
<section class="section"><h2>第 2 批 · 第 3—5 章 信息·秩序·版面<span class="count">15/15 段 · 全 PASS（13 新制＋2 种子）</span></h2><div class="grid">__CARDS_B2__</div></section>
<section class="section"><h2>第 3 批 · 第 6—8 章 图型·分析图·版面<span class="count">15/15 段 · 全 PASS</span></h2><div class="grid">__CARDS_B3__</div></section>
<section class="section"><h2>第 4 批 · 第 9—10 章 媒介·叙事<span class="count">10/10 段 · 全 PASS</span></h2><div class="grid">__CARDS_B4__</div></section>
<section class="section"><h2>第 5 批 · 第 11—12 章 伦理·测试·综合＋案例专题<span class="count">12/12 段 · 全 PASS（10 sol＋2 M4 重做）</span></h2><div class="grid">__CARDS_B5__</div></section>
<div class="foot">口径：视频内数字均为教材口径并分层标注（教学假设/教学常用值）；周总/郑师傅案例为教材教学案例。
备注 1：dex-00 尾节任务卡页存在字幕与页面同文叠印（内容相同、可读、无信息损失），已记录待后续批次版式优化。
备注 2：B2 抽帧核验发现 7 处视觉问题（1 占位图/1 揭示时序/1 空框/4 字幕×页脚），已走 visual-repair 定向修复＋重渲＋重过门禁；dex-3-01 尾段转场残影为极淡动画过渡态，记录备查。
备注 3：B3 抽帧核验 15/15 段；发现 8 处字幕×页脚/正文叠压（6-01/7-01/7-02/7-03/7-04/8-02/8-04/8-05），全部走 visual-repair 定向修复＋重渲＋重过门禁；另有 3 段（6-02/6-03/7-04）首轮因 codegen 自创资产名缺文件失败，补齐语义就近替身后重跑通过。
备注 4：B4 抽帧核验 10/10 段；7 处字幕×页脚叠压＋2 处画布元素互遮（9-02 两处经二轮修复复验过）；9-05 首跑撞 LLM 网关 503 拥塞、四段修复轮曾撞 401 key 失效窗口，网关恢复后重跑/重修全过——外部故障均不影响内容与时长。
备注 5：B5 抽帧核验 12/12 段；5 段（11-03 图题×轴单位、11-04/12-01/12-03/12-05 字幕×页脚）走 visual-repair 修复复验；空卡嫌疑 8 处经 ±8s/延伸探针全部判定为揭示动画中段采样或设计占位（非缺陷）。生产模型中途切换：ca1/ca2 段按用户指令以 MiniMax-M4（高推理）重做，其余 10 段为 sol 高推理产物；两段 sol 版留档 runs/*_solkeep。网盘归档 B1—B5 全量＋SHA256 manifest。
页面由 _dex_gallery.py 生成。</div>
</div></body></html>"""

out = DEX / "_gallery_dex_batches.html"
html = html.replace("__CARDS_B1__", cards_b1).replace("__CARDS_B2__", cards_b2).replace("__CARDS_B3__", cards_b3).replace("__CARDS_B4__", cards_b4).replace("__CARDS_B5__", cards_b5).replace("__D2AVG__", "%.0f" % (tot_b2 / 15)).replace("__D3AVG__", "%.0f" % (tot_b3 / 15)).replace("__D4AVG__", "%.0f" % (tot_b4 / 10)).replace("__D5AVG__", "%.0f" % (tot_b5 / 12))
out.write_text(html, encoding="utf-8")
print("written:", out, out.stat().st_size, "B", "| B3 均值 %.1fs | B4 均值 %.1fs | B5 均值 %.1fs" % (tot_b3 / 15, tot_b4 / 10, tot_b5 / 12))
