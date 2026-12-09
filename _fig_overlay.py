# -*- coding: utf-8 -*-
"""把真教材图（assets 里的 png/jpg）叠进生成页面的对证卡，替换 codegen 的矢量模拟图。

做法：
1. 在第一个 <script> 前插一段加载器（扫 P103_ASSET_DATA 等四个别名全局，取 stem 对应的图，
   存到 window.__FIG_IMG）；
2. 在 anchor 指定的那一行之前，插入「白底 + drawImage」；
3. 可选把「模拟图版，非实拍」之类字样改成本批口径。

用法:
  python _fig_overlay.py gc-9-01 9-1 472 219 976 609 "rr(1395,82,245,49,8)" \
      --caption-old "模拟图版，非实拍／图按其本色" --caption-new "图按其本色，页面灰阶"
"""
import argparse
import io
import re

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"

LOADER = """<script>
(function(){window.__FIG_IMG=null;var stem="__STEM__";
var cands=[stem+".jpg",stem+".png","fig-"+stem+".jpg","fig-"+stem+".png",
"figure-"+stem+".jpg","figure-"+stem+".png","textbook-"+stem+".jpg","textbook-"+stem+".png",
"\\u6559\\u6750\\u56fe"+stem+".jpg","\\u6559\\u6750\\u56fe"+stem+".png"];
function scan(){var bags=[window.P103_ASSET_DATA,window.P103_EMBEDDED_ASSETS,window.P103_ASSETS,window.__P103_ASSETS__];
for(var b=0;b<bags.length;b++){var bag=bags[b];if(!bag)continue;
for(var k in bag){var bare=k.replace(/^.*[\\\\/]/,"");if(cands.indexOf(bare)<0)continue;var v=bag[k];
if(typeof v==="string"&&/^data:image\\//i.test(v)){var im=new Image();im.src=v;window.__FIG_IMG=im;return;}
if(v&&v.naturalWidth){window.__FIG_IMG=v;return;}}}}
scan();setTimeout(scan,400);setTimeout(scan,1500);})();
</script>
"""

OVERLAY = """  if(window.__FIG_IMG&&window.__FIG_IMG.complete&&window.__FIG_IMG.naturalWidth){
    ctx.save();ctx.fillStyle="#F4F8F3";ctx.fillRect(__BX__,__BY__,__BW__,__BH__);
    ctx.drawImage(window.__FIG_IMG,__X__,__Y__,__W__,__H__);ctx.restore();}
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("seg")
    ap.add_argument("stem")
    ap.add_argument("x", type=int)
    ap.add_argument("y", type=int)
    ap.add_argument("w", type=int)
    ap.add_argument("h", type=int)
    ap.add_argument("anchor")
    ap.add_argument("--ctx", default="ctx")
    ap.add_argument("--box", default="", help="白底矩形 x,y,w,h；默认与图同位")
    ap.add_argument("--caption-old", default="")
    ap.add_argument("--caption-new", default="")
    a = ap.parse_args()

    p = r"%s\runs\%s\code\index.html" % (BASE, a.seg)
    s = io.open(p, encoding="utf-8").read()
    if "window.__FIG_IMG" in s:
        print("%s: already injected" % a.seg)
        return
    bx, by, bw, bh = [int(v) for v in a.box.split(",")] if a.box else (a.x, a.y, a.w, a.h)
    ov = (OVERLAY.replace("ctx.", a.ctx + ".").replace("__BX__", str(bx)).replace("__BY__", str(by))
          .replace("__BW__", str(bw)).replace("__BH__", str(bh))
          .replace("__X__", str(a.x)).replace("__Y__", str(a.y))
          .replace("__W__", str(a.w)).replace("__H__", str(a.h)))
    idx = s.find(a.anchor)
    assert idx > 0, "anchor not found: " + a.anchor
    line_start = s.rfind("\n", 0, idx) + 1
    s = s[:line_start] + ov + s[line_start:]
    i = s.find("<script>")
    assert i > 0
    s = s[:i] + LOADER.replace("__STEM__", a.stem) + s[i:]
    if a.caption_old and a.caption_old in s:
        s = s.replace(a.caption_old, a.caption_new)
    io.open(p, "w", encoding="utf-8").write(s)
    print("%s: figure overlay %d,%d,%d,%d anchored on %r" % (a.seg, a.x, a.y, a.w, a.h, a.anchor[:40]))


main()