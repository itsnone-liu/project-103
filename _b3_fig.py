# -*- coding: utf-8 -*-
"""_b3_fig.py — B3 对证位注入（P103.renderFrame 包装版，页面导出 P103 时用）。

用法：
  python _b3_fig.py <seg> <figfile> <x> <y> <w> <h> <t0> <t1> <tag> <tagx> <tagy> [card]

做法：在 </body> 前插入一段脚本，缓存原 renderFrame，画完原帧后把真实教材图
letterbox 绘进指定框（先铺纸底卡片遮住原画面），右下角带角标。幂等：重复运行先删旧块。
"""
import sys
from pathlib import Path

WD = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
MARK = "<!-- B3_FIG_OVERLAY -->"

seg, figfile = sys.argv[1], sys.argv[2]
x, y, w, h = (float(v) for v in sys.argv[3:7])
t0, t1 = (float(v) for v in sys.argv[7:9])
tag = sys.argv[9]
tagx, tagy = float(sys.argv[10]), float(sys.argv[11])
card = len(sys.argv) > 12 and sys.argv[12] == "1"

block = f"""{MARK}
<script>
(() => {{
  "use strict";
  const IMG = new Image();
  let READY = false;
  IMG.onload = () => {{ READY = true; }};
  IMG.onerror = () => {{ window.__B3_FIG_ERR__ = String(IMG.src); }};
  IMG.src = "./assets/{figfile}";
  const BOX = {{ x: {x}, y: {y}, w: {w}, h: {h} }};
  const T0 = {t0}, T1 = {t1};
  const TAG = {tag!r}, TAGX = {tagx}, TAGY = {tagy};
  const CARD = {str(card).lower()};
  const PAPER = "#F1F6F4", INK = "#253736";

  const API = (window.P103 && typeof window.P103.renderFrame === "function") ? window.P103
    : ((typeof window.renderFrame === "function") ? window : null);
  const orig = API && API.renderFrame;
  function overlay(t) {{
    if (!READY || t < T0 || t > T1) return;
    const cv = document.getElementById("stage") || document.querySelector("canvas");
    const ctx = cv.getContext("2d");
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.shadowBlur = 0;
    if (CARD) {{
      ctx.fillStyle = PAPER;
      ctx.fillRect(BOX.x - 26, BOX.y - 26, BOX.w + 52, BOX.h + 96);
      ctx.strokeStyle = "#AFCBC6";
      ctx.lineWidth = 2;
      ctx.strokeRect(BOX.x - 26, BOX.y - 26, BOX.w + 52, BOX.h + 96);
    }}
    const iw = IMG.naturalWidth || 1600, ih = IMG.naturalHeight || 1000;
    const s = Math.min(BOX.w / iw, BOX.h / ih);
    const dw = iw * s, dh = ih * s;
    const dx = BOX.x + (BOX.w - dw) / 2, dy = BOX.y + (BOX.h - dh) / 2;
    ctx.fillStyle = "#FFFFFF";
    ctx.fillRect(BOX.x, BOX.y, BOX.w, BOX.h);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(IMG, 0, 0, iw, ih, dx, dy, dw, dh);
    ctx.strokeStyle = "#C9DCD8";
    ctx.lineWidth = 2;
    ctx.strokeRect(dx, dy, dw, dh);
    ctx.font = '600 34px "Noto Sans SC","Microsoft YaHei",sans-serif';
    ctx.fillStyle = INK;
    ctx.textAlign = "left";
    ctx.textBaseline = "alphabetic";
    ctx.fillText(TAG, TAGX, TAGY);
    ctx.restore();
  }}
  window.__B3_FIG_READY__ = () => READY;
  if (orig && API) {{
    const wrapped = function (t) {{
      const r = orig.call(API, t);
      overlay(t);
      return r;
    }};
    if (API === window.P103) {{
      try {{ window.P103.renderFrame = wrapped; }} catch (e) {{}}
      if (window.P103.renderFrame !== wrapped) {{
        window.P103 = Object.assign({{}}, window.P103, {{ renderFrame: wrapped }});
      }}
    }} else {{
      window.renderFrame = wrapped;
    }}
    window.__B3_FIG_WRAPPED__ = (API === window.P103) ? "P103" : "renderFrame";
  }} else {{
    window.__B3_FIG_ORIG_MISSING__ = true;
  }}
}})();
</script>
"""

html = (WD / "runs" / seg / "code" / "index.html").read_text(encoding="utf-8")
while MARK in html:
    pre, rest = html.split(MARK, 1)
    rest = rest.split("</script>", 1)[1]
    html = pre + rest.lstrip("\n")
html = html.replace("</body>", block + "\n</body>", 1)
(WD / "runs" / seg / "code" / "index.html").write_text(html, encoding="utf-8")
print(f"{seg}: overlay {figfile} box=({x},{y},{w},{h}) window={t0}-{t1} tag={tag} card={card}")