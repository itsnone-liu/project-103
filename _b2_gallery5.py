# -*- coding: utf-8 -*-
"""第五批 gallery 区块（gc-5-01 / 5-02 / 5-03 / 5-04）。21 → 25。"""
from pathlib import Path

P = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\构成\_gallery_gc.html")
html = P.read_text(encoding="utf-8")

B30 = """
  <div class="segmark" id="b30"><span class="no">B2-11 · gc-5-01 · 色彩情感 · 5.1 情感的来源</span><h2>色彩情感：来源</h2></div>
  <p class="lead" style="margin-bottom:6px">第 5 章 5.1 ｜ 同一面墙，暖橙让人坐不住、灰绿让人愿意留——情感不是玄学，是身体、经验、文化三层依次写进颜色里的账。教材图 5-7 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-5-01-poster.jpg" src="/gcv/gc-5-01.mp4"></video>
      <div class="player-note"><span>final_gc-5-01.mp4 · 1080p24 · 14.1 MB</span><span>325.3 s · 52 句 · 1,631 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口</b><span>青禾巷提案墙前，第一版橙红整幅上墙；周慧兰站定五秒没开口，眉头先皱起来——她要说的不是好不好看。</span></div>
      <div class="claim"><b>02/06 · 身体层</b><span>千分之几秒就完成，快过组织语言；暖色把时间感拉长、冷色把它压短，快餐店用兴奋色翻台，也把排队拉长，两头都要算。</span></div>
      <div class="claim"><b>03/06 · 对证位</b><span>教材图 5-7（≈123.3—129.7s，第 20 句）把情感来源并成一张谱系，带角标，整幅同图（MAD 1.25 / corr 0.995）。</span></div>
      <div class="claim"><b>04/06 · 经验层</b><span>颜色反复和某个情境绑定，绑久了就成了开关；毒虫、腐坏、白昼与夜，都写进生存经验这一档。</span></div>
      <div class="claim"><b>05/06 · 文化层与失真</b><span>同一支红在婚俗与警示里各站一边；屏幕把纯度普遍拉高、把材质抹平，取色器读到的未必是墙上的色。</span></div>
      <div class="claim"><b>06/06 · 判读三步与作业</b><span>先记原话不改写，再问身体接收到什么，最后判共性还是个人史，判完才动色相与档位。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">325.3s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,631</div><div class="l">口播字数</div></div>
    <div class="stat"><div class="n">52</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">三层来源、三步判读，都能暂停复算。</p>
    <div class="math">
      <div class="eq hot">来源三层<b>身体／经验／文化</b></div>
      <div class="eq hot">身体层耗时<b>千分之几秒</b></div>
      <div class="eq">判读三步<b>记原话／问身体／判共性</b></div>
      <div class="eq">档位<b>兴奋档 vs 安定档</b></div>
      <div class="eq">取色风险<b>屏幕提纯＋抹平材质</b></div>
      <div class="eq">下一张<b>七大感情</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">橙红上墙 → 身体层投票 → 教材图 5-7 对证位 → 经验开关 → 文化分岔 → 判读三步。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-5-01-frame-01.jpg" alt=""><figcaption>01/06 · 橙红上墙，她站定五秒</figcaption></figure>
      <figure><img src="/gcv/gc-5-01-frame-02.jpg" alt=""><figcaption>02/06 · 身体层：快过语言</figcaption></figure>
      <figure><img src="/gcv/gc-5-01-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 5-7 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-5-01-frame-04.jpg" alt=""><figcaption>04/06 · 经验层：绑久了成开关</figcaption></figure>
      <figure><img src="/gcv/gc-5-01-frame-05.jpg" alt=""><figcaption>05/06 · 文化层：同一支红两副面孔</figcaption></figure>
      <figure><img src="/gcv/gc-5-01-frame-06.jpg" alt=""><figcaption>06/06 · 判读三步，判完才动色</figcaption></figure>
    </div>
  </div>
"""

B31 = """
  <div class="segmark" id="b31"><span class="no">B2-12 · gc-5-02 · 色彩情感 · 5.2 七大感情</span><h2>七大感情：七根情绪杠杆</h2></div>
  <p class="lead" style="margin-bottom:6px">第 5 章 5.2 ｜ 冷暖、轻重、软硬、兴奋沉静、明快阴郁、华丽朴素、进退胀缩——七组感情其实只有三根旋钮在转。教材图 5-1 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-5-02-poster.jpg" src="/gcv/gc-5-02.mp4"></video>
      <div class="player-note"><span>final_gc-5-02.mp4 · 1080p24 · 17.9 MB</span><span>367.3 s · 52 句 · 1,737 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口</b><span>青禾巷案台上十四块同尺寸色块排成七对，两极左右并排，先让差别自己出现，不急着解释。</span></div>
      <div class="claim"><b>02/06 · 七组点名</b><span>冷暖、轻重、软硬、兴奋沉静、明快阴郁、华丽朴素、进退胀缩；同尺寸的橙比蓝视觉边界大一到两成，是教学常用值。</span></div>
      <div class="claim"><b>03/06 · 对证位</b><span>教材图 5-1（≈134.7—140.0s，第 21 句）七组面板并置，带角标，整幅同图（MAD 3.16 / corr 0.992）。</span></div>
      <div class="claim"><b>04/06 · 三根旋钮</b><span>色相冷暖、明度轻重、纯度软硬与进退；要干净别寡，色相数压到三以内，纯度再回一档。</span></div>
      <div class="claim"><b>05/06 · 纯度税</b><span>橙红烧得过火，标准解法是降纯不换相——降一档就从烧变成暖，这笔账叫纯度税；材质要和颜色说同一种话。</span></div>
      <div class="claim"><b>06/06 · 落地与边界</b><span>青禾巷卡座定米白墙加灰橙靠垫，主调压到中明低纯绿区；儿童医院反而敢用较高纯度暖色，不能照搬成人医院。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">367.3s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,737</div><div class="l">口播字数</div></div>
    <div class="stat"><div class="n">52</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">七组、三旋钮、一到两成，都能暂停复算。</p>
    <div class="math">
      <div class="eq hot">七组感情<b>7 对色块＝7 根杠杆</b></div>
      <div class="eq hot">底层旋钮<b>3 根（色相／明度／纯度）</b></div>
      <div class="eq">视觉边界差<b>橙比蓝大 10—20%</b></div>
      <div class="eq">纯度税<b>降一档，不换相</b></div>
      <div class="eq">色相数上限<b>≤3</b></div>
      <div class="eq">下一张<b>联想与象征</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">七对色块 → 七组点名 → 教材图 5-1 对证位 → 三根旋钮 → 纯度税 → 卡座落地。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-5-02-frame-01.jpg" alt=""><figcaption>01/06 · 十四块排成七对</figcaption></figure>
      <figure><img src="/gcv/gc-5-02-frame-02.jpg" alt=""><figcaption>02/06 · 七组感情点名</figcaption></figure>
      <figure><img src="/gcv/gc-5-02-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 5-1 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-5-02-frame-04.jpg" alt=""><figcaption>04/06 · 三根旋钮，七组派生</figcaption></figure>
      <figure><img src="/gcv/gc-5-02-frame-05.jpg" alt=""><figcaption>05/06 · 纯度税：降纯不换相</figcaption></figure>
      <figure><img src="/gcv/gc-5-02-frame-06.jpg" alt=""><figcaption>06/06 · 米白墙＋灰橙靠垫落地</figcaption></figure>
    </div>
  </div>
"""

B32 = """
  <div class="segmark" id="b32"><span class="no">B2-13 · gc-5-03 · 色彩情感 · 5.3 联想与象征</span><h2>联想与象征：从物到情绪的链条</h2></div>
  <p class="lead" style="margin-bottom:6px">第 5 章 5.3 ｜ 同一支红，旁边放灯笼就过年，放折线就报警；颜色本身不说话，是它牵出的那条链在说话。教材图 5-4 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-5-03-poster.jpg" src="/gcv/gc-5-03.mp4"></video>
      <div class="player-note"><span>final_gc-5-03.mp4 · 1080p24 · 14.4 MB</span><span>343.2 s · 52 句 · 1,704 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口</b><span>两块海报小样，红完全相同，一块配灯笼、一块配心跳折线，观众读到的却是节庆与警示两件事。</span></div>
      <div class="claim"><b>02/06 · 四环链</b><span>颜色→事物→情境→情绪，这四环的先后顺序始终完整；青灰绿先让人想起雨后的院子，再想起那个下午。</span></div>
      <div class="claim"><b>03/06 · 对证位</b><span>教材图 5-4（≈123.9—130.3s，第 21 句）把联想链与象征位并置，带角标，整幅同图（MAD 0.92 / corr 0.992）。</span></div>
      <div class="claim"><b>04/06 · 选站与中介物</b><span>选站管第一跳：颜色先走向具体事物，再由事物带观众走；暖调米白替代冷白，站牌就从诊所改成家。</span></div>
      <div class="claim"><b>05/06 · 象征与社群清单</b><span>童年经验是最强一档；跨区先过社群清单，三色乘二等于六条，西班牙白包装只作教学假设。</span></div>
      <div class="claim"><b>06/06 · 收口</b><span>先问这场情绪的光线够不够，再问是什么颜色的光；错在用色相追情绪，却忘了明度。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">343.2s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,704</div><div class="l">口播字数</div></div>
    <div class="stat"><div class="n">52</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">四环、三色、六条，都能暂停复算。</p>
    <div class="math">
      <div class="eq hot">联想链<b>4 环：色→物→境→情</b></div>
      <div class="eq hot">社群清单<b>3 色 × 2 义＝6 条</b></div>
      <div class="eq">选站<b>第一跳由颜色决定</b></div>
      <div class="eq">最强一档<b>童年经验</b></div>
      <div class="eq">常见错<b>只追色相，忘明度</b></div>
      <div class="eq">下一张<b>人文色彩与传统色</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">同红两读 → 四环链 → 教材图 5-4 对证位 → 选站与中介物 → 社群清单 → 明度收口。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-5-03-frame-01.jpg" alt=""><figcaption>01/06 · 同一支红，两种读法</figcaption></figure>
      <figure><img src="/gcv/gc-5-03-frame-02.jpg" alt=""><figcaption>02/06 · 四环链：色→物→境→情</figcaption></figure>
      <figure><img src="/gcv/gc-5-03-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 5-4 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-5-03-frame-04.jpg" alt=""><figcaption>04/06 · 选站与中介物</figcaption></figure>
      <figure><img src="/gcv/gc-5-03-frame-05.jpg" alt=""><figcaption>05/06 · 社群清单：三色乘二</figcaption></figure>
      <figure><img src="/gcv/gc-5-03-frame-06.jpg" alt=""><figcaption>06/06 · 先问光线，再问颜色</figcaption></figure>
    </div>
  </div>
"""

B33 = """
  <div class="segmark" id="b33"><span class="no">B2-14 · gc-5-04 · 色彩情感 · 5.4 人文色彩</span><h2>人文色彩与传统色：五色体系与色名</h2></div>
  <p class="lead" style="margin-bottom:6px">第 5 章 5.4 ｜ 青赤黄白黑不只是五个颜色，是五个方位、四时与一套秩序；色名比编号厚，厚在颜色、物象、典故三层。教材图 5-6 对证一次。</p>
  <div class="hero">
    <div class="player">
      <video controls preload="metadata" playsinline poster="/gcv/gc-5-04-poster.jpg" src="/gcv/gc-5-04.mp4"></video>
      <div class="player-note"><span>final_gc-5-04.mp4 · 1080p24 · 15.0 MB</span><span>356.1 s · 52 句 · 1,702 字</span></div>
    </div>
    <div class="side">
      <h2>六节结构与对证位</h2>
      <div class="claim"><b>01/06 · 入口</b><span>青禾巷菜单打样摊在桌上，页脚一条缃色、正文框一圈黛色；周慧兰先问：这个黄到底叫什么名字。</span></div>
      <div class="claim"><b>02/06 · 五色秩序</b><span>青赤黄白黑对应五方，一对一、不增不减；再配四时，就是一套宇宙秩序，不只是审美。</span></div>
      <div class="claim"><b>03/06 · 对证位</b><span>教材图 5-6（≈74.7—79.3s，第 15 句）五色与方位、四时同图排布，带角标，整幅同图（MAD 1.47 / corr 0.996）。</span></div>
      <div class="claim"><b>04/06 · 色名三层</b><span>一个色名压住颜色、物象、典故；色名给理由，坐标给权力，老字号用帝王黄加分，平价快消用却违和。</span></div>
      <div class="claim"><b>05/06 · 采集与取样</b><span>五类采集源按情感浓度与取色难度排；织锦缂丝金线反光会骗过取色器，要先找哑光区再下手。</span></div>
      <div class="claim"><b>06/06 · 收口与作业</b><span>色名负责打动人，坐标负责复制；作业做色名卡，每枚四栏，角上盖「示意色，非文物实测」。</span></div>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><div class="n">356.1s</div><div class="l">时长（≥270 门禁）</div></div>
    <div class="stat"><div class="n">52</div><div class="l">口播句数</div></div>
    <div class="stat"><div class="n">1,702</div><div class="l">口播字数</div></div>
    <div class="stat"><div class="n">52</div><div class="l">字幕条数</div></div>
    <div class="stat"><div class="n">0</div><div class="l">smoke 异常</div></div>
    <div class="stat"><div class="n">1 幅</div><div class="l">教材图（仅对证位）</div></div>
  </div>
  <div class="section">
    <h2>数字对账（Math-check 抽样）</h2>
    <p class="hint">五色、四时、四栏，都能暂停复算。</p>
    <div class="math">
      <div class="eq hot">五色<b>青／赤／黄／白／黑</b></div>
      <div class="eq hot">对应关系<b>5 方 × 5 色，一对一</b></div>
      <div class="eq">色名厚度<b>3 层：颜色／物象／典故</b></div>
      <div class="eq">色名卡<b>4 栏＋1 枚角标</b></div>
      <div class="eq">采集源<b>5 类排序</b></div>
      <div class="eq">下一张<b>情感的工程化</b></div>
    </div>
  </div>
  <div class="section">
    <h2>六节代表帧</h2>
    <p class="hint">缃色页脚 → 五色五方 → 教材图 5-6 对证位 → 色名三层 → 采集源排序 → 色名卡四栏。</p>
    <div class="frames">
      <figure><img src="/gcv/gc-5-04-frame-01.jpg" alt=""><figcaption>01/06 · 缃色页脚、黛色正文框</figcaption></figure>
      <figure><img src="/gcv/gc-5-04-frame-02.jpg" alt=""><figcaption>02/06 · 五色对五方，一对一</figcaption></figure>
      <figure><img src="/gcv/gc-5-04-frame-03.jpg" alt=""><figcaption>03/06 · 教材图 5-6 对证位＋角标</figcaption></figure>
      <figure><img src="/gcv/gc-5-04-frame-04.jpg" alt=""><figcaption>04/06 · 色名三层：名比编号厚</figcaption></figure>
      <figure><img src="/gcv/gc-5-04-frame-05.jpg" alt=""><figcaption>05/06 · 五类采集源排序</figcaption></figure>
      <figure><img src="/gcv/gc-5-04-frame-06.jpg" alt=""><figcaption>06/06 · 色名卡四栏＋示意角标</figcaption></figure>
    </div>
  </div>
"""

ANCHOR = "  <!-- ================= 公共说明 ================= -->"
assert ANCHOR in html and 'id="b30"' not in html
html = html.replace(ANCHOR, B30 + B31 + B32 + B33 + "\n" + ANCHOR, 1)

m = html.find('<a href="#b29">')
end = html.find("</a>", m) + 4
add = ('\n    <a href="#b30">▶ B2-11 · gc-5-01《色彩情感：来源》325.3s</a>'
       '\n    <a href="#b31">▶ B2-12 · gc-5-02《七大感情：七根情绪杠杆》367.3s</a>'
       '\n    <a href="#b32">▶ B2-13 · gc-5-03《联想与象征：从物到情绪的链条》343.2s</a>'
       '\n    <a href="#b33">▶ B2-14 · gc-5-04《人文色彩与传统色：五色体系与色名》356.1s</a>')
html = html[:end] + add + html[end:]

reps = [
    ('<h1>构成批产：种子 2＋B1 九段＋B2 十段（共 21 部）</h1>',
     '<h1>构成批产：种子 2＋B1 九段＋B2 十四段（共 25 部）</h1>'),
    ('本页已收 <b>二十一部成片</b>：种子 2＋B1 九段＋B2 十段（gc-3-01…3-05、gc-4-01…4-05），第 4 章起为真色轨。',
     '本页已收 <b>二十五部成片</b>：种子 2＋B1 九段＋B2 十四段（gc-3-01…3-05、gc-4-01…4-05、gc-5-01…5-04），第 4 章起为真色轨。'),
    ('双门禁 PASS ×21', '双门禁 PASS ×25'),
    ('冻结扫描 clean ×21', '冻结扫描 clean ×25'),
]
for a, b in reps:
    assert a in html, a
    html = html.replace(a, b)

P.write_text(html, encoding="utf-8")
print("gallery5 ok:", len(html))