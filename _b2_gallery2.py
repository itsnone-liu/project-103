# -*- coding: utf-8 -*-
"""第二批 gallery 区块（gc-3-03 / 3-04 / 4-01）插入与计数更新。"""
from pathlib import Path

P = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\构成\_gallery_gc.html")
html = P.read_text(encoding="utf-8")

B22 = """
  <div class="segmark" id="b22"><span class="no">B2-3 · gc-3-03 · 平面应用 · 3.3 四杠杆</span><h2>四杠杆：形态、结构、位置、方向</h2></div>
  <p class="lead" style="margin-bottom:6px">第 3 章 3.3 ｜ 同一枚价签、同一张海报，只扳动形态／结构／位置／方向四根杆，读者反应就换一套；十三档不是口诀，是四条可复算的刻度。教材图 3-4 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-3-03-poster.jpg" src="/gcv/gc-3-03.mp4"></video>
      <div class="player-note"><span>final_gc-3-03.mp4 · 1080p24 · 13.2 MB</span><span>309.4 s · 51 句 · 1,501 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口四张卡</b><span>高老师不评好坏，只把四张批注卡依次贴上：同一枚价签放主图右下顺理成章，放页面左上喧宾夺主，塞进翻页中缝就会失踪。</span></div>
      <div class="claim"><b>02/06 · 对证位</b><span>教材图 3-4（≈89.5—94.9s，第 18 句）四格对四杠杆，带角标，像素级同图（MAD 1.06 / corr 0.974）。</span></div>
      <div class="claim"><b>03/06 · 形态</b><span>圆、方、角、条改的是形状；第一版只扳形态，把标题换成粗黑体反白块，信息的重量像翻了一倍。</span></div>
      <div class="claim"><b>04/06 · 结构与位置</b><span>结构重排关系（主次、分组、对齐），形状不动也能换性格；位置挪坐标，同一元素放哪决定它被不被看见。</span></div>
      <div class="claim"><b>05/06 · 方向</b><span>旋转与指向改变"视线先往哪走"；四根杆不是四选一，而是一起调，调哪根先看要解决什么病。</span></div>
      <div class="claim"><b>06/06 · 收口与作业</b><span>作业二第四步：四杠杆自检四问。边界：十三档为按 3.3 文本与图 3-4 点数的本节口径，实际传递须读测核验。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">309.4s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">51</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,501</div><div class="l">口播字数（超上限 3.5% 记档）</div></div>
    <div class="stat"><div class="n">51</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">四杠杆的账：四根杆、十三档、三个位置。</p>
    <div class="math">
      <div class="eq hot">四杠杆<b>＝ 4 根杆</b></div>
      <div class="eq hot">档位表<b>13 档（本节口径）</b></div>
      <div class="eq">形态四样<b>圆／方／角／条</b></div>
      <div class="eq">价签位置<b>3 个（右下／左上／中缝）</b></div>
      <div class="eq">堆间走道<b>10 mm</b></div>
      <div class="eq">下一张<b>视觉流程</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">四张批注卡 → 价签三个位置 → 教材图 3-4 对证位 → 只扳形态 → 作业二第四步 → 收口与边界。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-3-03-frame-01.jpg" alt=""><figcaption>01/06 · 四张批注卡依次贴上</figcaption></figure>
      <figure><img src="/gcv/gc-3-03-frame-02.jpg" alt=""><figcaption>02/06 · 同一枚价签的三个位置</figcaption></figure>
      <figure><img src="/gcv/gc-3-03-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 3-4 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-3-03-frame-04.jpg" alt=""><figcaption>04/06 · 只扳形态：粗黑体反白块</figcaption></figure>
      <figure><img src="/gcv/gc-3-03-frame-05.jpg" alt=""><figcaption>05/06 · 作业二第四步：四杠杆自检</figcaption></figure>
      <figure><img src="/gcv/gc-3-03-frame-06.jpg" alt=""><figcaption>06/06 · 收口：下一张视觉流程</figcaption></figure>
    </div>
  </div>
"""

B23 = """
  <div class="segmark" id="b23"><span class="no">B2-4 · gc-3-04 · 平面应用 · 3.4 视觉流程</span><h2>视觉流程：给眼睛修一条路</h2></div>
  <p class="lead" style="margin-bottom:6px">第 3 章 3.4 ｜ 读者不按你的顺序看，是按画面的重量走；五站路线（入口—引导—聚焦—过渡—落点）把眼睛领到该停的地方。教材图 3-3 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-3-04-poster.jpg" src="/gcv/gc-3-04.mp4"></video>
      <div class="player-note"><span>final_gc-3-04.mp4 · 1080p24 · 15.4 MB</span><span>306.1 s · 52 句 · 1,503 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口</b><span>他先看见店名，停两秒又跳到金色大字，却认不出那是店名还是广告语——起点由画面上最重的要素决定，不由你排的顺序决定。</span></div>
      <div class="claim"><b>02/06 · 对证位</b><span>教材图 3-3（≈96.6—102.85s，第 21 句）五站路线示意，带角标，像素级同图（MAD 1.30 / corr 0.942）；图为 B 类路线示意，非实测眼动图。</span></div>
      <div class="claim"><b>03/06 · 四种基本型</b><span>单线型庄重、简单、保险，公文与严肃场合默认用它；其余三型按场景选，没有哪型更高级。</span></div>
      <div class="claim"><b>04/06 · 分层</b><span>信息多的版面不是硬塞，而是分层：主线先走，次级信息跟在所属对象身边，站与站之间靠"势"继续向前。</span></div>
      <div class="claim"><b>05/06 · 预设路线</b><span>路线要在排版之前定，不是事后解释；预设失败，读者就自己发明一条，然后放弃。</span></div>
      <div class="claim"><b>06/06 · 收口与作业</b><span>改版不加图，只分三堆、堆间留 10 mm 白走道；作业二第②步：写下五站顺序与落位。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">306.1s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,503</div><div class="l">口播字数（1,450—1,550 内）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">流程的账：五站、四型、三堆。</p>
    <div class="math">
      <div class="eq hot">五站<b>入口→引导→聚焦→过渡→落点</b></div>
      <div class="eq hot">基本型<b>4 种</b></div>
      <div class="eq">改版分堆<b>3 堆</b></div>
      <div class="eq">堆间走道<b>10 mm</b></div>
      <div class="eq">停留判定<b>2 秒仍找不到落点＝失败</b></div>
      <div class="eq">下一张<b>三块自留地</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">金色大字抢跑 → 第一站由最重要素决定 → 教材图 3-3 对证位 → 分层 → 三堆＋10 mm 走道 → 收口与作业。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-3-04-frame-01.jpg" alt=""><figcaption>01/06 · 金色大字抢跑，认不出店名</figcaption></figure>
      <figure><img src="/gcv/gc-3-04-frame-02.jpg" alt=""><figcaption>02/06 · 第一站由最重要素决定</figcaption></figure>
      <figure><img src="/gcv/gc-3-04-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 3-3 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-3-04-frame-04.jpg" alt=""><figcaption>04/06 · 分层：主线与次级同行</figcaption></figure>
      <figure><img src="/gcv/gc-3-04-frame-05.jpg" alt=""><figcaption>05/06 · 三堆＋10 mm 白走道</figcaption></figure>
      <figure><img src="/gcv/gc-3-04-frame-06.jpg" alt=""><figcaption>06/06 · 收口：作业二第②步</figcaption></figure>
    </div>
  </div>
"""

B24 = """
  <div class="segmark" id="b24"><span class="no">B2-5 · gc-4-01 · 色彩概念 · 4.1 三个坐标</span><h2>颜色到底是什么：三个坐标</h2></div>
  <p class="lead" style="margin-bottom:6px">第 4 章 4.1 ｜ 颜色不是形容词，是坐标：色相（环上位置）、明度（近黑到近白的梯子）、纯度（离灰多远）。真色轨由此开篇，教材图 4-2 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-4-01-poster.jpg" src="/gcv/gc-4-01.mp4"></video>
      <div class="player-note"><span>final_gc-4-01.mp4 · 1080p24 · 22.6 MB</span><span>355.2 s · 52 句 · 1,749 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口</b><span>十分钟里"高级、闷、鲜、飘"四个形容词轮番出现，色卡翻来翻去仍定不下来——形容词找不到颜色，坐标能。</span></div>
      <div class="claim"><b>02/06 · 对证位</b><span>教材图 4-2（≈153.3—162.2s，第 23 句）竖轴管明度、半径管纯度、环上一圈是色相，带角标，像素级同图（MAD 0.96 / corr 0.989）。</span></div>
      <div class="claim"><b>03/06 · 光与物</b><span>物体只决定吸收哪些波长、反射哪些波长；光进入眼睛，颜色才在这里发生——所以同一块布在两种灯下是两个色。</span></div>
      <div class="claim"><b>04/06 · 色相环</b><span>12 格 × 30° ＝ 360°，互补色正对 180°；具体互补对的红位各体系略有出入，须按指定教材核验。</span></div>
      <div class="claim"><b>05/06 · 明度</b><span>三坐标里最像骨架的一根：从近黑到近白的九级梯子；黑白照片抹掉颜色，明度阶仍然留下。</span></div>
      <div class="claim"><b>06/06 · 收口与作业</b><span>提亮时动哪根轴：往鲜红里加白是降纯度，不是提明度；作业二第①步把三坐标写进色卡。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">355.2s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,749</div><div class="l">口播字数（超上限 12.9% 记档）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">三坐标的账：环上一格多少度、明度几级、互补差多少。</p>
    <div class="math">
      <div class="eq hot">三坐标<b>色相／明度／纯度</b></div>
      <div class="eq hot">12 格 × 30°<b>＝ 360°</b></div>
      <div class="eq">互补<b>正对 180°</b></div>
      <div class="eq">明度梯<b>9 级</b></div>
      <div class="eq">1 级<b>＝ 近黑</b></div>
      <div class="eq">下一张<b>四套系统</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">四个形容词定不下来 → 光进眼睛颜色才发生 → 教材图 4-2 对证位 → 明度骨架 → 提亮动哪根轴 → 坐标写进色卡。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-4-01-frame-01.jpg" alt=""><figcaption>01/06 · 高级、闷、鲜、飘：四个形容词</figcaption></figure>
      <figure><img src="/gcv/gc-4-01-frame-02.jpg" alt=""><figcaption>02/06 · 光进入眼睛，颜色才发生</figcaption></figure>
      <figure><img src="/gcv/gc-4-01-frame-03.jpg" alt=""><figcaption>03/06 · 12 格色相环｜互补正对 180°</figcaption></figure>
      <figure><img src="/gcv/gc-4-01-frame-04.jpg" alt=""><figcaption>04/06 · 明度：三坐标里最像骨架的轴</figcaption></figure>
      <figure><img src="/gcv/gc-4-01-frame-05.jpg" alt=""><figcaption>05/06 · 提亮动哪根轴</figcaption></figure>
      <figure><img src="/gcv/gc-4-01-frame-06.jpg" alt=""><figcaption>06/06 · 坐标写进色卡</figcaption></figure>
    </div>
  </div>
"""

ANCHOR = "  <!-- ================= 公共说明 ================= -->"
assert ANCHOR in html and 'id="b22"' not in html
html = html.replace(ANCHOR, B22 + B23 + B24 + "\n" + ANCHOR, 1)

m = html.find('<a href="#b21">')
end = html.find("</a>", m) + 4
add = ('\n    <a href="#b22">▶ B2-3 · gc-3-03《四杠杆：形态、结构、位置、方向》309.4s</a>'
       '\n    <a href="#b23">▶ B2-4 · gc-3-04《视觉流程：给眼睛修一条路》306.1s</a>'
       '\n    <a href="#b24">▶ B2-5 · gc-4-01《颜色到底是什么：三个坐标》355.2s</a>')
html = html[:end] + add + html[end:]

reps = [
    ('<h1>构成批产：种子 2＋B1 九段＋B2 二段（共 13 部）</h1>',
     '<h1>构成批产：种子 2＋B1 九段＋B2 五段（共 16 部）</h1>'),
    ('本页已收 <b>十三部成片</b>：种子 2＋B1 九段＋B2 二段（gc-3-01、gc-3-02）。',
     '本页已收 <b>十六部成片</b>：种子 2＋B1 九段＋B2 五段（gc-3-01…3-04、gc-4-01），第 4 章起为真色轨。'),
    ('双门禁 PASS ×13', '双门禁 PASS ×16'),
    ('冻结扫描 clean ×13', '冻结扫描 clean ×16'),
]
for a, b in reps:
    assert a in html, a
    html = html.replace(a, b)

old_badge = '    <span class="badge ok">B2 开批：gc-3-01／3-02 交付（灰阶轨，教材图 3-1／3-2 像素对证）</span>'
assert old_badge in html
html = html.replace(old_badge, '    <span class="badge ok">B2 五段：gc-3-01…3-04（灰阶轨）＋gc-4-01（真色轨首段），教材图 3-1／3-2／3-4／3-3／4-2 像素对证</span>')

P.write_text(html, encoding="utf-8")
print("gallery2 ok:", len(html))