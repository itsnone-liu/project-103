# -*- coding: utf-8 -*-
"""第四批 gallery 区块（gc-4-03 / 4-04 / 4-05）。18 → 21。"""
from pathlib import Path

P = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\构成\_gallery_gc.html")
html = P.read_text(encoding="utf-8")

B27 = """
  <div class="segmark" id="b27"><span class="no">B2-8 · gc-4-03 · 色彩概念 · 4.3 色彩混合</span><h2>色彩混合：三条路</h2></div>
  <p class="lead" style="margin-bottom:6px">第 4 章 4.3 ｜ 加色、减色、中性混合是三条不同的路：光越叠越亮，颜料越调越暗，点阵并置靠眼睛在远处合并。教材图 4-5 并列三格对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-4-03-poster.jpg" src="/gcv/gc-4-03.mp4"></video>
      <div class="player-note"><span>final_gc-4-03.mp4 · 1080p24 · 17.4 MB</span><span>345.0 s · 52 句 · 1,656 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口</b><span>程野的指尖从第一格划到第三格，头顶弹出一个大问号：同样是"混"，为什么一格变亮、一格变暗、一格要退远才合。</span></div>
      <div class="claim"><b>02/06 · 加色混合</b><span>红、绿、蓝是三种色光，都在发光通道最前端；两两相加得青、品、黄，三色全开会合成白——屏幕与投影走这条路。</span></div>
      <div class="claim"><b>03/06 · 对证位</b><span>教材图 4-5（≈124.6—131.9s，第 20 句）并列三格：加色叠合、减色调和、点阵并置，末格为中性混合，带角标，像素级同图（MAD 1.47 / corr 0.996）。</span></div>
      <div class="claim"><b>04/06 · 减色混合</b><span>青、品、黄是颜料与油墨的三原色，每加一色都吸走一段光，所以越调越暗；印刷的 K 是补黑，不是第四原色。</span></div>
      <div class="claim"><b>05/06 · 中性混合</b><span>点阵并置不靠调匀，靠观看距离；第四个硬特征是"红加绿等于灰黄"，一定要与亮黄、暗灰分清。</span></div>
      <div class="claim"><b>06/06 · 收口与作业</b><span>记住骨架：混合类型、亮度走向、现象实例，三项缺一就容易答偏；作业三上半三件套，先从给任意一对颜色写三路三答攒手感。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">345.0s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,656</div><div class="l">口播字数</div></div>
    <div class="stat"><div class="n">52</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">三条路的账：几原色、几格、几个特征。</p>
    <div class="math">
      <div class="eq hot">加色三原色<b>R／G／B</b></div>
      <div class="eq hot">减色三原色<b>C／M／Y（＋K 补黑）</b></div>
      <div class="eq">教材三格<b>3 格 → 4 种混合</b></div>
      <div class="eq">中性混合硬特征<b>红＋绿＝灰黄</b></div>
      <div class="eq">答题骨架<b>类型／亮度／实例</b></div>
      <div class="eq">下一张<b>数字世界的色彩</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">三格划出问号 → 加色三原色 → 教材图 4-5 对证位 → 减色越调越暗 → 中性混合退远才合 → 作业三三路三答。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-4-03-frame-01.jpg" alt=""><figcaption>01/06 · 三格划过去：一个问号</figcaption></figure>
      <figure><img src="/gcv/gc-4-03-frame-02.jpg" alt=""><figcaption>02/06 · 加色混合：红绿蓝越叠越亮</figcaption></figure>
      <figure><img src="/gcv/gc-4-03-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 4-5 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-4-03-frame-04.jpg" alt=""><figcaption>04/06 · 减色混合：颜料越调越暗</figcaption></figure>
      <figure><img src="/gcv/gc-4-03-frame-05.jpg" alt=""><figcaption>05/06 · 中性混合：退远才合并</figcaption></figure>
      <figure><img src="/gcv/gc-4-03-frame-06.jpg" alt=""><figcaption>06/06 · 作业三：三路三答</figcaption></figure>
    </div>
  </div>
"""

B28 = """
  <div class="segmark" id="b28"><span class="no">B2-9 · gc-4-04 · 色彩概念 · 4.4 数字色彩</span><h2>数字世界的色彩：模型、空间与色域</h2></div>
  <p class="lead" style="margin-bottom:6px">第 4 章 4.4 ｜ 屏幕用 RGB，印刷用 CMYK，中间还要过 Lab 与色域这一关；同一个 #FF5733 在两种媒介里可能不是同一个橙。教材图 4-7 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-4-04-poster.jpg" src="/gcv/gc-4-04.mp4"></video>
      <div class="player-note"><span>final_gc-4-04.mp4 · 1080p24 · 14.5 MB</span><span>324.3 s · 52 句 · 1,607 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口</b><span>郑师傅蹲在右下，指着喷绘布说"这蓝像是布吸了墨"——屏幕上的蓝，印到布上就换了身份。</span></div>
      <div class="claim"><b>02/06 · 两个模型</b><span>RGB 是加色，三通道各自 0—255；CMYK 是减色，每通道 0—100%，印刷靠网点骗眼睛。</span></div>
      <div class="claim"><b>03/06 · 对证位</b><span>教材图 4-7（≈102.7—111.0s，第 21 句）立方点按三轴值点亮，sRGB 与 CMYK 轮廓显现，带角标，像素级同图（MAD 0.88 / corr 0.994）。</span></div>
      <div class="claim"><b>04/06 · 十六进制与色域</b><span>#FF5733 拆成 255／87／51；八十七与五十一写成五七三三，两种读法指的是同一支色。</span></div>
      <div class="claim"><b>05/06 · 错在哪</b><span>艳蓝喷成灰蓝、荧光橙印成土橙：屏幕色不能直接当印刷色，色域外的颜色必须先找到替身。</span></div>
      <div class="claim"><b>06/06 · 收口</b><span>颜色在哪种媒介出生，就用哪种模型裁决——屏宽纸窄，双坐标才敢定稿；下一张进入 gc-4-05 的色立体训练。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">324.3s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,607</div><div class="l">口播字数</div></div>
    <div class="stat"><div class="n">52</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">一支橙色的两种写法，都能暂停复算。</p>
    <div class="math">
      <div class="eq hot">#FF5733<b>255／87／51</b></div>
      <div class="eq hot">CMYK 通道<b>0—100%</b></div>
      <div class="eq">RGB 通道<b>0—255</b></div>
      <div class="eq">十六进制<b>两位一通道</b></div>
      <div class="eq">色域外颜色<b>必须先找替身</b></div>
      <div class="eq">下一张<b>色立体与三件套</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">布吸了墨 → RGB 与 CMYK 两套坐标 → 教材图 4-7 对证位 → 十六进制拆分 → 屏幕色不能当印刷色 → 双坐标定稿。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-4-04-frame-01.jpg" alt=""><figcaption>01/06 · "这蓝像是布吸了墨"</figcaption></figure>
      <figure><img src="/gcv/gc-4-04-frame-02.jpg" alt=""><figcaption>02/06 · RGB 加色 vs CMYK 减色</figcaption></figure>
      <figure><img src="/gcv/gc-4-04-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 4-7 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-4-04-frame-04.jpg" alt=""><figcaption>04/06 · #FF5733 拆成三通道</figcaption></figure>
      <figure><img src="/gcv/gc-4-04-frame-05.jpg" alt=""><figcaption>05/06 · 艳蓝变灰蓝、荧光橙变土橙</figcaption></figure>
      <figure><img src="/gcv/gc-4-04-frame-06.jpg" alt=""><figcaption>06/06 · 屏宽纸窄，双坐标定稿</figcaption></figure>
    </div>
  </div>
"""

B29 = """
  <div class="segmark" id="b29"><span class="no">B2-10 · gc-4-05 · 色彩概念 · 4.5 色立体</span><h2>色立体与三件套训练</h2></div>
  <p class="lead" style="margin-bottom:6px">第 4 章 4.5 ｜ 色立体把色相、明度、艳度装进一个可转的模型；三件套训练（色相环、明度阶、艳度阶）是把模型变成手上的手感。教材图 4-1 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-4-05-poster.jpg" src="/gcv/gc-4-05.mp4"></video>
      <div class="player-note"><span>final_gc-4-05.mp4 · 1080p24 · 13.8 MB</span><span>329.1 s · 52 句 · 1,560 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口</b><span>左边纯灰阶直上直下，右边艳灰阶斜着走——艳度一降，明度也被带走，这就是色立体的第一课。</span></div>
      <div class="claim"><b>02/06 · 三轴</b><span>色相绕圈、明度上下、艳度往外；任何一支色都能报三个坐标，报不全就说不清。</span></div>
      <div class="claim"><b>03/06 · 对证位</b><span>教材图 4-1（≈117.1—123.1s，第 23 句）三桩、三间色、六复色，三十度标注齐全，带角标，像素级同图（MAD 0.94 / corr 0.996）。</span></div>
      <div class="claim"><b>04/06 · 角度口径</b><span>红零度对绿约一百八十度，黄六十度对紫二百四十度，蓝约二百一十度对橙三十度——以教材口径为准。</span></div>
      <div class="claim"><b>05/06 · 训练</b><span>刻度是教学常用值，须核验；五主色细分不是唯一标准，手上要练的是九阶匀得起。</span></div>
      <div class="claim"><b>06/06 · 收口与作业</b><span>作业链落位：作业三上半三件套收官，三块十乘十厘米同裱三十乘四十厘米黑卡；三件调得出、九阶匀得起。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">329.1s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,560</div><div class="l">口播字数</div></div>
    <div class="stat"><div class="n">52</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">三轴、九阶、三十度，都能暂停复算。</p>
    <div class="math">
      <div class="eq hot">色相环<b>红 0°／黄 60°／绿 180°</b></div>
      <div class="eq hot">明度阶<b>9 阶</b></div>
      <div class="eq">三件套尺寸<b>10×10 cm ×3</b></div>
      <div class="eq">裱板<b>30×40 cm 黑卡</b></div>
      <div class="eq">教材标注<b>每 30° 一格</b></div>
      <div class="eq">下一张<b>色彩情感：来源</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">灰阶 vs 艳灰阶 → 三轴坐标 → 教材图 4-1 对证位 → 角度口径 → 九阶匀得起 → 三件套收官。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-4-05-frame-01.jpg" alt=""><figcaption>01/06 · 艳灰阶斜着走</figcaption></figure>
      <figure><img src="/gcv/gc-4-05-frame-02.jpg" alt=""><figcaption>02/06 · 色相／明度／艳度三轴</figcaption></figure>
      <figure><img src="/gcv/gc-4-05-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 4-1 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-4-05-frame-04.jpg" alt=""><figcaption>04/06 · 角度以教材口径为准</figcaption></figure>
      <figure><img src="/gcv/gc-4-05-frame-05.jpg" alt=""><figcaption>05/06 · 刻度是教学常用值</figcaption></figure>
      <figure><img src="/gcv/gc-4-05-frame-06.jpg" alt=""><figcaption>06/06 · 三件套收官：10×10 cm ×3</figcaption></figure>
    </div>
  </div>
"""

ANCHOR = "  <!-- ================= 公共说明 ================= -->"
assert ANCHOR in html and 'id="b27"' not in html
html = html.replace(ANCHOR, B27 + B28 + B29 + "\n" + ANCHOR, 1)

m = html.find('<a href="#b26">')
end = html.find("</a>", m) + 4
add = ('\n    <a href="#b27">▶ B2-8 · gc-4-03《色彩混合：三条路》345.0s</a>'
       '\n    <a href="#b28">▶ B2-9 · gc-4-04《数字世界的色彩》324.3s</a>'
       '\n    <a href="#b29">▶ B2-10 · gc-4-05《色立体与三件套训练》329.1s</a>')
html = html[:end] + add + html[end:]

reps = [
    ('<h1>构成批产：种子 2＋B1 九段＋B2 七段（共 18 部）</h1>',
     '<h1>构成批产：种子 2＋B1 九段＋B2 十段（共 21 部）</h1>'),
    ('本页已收 <b>十八部成片</b>：种子 2＋B1 九段＋B2 七段（gc-3-01…3-05、gc-4-01／4-02），第 4 章起为真色轨。',
     '本页已收 <b>二十一部成片</b>：种子 2＋B1 九段＋B2 十段（gc-3-01…3-05、gc-4-01…4-05），第 4 章起为真色轨。'),
    ('双门禁 PASS ×18', '双门禁 PASS ×21'),
    ('冻结扫描 clean ×18', '冻结扫描 clean ×21'),
]
for a, b in reps:
    assert a in html, a
    html = html.replace(a, b)

P.write_text(html, encoding="utf-8")
print("gallery4 ok:", len(html))