# -*- coding: utf-8 -*-
"""画廊：把种子 2（gc-6-03）条目换为 B3 重制版（1,451 字，角标移至卡片右上外侧）。"""
import io
import os

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
P = os.path.join(BASE, "构成", "_gallery_gc.html")
mp4 = os.path.join(BASE, "runs", "gc-6-03", "out", "final_gc-6-03.mp4")
mb = os.path.getsize(mp4) / 1024 / 1024

h = io.open(P, encoding="utf-8").read()

NEW = """  <div class="segmark" id="seed2"><span class="no">B3-03 · gc-6-03 · 色彩对比 · 6.2 六对比（下）｜种子 2 重制</span><h2>色量平衡账：黄九紫三（B3 重制）</h2></div>
  <p class="lead" style="margin-bottom:6px">第 6 章 6.2/6.3 ｜ 黄压不住紫，靠面积找平——歌德光亮数三笔账：黄 9 紫 3、红 6 蓝 4、橙 8 蓝 4，每笔都从光亮数走到面积份，可暂停复算。教材图 6-4 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-6-03-poster.jpg" src="/gcv/gc-6-03.mp4"></video>
      <div class="player-note"><span>final_gc-6-03.mp4 · 1080p24 · {mb:.1f} MB</span><span>298.6 s · 54 句 · 1,451 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 红绿门头事故</b><span>青禾巷红绿招牌开场：高纯互补、面积 1:1 相接，盯久了字边在闪——真色轨的第一现场。</span></div>
      <div class="claim"><b>02/06 · 后三根尺</b><span>冷暖管远近、面积管主次、补色管响不响；暖色前进冷色后退，光学成像点只是教学口径。</span></div>
      <div class="claim"><b>03/06 · 雷区与对证位</b><span>高纯互补 1:1 直接相接引发边缘震颤；三招修正降纯、破坏 1:1、加间隔线。<b>教材图 6-4</b> 带角标对证第一笔（≈202.1—208.7s，第 38 句；MAD 1.11 / corr 0.996）。</span></div>
      <div class="claim"><b>04/06 · 三笔账走账</b><span>黄 9 紫 3 → 9:3＝3:1 → 面积 1:3；红 6 蓝 4 → 2:3（红 40% 蓝 60%）；橙 8 蓝 4 → 1:2；错版只改面积，黄会压死紫。</span></div>
      <div class="claim"><b>05/06 · 青禾巷落地</b><span>门头字约两成五（读数误差半档）；孟塞尔工程化 A×V＝B×V′，公式须核验，与歌德账同源。</span></div>
      <div class="claim"><b>06/06 · 收口三道边界</b><span>平衡是默认档、张力是主动档；歌德数是教学基准／孟塞尔公式须核验／红绿门头是教学假设。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">298.6s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">54</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,451</div><div class="l">口播字数（非空白）</div></div>
    <div class="stat"><div class="n">54</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">blank_frames</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <p class="hint">种子 2 原版（M4 路线，359.21s／1,733 字／角标压在字幕带）存档于网盘 <b>种子2/</b>；本段为 opus 重制版，字数压到 1,451，角标移到卡片右上外侧。</p>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">三笔账在片中每一步都可暂停复算。</p>
    <div class="math">
      <div class="eq hot">第一笔<b>9:3=3:1→1:3</b></div>
      <div class="eq">第二笔<b>6:4=3:2→2:3</b></div>
      <div class="eq">第三笔<b>8:4=2:1→1:2</b></div>
      <div class="eq">平衡验算<b>6×2=4×3</b></div>
      <div class="eq">门头字<b>约两成五</b></div>
      <div class="eq">工程式<b>A×V=B×V′</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">门头事故 → 后三根尺与面积 → 雷区与对证位 → 三笔账 → 青禾巷落地 → 收口三边界。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-6-03-frame-01.jpg" alt=""><figcaption>01/06 · 红绿门头事故</figcaption></figure>
      <figure><img src="/gcv/gc-6-03-frame-02.jpg" alt=""><figcaption>02/06 · 后三根尺与面积对比</figcaption></figure>
      <figure><img src="/gcv/gc-6-03-frame-03.jpg" alt=""><figcaption>03/06 · 面积份与主次</figcaption></figure>
      <figure><img src="/gcv/gc-6-03-frame-04.jpg" alt=""><figcaption>04/06 · 教材图 6-4 对证位</figcaption></figure>
      <figure><img src="/gcv/gc-6-03-frame-05.jpg" alt=""><figcaption>05/06 · 三笔账走账</figcaption></figure>
      <figure><img src="/gcv/gc-6-03-frame-06.jpg" alt=""><figcaption>06/06 · 收口三道边界</figcaption></figure>
    </div>
  </div>

""".replace("{mb:.1f}", "%.1f" % mb)

start = h.index('  <div class="segmark" id="seed2"')
end = h.index('  <!-- ================= B1-1 gc-00')
h = h[:start] + NEW + h[end:]

old_nav = '<a href="#seed2">▶ 种子 2 · gc-6-03《色量平衡账：黄九紫三》359.21s</a>'
new_nav = '<a href="#seed2">▶ B3-03 重制 · gc-6-03《色量平衡账：黄九紫三》298.6s</a>'
assert h.count(old_nav) == 1
h = h.replace(old_nav, new_nav)

h = h.replace('B3 十四段（共 40 部）', 'B3 十五段（共 40 部）')
h = h.replace('B3 十四段出齐（gc-6-01…6-05', 'B3 十五段出齐（gc-6-01…6-05')
h = h.replace('B2/×15 + B3/×14', 'B2/×15 + B3/×15')

io.open(P, "w", encoding="utf-8").write(h)
print("seed2 block replaced; mb=%.1f" % mb, "segmarks", h.count('class="segmark"'))