# -*- coding: utf-8 -*-
"""把真教材图注入页面：装 assets 读取器 + 在指定函数开头优先画真图并提前返回。

用法: python _fig_inject.py <seg> <figstem> <fn_name> <x,y,w,h> [--ctx ctx]
"""
import io, re, sys

seg, stem, fn = sys.argv[1], sys.argv[2], sys.argv[3]
x, y, w, h = [int(v) for v in sys.argv[4].split(",")]
ctxname = "ctx"
if "--ctx" in sys.argv:
    ctxname = sys.argv[sys.argv.index("--ctx") + 1]

p = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\%s\code\index.html" % seg
s = io.open(p, encoding="utf-8").read()

LOADER = """<script>
(function(){window.__FIG_IMG=null;var stem="%s";
var cands=[stem+".png",stem+".jpg","fig-"+stem+".png","fig-"+stem+".jpg","\\u6559\\u6750\\u56fe"+stem+".png","\\u6559\\u6750\\u56fe"+stem+".jpg","\\u6559\\u6750\\u56fe "+stem+".png"];
function scan(){var bags=[window.P103_ASSET_DATA,window.P103_EMBEDDED_ASSETS,window.P103_ASSETS,window.__P103_ASSETS__];
for(var b=0;b<bags.length;b++){var bag=bags[b];if(!bag)continue;
for(var k in bag){var bare=String(k).replace(/^.*[\\\\/]/,"");if(cands.indexOf(bare)<0)continue;var v=bag[k];
if(typeof v==="string"&&/^data:image\\//i.test(v)){var im=new Image();im.src=v;window.__FIG_IMG=im;return;}
if(v&&v.naturalWidth){window.__FIG_IMG=v;return;}}}}
scan();setTimeout(scan,400);setTimeout(scan,1500);})();
</script>
""" % stem

if "__FIG_IMG" not in s:
    m = re.search(r"<script>\s*\n(?:.*\n)*?(?=const canvas|const ctx|const stage)", s)
    idx = s.find("<script>", s.find("</canvas>"))
    assert idx > 0, "no main script"
    s = s[:idx] + LOADER + s[idx:]

BLOCK = """  if (window.__FIG_IMG && window.__FIG_IMG.complete && window.__FIG_IMG.naturalWidth) {
    %(c)s.save();
    %(c)s.setTransform(1, 0, 0, 1, 0, 0);
    (typeof roundRect === "function" ? roundRect : rr)(%(x)d, %(y)d, %(w)d, %(h)d, 12, C.card, C.line, 1.5);
    (function(){var _ar=1.6,_iw=%(w)d-60,_ih=_iw/_ar;if(_ih>%(h)d-100){_ih=%(h)d-100;_iw=_ih*_ar;}
      %(c)s.drawImage(window.__FIG_IMG, %(x)d+(%(w)d-_iw)/2, %(y)d+(%(h)d-_ih)/2, _iw, _ih);})();
    %(c)s.restore();
    return;
  }
"""  % dict(c=ctxname, x=x, y=y, w=w, h=h)

m = re.search(r"function\s+%s\s*\([^)]*\)\s*\{\n" % re.escape(fn), s)
assert m, "function %s not found" % fn
if "window.__FIG_IMG" in s[m.end():m.end()+400]:
    print(seg, "block already present"); raise SystemExit
s = s[:m.end()] + BLOCK + s[m.end():]
io.open(p, "w", encoding="utf-8").write(s)
print(seg, "injected figure into", fn, "at", (x, y, w, h))
