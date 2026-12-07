# -*- coding: utf-8 -*-
"""把 B2 已交付段的 gallery 区块插入 _gallery_gc.html，并更新页头计数。"""
import re
from pathlib import Path

P = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\构成\_gallery_gc.html")
html = P.read_text(encoding="utf-8")

B20 = """
  <div class="segmark" id="b20"><span class="no">B2-1 · gc-3-01 · 平面应用 · 3.1 三核心</span><h2>图形·文字·版式：平面构成的三核心</h2></div>
  <p class="lead" style="margin-bottom:6px">第 3 章 3.1 ｜ 平面广告要在几秒内把信息塞进陌生人的脑子：图形管一眼、文字管确认、版式管顺序；三核心是三个岗位，换媒介就换档位。教材图 3-1 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-3-01-poster.jpg" src="/gcv/gc-3-01.mp4"></video>
      <div class="player-note"><span>final_gc-3-01.mp4 · 1080p24 · 19.9 MB</span><span>348.7 s · 52 句 · 1,721 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口事故</b><span>程野的暗底海报贴在店门，街对面看半分钟，周慧兰只问一句：先看哪里？三十一人路过、七人停看、零人说出"这里可以自习"。</span></div>
      <div class="claim"><b>02/06 · 对证位</b><span>教材图 3-1（≈100.2—105.9s，第 19 句）带角标对证，像素级同图（MAD 0.58 / corr 0.995）。</span></div>
      <div class="claim"><b>03/06 · 三个岗位</b><span>图形管一眼（人脑处理图像快数十倍量级）、文字管确认（这是谁、卖什么、多少钱）、版式管顺序（图形放哪、文字放哪、空白留哪）。</span></div>
      <div class="claim"><b>04/06 · 媒介档位</b><span>同一套三核心换媒介就换档：传单 30—40 cm／9—11 磅，易拉宝 85×200 cm／1—3 m，灯布 3×10 m／10—30 m 每 10 米字高≥10 cm。</span></div>
      <div class="claim"><b>05/06 · 三档坡度</b><span>具象（咖啡杯就是咖啡杯）／半具象（一根拉花弧线代表整杯）／抽象（发射网格造"开业"的势），抽象最容易抢戏。</span></div>
      <div class="claim"><b>06/06 · 收口与作业</b><span>自查三行：图形一眼可辨且只有一套秩序，文字三档且行动字进前二，版式骨格落在栏格、边距、基线；作业二第③步给三核心分岗。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">348.7s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,721</div><div class="l">口播字数（超上限 11.0% 记档）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">三核心的账都能暂停复算：三个岗位、三档字号、四种媒介的观看距离。</p>
    <div class="math">
      <div class="eq hot">三核心<b>＝ 3 个岗位</b></div>
      <div class="eq hot">图像处理<b>快数十倍量级</b></div>
      <div class="eq">行距<b>1.5 倍</b></div>
      <div class="eq">字号三档<b>每档差一档半</b></div>
      <div class="eq">易拉宝<b>85 × 200 cm</b></div>
      <div class="eq">下一张<b>四类现场</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">事故现场 → 三核心分岗 → 教材图 3-1 对证位 → 版式骨架自查 → 行动字提档 → 收口与作业。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-3-01-frame-01.jpg" alt=""><figcaption>01/06 · 事故现场：角落两行小字各自为政</figcaption></figure>
      <figure><img src="/gcv/gc-3-01-frame-02.jpg" alt=""><figcaption>02/06 · 三核心：缺一段，信息就到不了</figcaption></figure>
      <figure><img src="/gcv/gc-3-01-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 3-1 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-3-01-frame-04.jpg" alt=""><figcaption>04/06 · 版式骨架：栏格、边距、基线＋自查三行</figcaption></figure>
      <figure><img src="/gcv/gc-3-01-frame-05.jpg" alt=""><figcaption>05/06 · "第二杯半价"提到第二档</figcaption></figure>
      <figure><img src="/gcv/gc-3-01-frame-06.jpg" alt=""><figcaption>06/06 · 收口判据＋作业二第③步</figcaption></figure>
    </div>
  </div>
"""

B21 = """
  <div class="segmark" id="b21"><span class="no">B2-2 · gc-3-02 · 平面应用 · 3.2 四类现场</span><h2>四类现场：广告、识别、包装、网页</h2></div>
  <p class="lead" style="margin-bottom:6px">第 3 章 3.2 ｜ 同一套构成，换四个现场不散架：广告喊一嗓子、标志反复被认、包装在货架上被看、网页压在屏幕上还要滚动。教材图 3-2 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-3-02-poster.jpg" src="/gcv/gc-3-02.mp4"></video>
      <div class="player-note"><span>final_gc-3-02.mp4 · 1080p24 · 18.4 MB</span><span>307.8 s · 51 句 · 1,486 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口</b><span>海报撤了店还要开：四件东西摆回柜台，程野问"这四个，不是同一个东西吗？"——答案是同一副面孔换四个现场。</span></div>
      <div class="claim"><b>02/06 · 对证位</b><span>教材图 3-2（≈93.7—111.2s，第 19 句）带角标对证，像素级同图（MAD 3.16）。</span></div>
      <div class="claim"><b>03/06 · 广告与识别</b><span>广告几秒一句话、靠一次冲击；识别要把标志缩到 8 毫米仍认得、黑白传真不失身份，放到 1.2 米也不散。</span></div>
      <div class="claim"><b>04/06 · 包装三段式</b><span>20%／50%／30%（二加五加三十成）：品牌带、主视面、说明带各占一段；六个口味六种底色，靠骨格把人认住。</span></div>
      <div class="claim"><b>05/06 · 网页</b><span>屏幕和滚动是两个新变量：桌面十二栏合并成手机两栏，四栏并单栏，首屏一个判断、一屏一事。</span></div>
      <div class="claim"><b>06/06 · 收口与作业</b><span>选择账：记住一个形选识别，反复看见选包装，滚下去选网页，几秒一句话选广告；作业二第①步就是把这套网格参数抄给四个现场。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">307.8s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">51</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,486</div><div class="l">口播字数（1,450—1,550 内）</div></div>
    <div class="stat"><div class="n">51</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">四类现场的账：同一副面孔的两头尺寸、包装三段、栏格合并。</p>
    <div class="math">
      <div class="eq hot">标志<b>8 mm → 1.2 m</b></div>
      <div class="eq hot">包装三段<b>20 + 50 + 30 ＝ 100%</b></div>
      <div class="eq">桌面 12 栏<b>→ 手机 2 栏</b></div>
      <div class="eq">点单页<b>4 栏 → 1 栏</b></div>
      <div class="eq">六口味<b>六种底色</b></div>
      <div class="eq">下一张<b>四杠杆</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">四件东西摆回柜台 → 一副面孔 → 教材图 3-2 对证位 → 识别账 → 挂耳侧面纹样 → 边界与收口。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-3-02-frame-01.jpg" alt=""><figcaption>01/06 · 四件东西摆回柜台</figcaption></figure>
      <figure><img src="/gcv/gc-3-02-frame-02.jpg" alt=""><figcaption>02/06 · 一套店招/名片/包装/招牌共用一副面孔</figcaption></figure>
      <figure><img src="/gcv/gc-3-02-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 3-2 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-3-02-frame-04.jpg" alt=""><figcaption>04/06 · 识别账：八毫米到一米二</figcaption></figure>
      <figure><img src="/gcv/gc-3-02-frame-05.jpg" alt=""><figcaption>05/06 · 六包挂耳，侧面纹样连成一条</figcaption></figure>
      <figure><img src="/gcv/gc-3-02-frame-06.jpg" alt=""><figcaption>06/06 · 边界卡与收口</figcaption></figure>
    </div>
  </div>
"""

ANCHOR = "  <!-- ================= 公共说明 ================= -->"
assert ANCHOR in html
assert 'id="b20"' not in html
html = html.replace(ANCHOR, B20 + B21 + "\n" + ANCHOR, 1)

# navpills：在 b19 锚点后追加
m = re.search(r'(\s*<a href="#b19">[^\n]*</a>)', html)
assert m
add = ('\n    <a href="#b20">▶ B2-1 · gc-3-01《图形·文字·版式：三核心》348.7s</a>'
       '\n    <a href="#b21">▶ B2-2 · gc-3-02《四类现场：广告、识别、包装、网页》307.8s</a>')
html = html[:m.end(1)] + add + html[m.end(1):]

# 页头计数
reps = [
    ('种子＋B1 前二审片页', '种子＋B1＋B2 批产审片页'),
    ('<h1>种子 1＋2＋B1 前二：两条视觉轨样张＋opus 批产首批</h1>',
     '<h1>构成批产：种子 2＋B1 九段＋B2 二段（共 13 部）</h1>'),
    ('本页已收 <b>十一部成片</b>：种子 2＋B1 九段。',
     '本页已收 <b>十三部成片</b>：种子 2＋B1 九段＋B2 二段（gc-3-01、gc-3-02）。'),
    ('双门禁 PASS ×11', '双门禁 PASS ×13'),
    ('冻结扫描 clean ×11', '冻结扫描 clean ×13'),
]
for a, b in reps:
    assert a in html, a
    html = html.replace(a, b)

badge_old = '    <span class="badge ok">B1 九段出齐（gc-00、gc-1-01..1-04、gc-2-01..2-04）</span>'
assert badge_old in html
badge_new = (badge_old +
             '\n    <span class="badge ok">B2 开批：gc-3-01／3-02 交付（灰阶轨，教材图 3-1／3-2 像素对证）</span>')
html = html.replace(badge_old, badge_new)

P.write_text(html, encoding="utf-8")
print("gallery updated:", len(html), "bytes")