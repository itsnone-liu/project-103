# -*- coding: utf-8 -*-
"""B3 全批统一：教材图卡片收到字幕带之上（y130 起、高 700），角标固定卡片右上外侧；
页面注入字幕带铺底（950—1080 墨色），旁白只由 .ass 单层烧制。"""
import io
import re

WD = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
SEGS = ["gc-6-01", "gc-6-02", "gc-6-03", "gc-6-04", "gc-6-05",
        "gc-7-01", "gc-7-02", "gc-7-03", "gc-7-04", "gc-7-05",
        "gc-8-01", "gc-8-02", "gc-8-03", "gc-8-04", "gc-8-05"]

BOX_OLD = re.compile(r"const BOX = \{ x: [\d.]+, y: [\d.]+, w: [\d.]+, h: [\d.]+ \};")
BOX_NEW = "const BOX = { x: 300.0, y: 130.0, w: 1320.0, h: 700.0 };"
TAG_OLD = re.compile(r"(const TAG = '[^']*', TAGX = )[\d.]+, TAGY = [\d.]+;")
TAG_NEW = r"\g<1>1420.0, TAGY = 92.0;"

MARK = "<!-- P103_SUB_STRAP -->"
SCRIPT = MARK + """
<script>
(() => {
  "use strict";
  const API = (window.P103 && typeof window.P103.renderFrame === "function") ? window.P103 : null;
  if (!API || API.__strap) return;
  const orig = API.renderFrame;
  API.renderFrame = function (t) {
    const r = orig.call(API, t);
    const cv = document.getElementById("stage") || document.querySelector("canvas");
    const ctx = cv.getContext("2d");
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.shadowBlur = 0;
    ctx.fillStyle = "#253736";
    ctx.fillRect(0, 950, 1920, 130);
    ctx.fillStyle = "#0E7C6B";
    ctx.fillRect(52, 962, 7, 106);
    ctx.restore();
    return r;
  };
  API.__strap = true;
})();
</script>
"""

for seg in SEGS:
    p = WD + r"\runs\%s\code\index.html" % seg
    s = io.open(p, encoding="utf-8").read()
    n_box = len(BOX_OLD.findall(s))
    s = BOX_OLD.sub(BOX_NEW, s)
    n_tag = len(TAG_OLD.findall(s))
    s = TAG_OLD.sub(TAG_NEW, s)
    strap = MARK not in s
    if strap:
        i = s.rfind("</body>")
        s = s[:i] + SCRIPT + s[i:]
    io.open(p, "w", encoding="utf-8").write(s)
    print("%-9s box=%d tag=%d strap=%s" % (seg, n_box, n_tag, strap))