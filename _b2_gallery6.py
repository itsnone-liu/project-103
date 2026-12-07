# -*- coding: utf-8 -*-
"""第六批 gallery 区块（gc-5-05）。25 → 26，B2 收官。"""
from pathlib import Path

P = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\构成\_gallery_gc.html")
html = P.read_text(encoding="utf-8")

B34 = """
  <div class="segmark" id="b34"><span class="no">B2-15 · gc-5-05 · 色彩情感 · 5.5 情感的工程化</span><h2>情感的工程化：五个开关一次验收</h2></div>
  <p class="lead" style="margin-bottom:6px">第 5 章 5.5 ｜ 「我觉得舒服」不是一句感受，是五个开关都拨对了的交付结果：先定档、再拨轴、最后量面积。教材图 5-3 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-5-05-poster.jpg" src="/gcv/gc-5-05.mp4"></video>
      <div class="player-note"><span>final_gc-5-05.mp4 · 1080p24 · 14.5 MB</span><span>345.8 s · 52 句 · 1,703 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口</b><span>五位目标顾客各看十秒，每人只说一个感受词、不解释；词收回来，才发现争论的不是颜色，是档位。</span></div>
      <div class="claim"><b>02/06 · 五个开关</b><span>主情绪定档、三坐标各拧对、联想链预设站点、社群清单过、面积与角色配套；总闸没定，后面四问全是空转。</span></div>
      <div class="claim"><b>03/06 · 对证位</b><span>教材图 5-3（≈114.2—121.3s，第 19 句）两块 8×8 厘米方块上下并列，带上浅下深对照，带角标，整幅同图（MAD 0.75 / corr 0.997）。</span></div>
      <div class="claim"><b>04/06 · 明度—重量错觉</b><span>浅灰蓝明度八、深蓝明度三，十个人被问哪块更重，深色多被指认；估重约一到两倍，是课堂快测口径，正式数据须核验。</span></div>
      <div class="claim"><b>05/06 · 剂量与家具账</b><span>点缀色不大于可见面积一成，是任务卡的剂量口径；深柜配浅细腿重量感被抬高，通体深色矮柜最显压地。</span></div>
      <div class="claim"><b>06/06 · 验收单与作业</b><span>错单是五问全空、只凭一句「高级」就送审；最后一行必须写改档理由——改了什么、为什么改，不能只留结果。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">345.8s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,703</div><div class="l">口播字数</div></div>
    <div class="stat"><div class="n">52</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">五问、八乘八、一到两倍、一成，都能暂停复算。</p>
    <div class="math">
      <div class="eq hot">验收五问<b>5 个开关</b></div>
      <div class="eq hot">对证方块<b>8×8 cm ×2</b></div>
      <div class="eq">明度<b>浅 8 ／ 深 3</b></div>
      <div class="eq">估重<b>1—2 倍（课堂快测）</b></div>
      <div class="eq">点缀色上限<b>≤10% 可见面积</b></div>
      <div class="eq">下一张<b>色彩对比</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">五词收回 → 五个开关 → 教材图 5-3 对证位 → 明度—重量错觉 → 剂量与家具账 → 验收单写理由。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-5-05-frame-01.jpg" alt=""><figcaption>01/06 · 五个词，五种档位</figcaption></figure>
      <figure><img src="/gcv/gc-5-05-frame-02.jpg" alt=""><figcaption>02/06 · 五个开关：总闸先定</figcaption></figure>
      <figure><img src="/gcv/gc-5-05-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 5-3 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-5-05-frame-04.jpg" alt=""><figcaption>04/06 · 明度—重量错觉</figcaption></figure>
      <figure><img src="/gcv/gc-5-05-frame-05.jpg" alt=""><figcaption>05/06 · 点缀色剂量：不超过一成</figcaption></figure>
      <figure><img src="/gcv/gc-5-05-frame-06.jpg" alt=""><figcaption>06/06 · 验收单：写下改档理由</figcaption></figure>
    </div>
  </div>
"""

ANCHOR = "  <!-- ================= 公共说明 ================= -->"
assert ANCHOR in html and 'id="b34"' not in html
html = html.replace(ANCHOR, B34 + "\n" + ANCHOR, 1)

m = html.find('<a href="#b33">')
end = html.find("</a>", m) + 4
add = '\n    <a href="#b34">▶ B2-15 · gc-5-05《情感的工程化：五个开关一次验收》345.8s</a>'
html = html[:end] + add + html[end:]

reps = [
    ('<h1>构成批产：种子 2＋B1 九段＋B2 十四段（共 25 部）</h1>',
     '<h1>构成批产：种子 2＋B1 九段＋B2 十五段（共 26 部）</h1>'),
    ('本页已收 <b>二十五部成片</b>：种子 2＋B1 九段＋B2 十四段（gc-3-01…3-05、gc-4-01…4-05、gc-5-01…5-04），第 4 章起为真色轨。',
     '本页已收 <b>二十六部成片</b>：种子 2＋B1 九段＋B2 十五段（gc-3-01…3-05、gc-4-01…4-05、gc-5-01…5-05），第 4 章起为真色轨。'),
    ('双门禁 PASS ×25', '双门禁 PASS ×26'),
    ('冻结扫描 clean ×25', '冻结扫描 clean ×26'),
]
for a, b in reps:
    assert a in html, a
    html = html.replace(a, b)

P.write_text(html, encoding="utf-8")
print("gallery6 ok:", len(html))