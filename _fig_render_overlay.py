# -*- coding: utf-8 -*-
"""在 renderFrame 的 scenes 调用之后叠加真教材图（整段窗口单次 drawImage）。

用法: python _fig_render_overlay.py <seg> <stem> <t0> <t1> <x,y,w,h>
"""
import io, re, sys

seg, stem, t0, t1 = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
x, y, w, h = [int(v) for v in sys.argv[5].split(",")]
p = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\%s\code\index.html" % seg
s = io.open(p, encoding="utf-8").read()

# 1) 去掉函数级早退块（若有）
blk = re.search(r"  if \(window\.__FIG_IMG && window\.__FIG_IMG\.complete && window\.__FIG_IMG\.naturalWidth\) \{\n(?:.*\n)*?    return;\n  \}\n", s)
if blk:
    s = s[:blk.start()] + s[blk.end():]
    print("removed fn-level block")

OVER = """    if (window.__FIG_IMG && window.__FIG_IMG.complete && window.__FIG_IMG.naturalWidth
        && time >= %s && time <= %s) {
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      roundRect(%d, %d, %d, %d, 12, C.card, C.line, 1.5);
      (function(){var _ar=1.6,_iw=%d-60,_ih=_iw/_ar;if(_ih>%d-100){_ih=%d-100;_iw=_ih*_ar;}
        ctx.drawImage(window.__FIG_IMG, %d+(%d-_iw)/2, %d+(%d-_ih)/2, _iw, _ih);})();
      ctx.restore();
    }
""" % (t0, t1, x, y, w, h, w, h, h, x, w, y, h)

m = re.search(r"[ \t]*scenes\[i\]\(time, f\);\n", s)
assert m, "scenes call not found"
if "window.__FIG_IMG" in s[m.end():m.end()+600]:
    print(seg, "overlay already present"); raise SystemExit
s = s[:m.end()] + OVER + s[m.end():]
io.open(p, "w", encoding="utf-8").write(s)
print(seg, "render overlay", t0, "-", t1, "at", (x, y, w, h))
