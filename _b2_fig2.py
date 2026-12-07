"""B2 对证位注入（源码钩子版）：用于 P103 被冻结、无法包装 renderFrame 的页面。

用法：
  python _b2_fig2.py <seg> <figfile> <x> <y> <w> <h> <t0> <t1> <tag> <tagx> <tagy> <callfn>

做法：插入 window.__B2_DRAW__(t) 绘制真实教材图；把所有 `callfn(t);` 调用点改成
`if(!(window.__B2_DRAW__&&window.__B2_DRAW__(t))){ callfn(t); }`。幂等：先移除旧块与旧包装。
"""
import re
import sys
from pathlib import Path

WD = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
MARK = "<!-- B2_FIG_OVERLAY2 -->"

seg, figfile = sys.argv[1], sys.argv[2]
x, y, w, h = (float(v) for v in sys.argv[3:7])
t0, t1 = (float(v) for v in sys.argv[7:9])
tag = sys.argv[9]
tagx, tagy = float(sys.argv[10]), float(sys.argv[11])
callfn = sys.argv[12]
fullbg = len(sys.argv) > 13 and sys.argv[13] == "1"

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
  const TAG = {tag!r}, TAGX = {tagx}, TAGY = {tagy};
  const FILL_ALL = {str(fullbg).lower()};
  const PAPER = "#F1F6F4", RULE = "#AFCBC6", INK = "#253736";
  window.__B2_FIG_READY__ = () => READY;
  window.__B2_DRAW__ = function (t) {{
    if (!READY || t < T0 || t > T1) return false;
    const cv = (window.P103 && window.P103.canvas) || document.getElementById("stage") || document.querySelector("canvas");
    const ctx = cv.getContext("2d");
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    if (FILL_ALL) {{ ctx.fillStyle = "#E4EFEC"; ctx.fillRect(0, 0, 1920, 1080); }}
    ctx.fillStyle = PAPER;
    ctx.fillRect(BOX.x, BOX.y, BOX.w, BOX.h);
    const iw = IMG.naturalWidth, ih = IMG.naturalHeight;
    const s = Math.min(BOX.w / iw, BOX.h / ih);
    const dw = iw * s, dh = ih * s;
    ctx.drawImage(IMG, BOX.x + (BOX.w - dw) / 2, BOX.y + (BOX.h - dh) / 2, dw, dh);
    ctx.strokeStyle = RULE; ctx.lineWidth = 2;
    ctx.strokeRect(BOX.x + 1, BOX.y + 1, BOX.w - 2, BOX.h - 2);
    ctx.fillStyle = INK;
    ctx.font = '600 22px "Noto Sans CJK SC","Microsoft YaHei",sans-serif';
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(TAG, TAGX, TAGY);
    ctx.restore();
    return true;
  }};
}})();
</script>
"""

p = WD / "runs" / seg / "code" / "index.html"
html = p.read_text(encoding="utf-8")
html = re.sub(re.escape(MARK) + r"[\s\S]*?</script>\s*", "", html)
html = re.sub(r"<!-- B2_FIG_OVERLAY -->[\s\S]*?</script>\s*", "", html)
guarded = f"if(!(window.__B2_DRAW__&&window.__B2_DRAW__(t))){{{callfn}(t);}}"
html = re.sub(r"if\(!\(window\.__B2_DRAW__&&window\.__B2_DRAW__\(t\)\)\)\{[^}]*\}", callfn + "(t);", html)
n = html.count(f"{callfn}(t);")
html = html.replace(f"{callfn}(t);", guarded)
assert "</body>" in html
html = html.replace("</body>", block + "</body>")
p.write_text(html, encoding="utf-8")
print(f"{seg}: hooked {n} call(s) of {callfn} box=({x},{y},{w},{h}) window={t0}-{t1} tag={tag}")