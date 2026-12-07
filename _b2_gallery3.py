# -*- coding: utf-8 -*-
"""第三批 gallery 区块（gc-3-05 / 4-02）。"""
from pathlib import Path

P = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\构成\_gallery_gc.html")
html = P.read_text(encoding="utf-8")

B25 = """
  <div class="segmark" id="b25"><span class="no">B2-6 · gc-3-05 · 平面应用 · 3.5 三块自留地</span><h2>三块自留地＋输出四笔账</h2></div>
  <p class="lead" style="margin-bottom:6px">第 3 章 3.5 ｜ 平面构成的活要交给四类现场，但有三块地必须自己留：网格、层级、出血；交付前再算四笔账（面积、字号、分辨率、色彩模式）。教材图 3-5 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-3-05-poster.jpg" src="/gcv/gc-3-05.mp4"></video>
      <div class="player-note"><span>final_gc-3-05.mp4 · 1080p24 · 13.4 MB</span><span>340.9 s · 52 句 · 1,670 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口</b><span>退到三米，标题糊成一条灰带，重点没有出现——问题不在字体，在版面没给眼睛留台阶。</span></div>
      <div class="claim"><b>02/06 · 对证位</b><span>教材图 3-5（≈89.0—94.2s，第 20 句）十二栏网格与图文面积账，带角标，像素级同图（MAD 1.22 / corr 0.988）。</span></div>
      <div class="claim"><b>03/06 · 网格自留地</b><span>主图跨八栏＝8×13＋7×2＝118 mm；标题区 178×34；优惠块跨四栏＝58 mm；四笔面积逐块算，合计 25,302 mm²。</span></div>
      <div class="claim"><b>04/06 · 层级与出血</b><span>层级＝谁先被看见；出血 3 mm 是印厂的保险，屏幕稿也要留，导出前统一查。</span></div>
      <div class="claim"><b>05/06 · 输出四笔账</b><span>面积账 25,302／45,390＝56%，留白 44%；屏幕 72—96 dpi 只需 595×842 px，印刷 300 dpi 要 2480×3508 px。</span></div>
      <div class="claim"><b>06/06 · 收口与作业</b><span>作业二收官：A4 竖版青禾巷开业展板，按立骨格、五站、三核心、四杠杆、灰度、带出血导出，交打印稿＋半页流程说明卡。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">340.9s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,670</div><div class="l">口播字数（超上限 7.7% 记档）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">四笔账都能暂停复算：栏宽、面积、占比、分辨率。</p>
    <div class="math">
      <div class="eq hot">主图八栏<b>8×13＋7×2 ＝ 118 mm</b></div>
      <div class="eq hot">四笔合计<b>25,302 mm²</b></div>
      <div class="eq">版心<b>178×255 ＝ 45,390 mm²</b></div>
      <div class="eq">留白<b>44%</b></div>
      <div class="eq">屏幕稿<b>595×842 px</b></div>
      <div class="eq">下一张<b>环艺平面现场</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">三米外糊成灰带 → 一句值十倍的文案 → 教材图 3-5 对证位 → 牌挂决策点 → 屏幕/印刷分辨率 → 作业二收官。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-3-05-frame-01.jpg" alt=""><figcaption>01/06 · 退到三米：标题糊成灰带</figcaption></figure>
      <figure><img src="/gcv/gc-3-05-frame-02.jpg" alt=""><figcaption>02/06 · "用弧墙化解过厅"值十倍版面</figcaption></figure>
      <figure><img src="/gcv/gc-3-05-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 3-5 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-3-05-frame-04.jpg" alt=""><figcaption>04/06 · 牌挂在决策点，不在走廊中段</figcaption></figure>
      <figure><img src="/gcv/gc-3-05-frame-05.jpg" alt=""><figcaption>05/06 · 屏幕 72—96 dpi 只需 595×842 px</figcaption></figure>
      <figure><img src="/gcv/gc-3-05-frame-06.jpg" alt=""><figcaption>06/06 · 作业二收官：A4 竖版展板</figcaption></figure>
    </div>
  </div>
"""

B26 = """
  <div class="segmark" id="b26"><span class="no">B2-7 · gc-4-02 · 色彩概念 · 4.2 四套系统</span><h2>四套系统：蒙塞尔、奥斯特瓦尔德、NCS、PCCS</h2></div>
  <p class="lead" style="margin-bottom:6px">第 4 章 4.2 ｜ 四套色彩系统各说各的话：蒙塞尔管标号、奥斯特瓦尔德管调和、NCS 管相似度、PCCS 管色调；选一套报坐标，别拿别套的标准评自己的作业。教材图 4-6 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-4-02-poster.jpg" src="/gcv/gc-4-02.mp4"></video>
      <div class="player-note"><span>final_gc-4-02.mp4 · 1080p24 · 15.7 MB</span><span>336.9 s · 51 句 · 1,684 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口</b><span>两张画摆一起：一张把麦田画成金光，一张只留金黄底、橙色圆、两座绿山和一条浅绿带——同一片田，两种立场。</span></div>
      <div class="claim"><b>02/06 · 对证位</b><span>教材图 4-6（≈150.7—156.3s，第 26 句）四格对四立场：光变、平涂、情绪浓色、无物纯色块，带角标，像素级同图（MAD 1.75 / corr 0.993）。</span></div>
      <div class="claim"><b>03/06 · 蒙塞尔与奥斯特瓦尔德</b><span>蒙塞尔把色相分五主色再细分，明度排 0—10 共 11 阶；奥斯特瓦尔德用黑白含量讲调和，适合做配色表。</span></div>
      <div class="claim"><b>04/06 · NCS 与 PCCS</b><span>NCS 说"像多少黑、多少白、多少彩"，PCCS 用色调（pale／vivid／dark）管气质；两套都不是唯一真理。</span></div>
      <div class="claim"><b>05/06 · 归纳提炼</b><span>实景写生几十上百个微差，要过一座归纳的桥才变成少数色块；方案图只留三到五块真色，交代墙地顶家具并彼此呼应。</span></div>
      <div class="claim"><b>06/06 · 收口与作业</b><span>动手前先报立场：用哪套系统、为什么；作业三上半的三件套站在抽象系统里，别混着评。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">336.9s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">51</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,684</div><div class="l">口播字数（超上限 8.6% 记档）</div></div>
    <div class="stat"><div class="n">51</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">四套系统的账：几阶、几格、留几块。</p>
    <div class="math">
      <div class="eq hot">蒙塞尔明度<b>0—10 共 11 阶</b></div>
      <div class="eq hot">四套系统<b>4 套</b></div>
      <div class="eq">方案图真色<b>3—5 块</b></div>
      <div class="eq">对证四格<b>4 立场</b></div>
      <div class="eq">归纳前后<b>上百微差 → 少数色块</b></div>
      <div class="eq">下一张<b>色彩混合三条路</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">两张麦田 → 蒙塞尔五主色 → 教材图 4-6 对证位 → 归纳提炼的桥 → 三到五块真色 → 作业三报立场。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-4-02-frame-01.jpg" alt=""><figcaption>01/06 · 两张麦田：金光 vs 四块纯色</figcaption></figure>
      <figure><img src="/gcv/gc-4-02-frame-02.jpg" alt=""><figcaption>02/06 · 蒙塞尔：五主色＋0—10 明度</figcaption></figure>
      <figure><img src="/gcv/gc-4-02-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 4-6 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-4-02-frame-04.jpg" alt=""><figcaption>04/06 · 归纳提炼：上百微差过一座桥</figcaption></figure>
      <figure><img src="/gcv/gc-4-02-frame-05.jpg" alt=""><figcaption>05/06 · 方案图只留三到五块真色</figcaption></figure>
      <figure><img src="/gcv/gc-4-02-frame-06.jpg" alt=""><figcaption>06/06 · 作业三：先报立场</figcaption></figure>
    </div>
  </div>
"""

ANCHOR = "  <!-- ================= 公共说明 ================= -->"
assert ANCHOR in html and 'id="b25"' not in html
html = html.replace(ANCHOR, B25 + B26 + "\n" + ANCHOR, 1)

m = html.find('<a href="#b24">')
end = html.find("</a>", m) + 4
add = ('\n    <a href="#b25">▶ B2-6 · gc-3-05《三块自留地＋输出四笔账》340.9s</a>'
       '\n    <a href="#b26">▶ B2-7 · gc-4-02《四套系统：蒙塞尔、奥斯特瓦尔德、NCS、PCCS》336.9s</a>')
html = html[:end] + add + html[end:]

reps = [
    ('<h1>构成批产：种子 2＋B1 九段＋B2 五段（共 16 部）</h1>',
     '<h1>构成批产：种子 2＋B1 九段＋B2 七段（共 18 部）</h1>'),
    ('本页已收 <b>十六部成片</b>：种子 2＋B1 九段＋B2 五段（gc-3-01…3-04、gc-4-01），第 4 章起为真色轨。',
     '本页已收 <b>十八部成片</b>：种子 2＋B1 九段＋B2 七段（gc-3-01…3-05、gc-4-01／4-02），第 4 章起为真色轨。'),
    ('双门禁 PASS ×16', '双门禁 PASS ×18'),
    ('冻结扫描 clean ×16', '冻结扫描 clean ×18'),
]
for a, b in reps:
    assert a in html, a
    html = html.replace(a, b)

P.write_text(html, encoding="utf-8")
print("gallery3 ok:", len(html))