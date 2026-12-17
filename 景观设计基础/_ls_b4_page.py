# -*- coding: utf-8 -*-
"""_ls_b4_page.py — 组装 B4 审片页 _gallery_ls_b4.html（16 段：第 10—12 章，全课收官）。"""
import json
from pathlib import Path

LS = Path(__file__).resolve().parent
cards = (LS / "_ls_b4_cards.html").read_text(encoding="utf-8")
data = json.loads((LS / "_ls_b4_cards.json").read_text(encoding="utf-8"))
total_tok = sum(x["total"] for x in data)
total_mb = sum(x["mb"] for x in data)
total_dur = sum(x["dur"] for x in data)
dmin = min(x["dur"] for x in data)
dmax = max(x["dur"] for x in data)

CSS = """<style>
:root{
  --bg:#0c0d10; --panel:#14161b; --panel2:#191c22; --line:#2a2e37;
  --ink:#f1eee7; --sub:#a7a399; --muted:#706d65;
  --accent:#2e8f7c; --accent2:#6fc7b4; --ok:#7cc6a1; --warn:#e2b45f; --purple:#c9a7ff;
}
*{box-sizing:border-box}
body{margin:0;background:radial-gradient(1200px 600px at 75% -10%,#10231e 0,var(--bg) 55%);color:var(--ink);font:16px/1.75 system-ui,"Microsoft YaHei","PingFang SC",sans-serif}
a{color:var(--accent2);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:1180px;margin:0 auto;padding:46px 22px 70px}
.eyebrow{font-size:12px;letter-spacing:.18em;color:var(--accent2);text-transform:uppercase}
h1{font-size:clamp(28px,4.2vw,48px);line-height:1.18;margin:14px 0 10px;font-weight:650;letter-spacing:-.02em}
.lead{color:var(--sub);max-width:900px;margin:0 0 22px;font-size:17px}
.badges{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 30px}
.badge{font-size:12px;color:var(--sub);border:1px solid var(--line);background:#111318;border-radius:999px;padding:4px 11px}
.badge.ok{color:var(--ok);border-color:#2e5544}
.badge.warm{color:var(--warn);border-color:#5a4522}
.badge.purple{color:var(--purple);border-color:#4a3a66}
.seg{margin-top:44px;padding-top:26px;border-top:1px solid var(--line)}
.seg-head{display:flex;justify-content:space-between;gap:16px;align-items:baseline;flex-wrap:wrap;margin-bottom:14px}
.seg-head h2{font-size:24px;margin:0;font-weight:640}
.seg-head .code{font-size:13px;color:var(--accent2);letter-spacing:.06em}
.hero{display:grid;grid-template-columns:minmax(0,1.62fr) minmax(300px,.86fr);gap:22px;align-items:start}
.player{border:1px solid var(--line);border-radius:16px;overflow:hidden;background:#000;box-shadow:0 24px 80px rgba(0,0,0,.45)}
video{display:block;width:100%;aspect-ratio:16/9;background:#000}
.player-note{display:flex;justify-content:space-between;gap:12px;padding:10px 14px;color:var(--muted);font-size:12px;background:#0f1115;border-top:1px solid var(--line)}
.side{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:16px;padding:18px 18px 14px}
.side h3{font-size:13px;letter-spacing:.12em;color:var(--accent2);margin:0 0 12px;font-weight:600}
.claim{padding:10px 0;border-top:1px solid var(--line)}
.claim:first-of-type{border-top:0;padding-top:0}
.claim b{display:block;font-size:13.5px;color:var(--ink);margin-bottom:2px}
.claim span{display:block;font-size:12.5px;color:var(--sub);line-height:1.65}
.stats{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin:18px 0 0}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:13px 12px}
.stat .n{font-size:21px;font-weight:650;color:var(--ink);letter-spacing:-.02em}
.stat .l{font-size:11px;color:var(--muted);margin-top:2px}
.frames{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:18px}
.frames figure{margin:0;background:var(--panel);border:1px solid var(--line);border-radius:12px;overflow:hidden}
.frames img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover}
.frames figcaption{padding:8px 10px;color:var(--muted);font-size:11.5px}
.section{margin-top:46px}
.section h2{font-size:20px;margin:0 0 6px;font-weight:620}
.section .hint{color:var(--sub);font-size:13px;margin:0 0 16px}
.notes{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.note{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.note h3{font-size:14px;margin:0 0 8px;color:var(--accent2)}
.note ul{margin:0;padding-left:18px;color:var(--sub);font-size:13px}
.note li{margin:5px 0}
.docs{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
.doc{font-size:12.5px;color:var(--accent2);border:1px solid var(--line);background:#101216;border-radius:999px;padding:7px 14px}
.foot{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:46px;padding-top:18px;border-top:1px solid var(--line);color:var(--muted);font-size:12.5px}
@media (max-width:900px){.hero{grid-template-columns:1fr}.stats{grid-template-columns:repeat(3,1fr)}.frames{grid-template-columns:repeat(2,1fr)}.notes{grid-template-columns:1fr}}
</style>"""

lead = (f"B4 十六段（第 10—12 章：景观设计的表现形式、景观设计的方法与程序、各类型的景观设计案例）走完全线："
        f"topic 定稿 → storyboard（确定性封装）→ TTS → decide → codegen → <b>文字探针硬门禁</b> → render → QA → mux。"
        f"每段 54 句、单层烧入字幕，画布正文收在 y&lt;930 字幕安全区。"
        f"<b>本批是全课收尾批</b>：ls-12-06 以十二笔账与 52 万总账收全书，片尾不点下一段。"
        f"16 段均由 llmapi.pro <b>gpt-6.2-sol 高推理</b>完成 decide/codegen，渲染走 <b>GPU 硬编码 h264_nvenc</b>。"
        f"合计 {total_dur:.2f} s、{total_mb:.1f} MB、{total_tok:,} tokens；"
        f"<b>全课 62/62＝100%</b>（B1 16＋B2 15＋B3 15＋B4 16），无余段。")

page = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>《景观设计基础》视频课件 · B4 十六段（第 10—12 章）· 全课 62/62 收官</title>
{CSS}
</head>
<body>
<div class="wrap">

  <div class="eyebrow">103 · 景观设计基础 · 视频线 · B4 批产交付</div>
  <h1>十六段：图纸、程序与六类场地（全课收官）</h1>
  <p class="lead">{lead}</p>

  <div class="badges">
    <span class="badge ok">B4 十六段 QA 全 PASS</span>
    <span class="badge ok">各 54 条字幕 · 单层烧入</span>
    <span class="badge purple">16 段 sol high（无种子段）</span>
    <span class="badge">{dmin:.1f}—{dmax:.1f} s（均在 280—330）</span>
    <span class="badge ok">GPU NVENC 硬编码 16/16</span>
    <span class="badge">2026-12-18</span>
  </div>

{cards}
  <div class="section">
    <h2>制作口径</h2>
    <div class="notes">
      <div class="note">
        <h3>本批口径</h3>
        <ul>
          <li>模型：llmapi.pro gpt-6.2-sol 高推理（decide／codegen／含门禁重试）</li>
          <li>旁白：人工定稿 topic 54 句（<b>1,460—1,520 字</b>，目标 1,470—1,500；B3 起抬一档），storyboard 确定性封装、0 token</li>
          <li>配音：CosyVoice v2 龙小淳<b>默认语速</b>（rate_base=0；B2 起不再放慢）</li>
          <li>画面：web_2d 浅青灰纸底（#F7F9F8／#FFFFFF／卡面 #EEF4F2），正文最浅 #7A948F，警示红仅“错在哪”侧</li>
          <li>编码：Chrome 抓帧 → <b>h264_nvenc</b>（preset p4 / rc vbr / cq 20 / b:v 0 / yuv420p）；mux 单层烧入 54 条字幕</li>
          <li>复核：<b>渲染前文字探针硬门禁</b>（fillText/strokeText 抓 undefined/NaN）＋bottom-ink y≥930／body-ink／qa blank_frames／qwen3-vl 联系表</li>
        </ul>
      </div>
      <div class="note">
        <h3>收尾状态</h3>
        <ul>
          <li><b>全课 62/62＝100%</b>：B1 16（绪论＋ch1—3）＋B2 15（ch4—6）＋B3 15（ch7—9）＋B4 16（ch10—12）</li>
          <li>本批 16 段实测 <b>297.21—306.72 s</b>（门禁 280—330），字数 1,476—1,499（门禁 1,460—1,520）</li>
          <li>ch10 收 CP6 表达关：四类图／制图规范／草图图解／五张分析图／三图分工；ch11 收程序关：五阶段与五个数／调研四工具／概念句公式／45 天与 55 人日；ch12 收总账关：六类场地／52 万分项／十二笔账</li>
          <li>ls-12-06 为全书最后一段：片尾为全书收口句、不点下一段（门禁按「末段」放行）</li>
        </ul>
      </div>
    </div>
    <div class="docs">
      <a class="doc" href="/lsv4/plan.md">分段方案 v1（62 段）</a>
      <a class="doc" href="/lsv4/ref.md">参考库 v1</a>
      <a class="doc" href="/lsv4/token.md">B4 token 台账</a>
      <a class="doc" href="/lsv4/summary.md">B4 交付摘要</a>
      <a class="doc" href="/lsv4/repairs.md">返工与修复记录</a>
    </div>
  </div>

  <div class="foot">
    <span>103 · 景观设计基础 · B4 十六段 · 2026-12-18 · 全课 62/62</span>
    <span><a href="/">◀ 返回总入口</a> · <a href="/lsv.html">B1 十六段</a> · <a href="/lsv2.html">B2 十五段</a> · <a href="/lsv3.html">B3 十五段</a> · <a href="/inev.html">《室内环境设计初步》B1</a></span>
  </div>

</div>
</body>
</html>
"""

(LS / "_gallery_ls_b4.html").write_text(page, encoding="utf-8")
print("page bytes", len(page.encode("utf-8")), "segs", len(data))
