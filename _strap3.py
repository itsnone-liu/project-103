# -*- coding: utf-8 -*-
"""字幕带铺底 v2：清理脚本版补丁，改成在 renderFrame 的 return true 之前插源码。"""
import io
import sys

WD = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
STRAP = (
    '  ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;ctx.shadowBlur=0;\n'
    '  ctx.fillStyle="#253736";ctx.fillRect(0,950,1920,130);\n'
    '  ctx.fillStyle="#0E7C6B";ctx.fillRect(52,962,7,106);\n'
    '  ctx.restore();\n'
)


def strip_script(s):
    i = s.find("<!-- P103_SUB_STRAP -->")
    if i < 0:
        return s, False
    j = s.find("</script>", i)
    return s[:i] + s[j + 9:], True


def patch(seg):
    p = WD + r"\runs\%s\code\index.html" % seg
    s = io.open(p, encoding="utf-8").read()
    s, had = strip_script(s)
    if "fillRect(0,950,1920,130)" in s:
        io.open(p, "w", encoding="utf-8").write(s)
        return "%s: already(source) script_removed=%s" % (seg, had)
    k = s.rfind("return true;")
    assert k > 0, "no return " + seg
    s = s[:k] + STRAP + s[k:]
    io.open(p, "w", encoding="utf-8").write(s)
    return "%s: strap inserted script_removed=%s" % (seg, had)


for seg in sys.argv[1:]:
    print(patch(seg))