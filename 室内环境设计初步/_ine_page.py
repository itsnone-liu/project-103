# -*- coding: utf-8 -*-
"""_ine_page.py — 组装 B1 审片页 _gallery_ine.html（16 段）。"""
import json
from pathlib import Path

INE = Path(__file__).resolve().parent
cards = (INE / "_ine_b1_cards.html").read_text(encoding="utf-8")
data = json.loads((INE / "_ine_b1_cards.json").read_text(encoding="utf-8"))
total_tok = sum(x["total"] for x in data)
total_mb = sum(x["mb"] for x in data)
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

lead = (f"B1 十六段（绪论＋第 1—3 章）走完全线：storyboard → TTS → decide → codegen → render → QA → mux。"
        f"每段 54 句、单层烧入字幕，画布正文收在 y&lt;930 字幕安全区。除种子 ine-3-02（astra 6.3）外，"
        f"15 段均由 llmapi.pro <b>gpt-6.2-sol 高推理</b>完成 decide/codegen，旁白为人工定稿。"
        f"合计 {total_mb:.1f} MB、{total_tok:,} tokens；4 条线剩余 46 段按 B2/B3/B4 排产。")

page = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>《室内环境设计初步》视频课件 · B1 十六段（绪论＋第 1—3 章）</title>
{CSS}
</head>
<body>
<div class="wrap">

  <div class="eyebrow">103 · 室内环境设计初步 · 视频线 · B1 批产交付</div>
  <h1>十六段：从专业认知到调研与账本</h1>
  <p class="lead">{lead}</p>

  <div class="badges">
    <span class="badge ok">B1 十六段 QA 全 PASS</span>
    <span class="badge ok">各 54 条字幕 · 单层烧入</span>
    <span class="badge purple">15 段 sol high ＋ 种子 astra 6.3</span>
    <span class="badge">{dmin:.1f}—{dmax:.1f} s（均在 290—330）</span>
    <span class="badge warm">B2/B3/B4 46 段待产</span>
    <span class="badge ok">B1 已齐 · 2026-12-16</span>
  </div>

{cards}
  <div class="section">
    <h2>制作口径</h2>
    <div class="notes">
      <div class="note">
        <h3>本批口径</h3>
        <ul>
          <li>模型：llmapi.pro gpt-6.2-sol 高推理（decide／codegen）；种子 ine-3-02 为 astra 6.3</li>
          <li>配音：CosyVoice v2 龙小淳，speech_rate 0.92；narration audit 全 PASS</li>
          <li>画面：web_2d 浅青灰纸底（#F7F9F8／#FFFFFF），正文最浅 #7A948F，警示红仅“错在哪”侧</li>
          <li>字幕：mux 单层烧入 54 条；底部字幕带 y≥930 无画布装饰</li>
          <li>抽帧复核：每段 54 句中点墨量检测＋4 格联系表 qwen3-vl 复核，未发现空白句与文字重叠</li>
        </ul>
      </div>
      <div class="note">
        <h3>待办与已知项</h3>
        <ul>
          <li>读本第 2 章窗高 2000 与第 5／6 章及平面 1500 不一致，读本待改（视频按 1500／2100 口径）</li>
          <li>种子问“312.67 s 语速是否偏慢”、图 3-2／3-6 是否放大到屏宽 55—60%，待用户裁定</li>
          <li>B2（第 4—6 章 15 段）、B3（第 7—9 章 15 段）、B4（第 10—12 章 16 段）待排产</li>
        </ul>
      </div>
    </div>
    <div class="docs">
      <a class="doc" href="/inev/plan.md">分段方案 v1（62 段）</a>
      <a class="doc" href="/inev/ref.md">参考库 v1</a>
      <a class="doc" href="/inev/seed.md">种子 v1 记录</a>
      <a class="doc" href="/inev/storyboard.md">storyboard（种子 54 句）</a>
      <a class="doc" href="/inev/topic.md">topic 稿（种子）</a>
      <a class="doc" href="/inev/sheet.jpg">种子 QA 联系表</a>
    </div>
  </div>

  <div class="foot">
    <span>103 · 室内环境设计初步 · B1 十六段 · 2026-12-16</span>
    <span><a href="/">◀ 返回总入口</a> · <a href="/dexv.html">《设计表达》种子页</a> · <a href="/glv.html">《设计概论》种子页</a></span>
  </div>

</div>
</body>
</html>
"""

(INE / "_gallery_ine.html").write_text(page, encoding="utf-8")
print("page bytes", len(page.encode("utf-8")), "segs", len(data))
