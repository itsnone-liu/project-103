"""B2 对证位注入：在渲染前把真实教材图叠加到指定时间窗与矩形（幂等）。

用法：
  python _b2_fig.py <seg> <figfile> <x> <y> <w> <h> <t0> <t1> [tagtext] [tagx] [tagy]

做法：在 </body> 前插入一段脚本，包装 window.P103.renderFrame：
先调原函数绘制整帧，再在 [t0,t1] 内于 (x,y,w,h) 铺纸底、等比居中画原图、画细边框，
最后在右下角写角标（默认 "教材图 N-M"）。重复执行会先移除旧块。
"""
import re
import sys
from pathlib import Path

WD = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
MARK = "<!-- B2_FIG_OVERLAY -->"

seg, figfile = sys.argv[1], sys.argv[2]
x, y, w, h = (float(v) for v in sys.argv[3:7])
t0, t1 = (float(v) for v in sys.argv[7:9])
tag = sys.argv[9] if len(sys.argv) > 9 else "教材图"
tagx = float(sys.argv[10]) if len(sys.argv) > 10 else x + w - 120
tagy = float(sys.argv[11]) if len(sys.argv) > 11 else y + h + 34

block = f"""{MARK}
<script>
(() => {{
  "use strict";
  const IMG = new Image();
  let READY = false;
  IMG.onload = () => {{ READY = true; }};
  IMG.onerror = () => {{ window.__B2_FIG_ERR__ = String(IMG.src); }};
  IMG.src = "./assets/{figfile}";
  const BOX = {{ x: {x}, y: {y}, w: {w}, h: {h} }};
  const T0 = {t0}, T1 = {t1};
  const TAG = {tag!r};
  const TAGX = {tagx}, TAGY = {tagy};
  const PAPER = "#F1F6F4", RULE = "#AFCBC6", INK = "#253736";
  const orig = window.P103.renderFrame.bind(window.P103);
  window.P103.renderFrame = function (t) {{
    const r = orig(t);
    if (!(READY && t >= T0 && t <= T1)) return r;
    const cv = document.getElementById("stage");
    const ctx = cv.getContext("2d");
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.fillStyle = PAPER;
    ctx.fillRect(BOX.x, BOX.y, BOX.w, BOX.h);
    const iw = IMG.naturalWidth, ih = IMG.naturalHeight;
    const s = Math.min(BOX.w / iw, BOX.h / ih);
    const dw = iw * s, dh = ih * s;
    ctx.drawImage(IMG, BOX.x + (BOX.w - dw) / 2, BOX.y + (BOX.h - dh) / 2, dw, dh);
    ctx.strokeStyle = RULE;
    ctx.lineWidth = 2;
    ctx.strokeRect(BOX.x + 1, BOX.y + 1, BOX.w - 2, BOX.h - 2);
    ctx.fillStyle = INK;
    ctx.font = '600 22px "Noto Sans CJK SC","Microsoft YaHei",sans-serif';
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(TAG, TAGX, TAGY);
    ctx.restore();
    return r;
  }};
  window.__B2_FIG_READY__ = () => READY;
}})();
</script>
"""

p = WD / "runs" / seg / "code" / "index.html"
html = p.read_text(encoding="utf-8")
html = re.sub(re.escape(MARK) + r"[\s\S]*?</script>\s*", "", html)
assert "</body>" in html, "no </body>"
html = html.replace("</body>", block + "</body>")
p.write_text(html, encoding="utf-8")
print(f"{seg}: overlay {figfile} box=({x},{y},{w},{h}) window={t0}-{t1} tag={tag}")