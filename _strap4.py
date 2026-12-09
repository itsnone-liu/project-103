# -*- coding: utf-8 -*-
"""在 renderFrame 成功分支末尾注入字幕带铺底（y 950—1080 墨色＋青绿竖标）。

定位 `function renderFrame(` 的函数体，用正则找 `catch\\s*\\(`（注意代码常写 `catch(err){`
无空格，旧版按 `catch (` 找不到就把铺底插进了 catch 分支——2026-12-09 修）。
铺底插在 catch 之前最近的 `return true;` 前；若已存在但落在 catch 分支里，先摘再插。

用法: python _strap4.py gc-9-01 [gc-9-02 ...]
"""
import io
import re
import sys

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
STRAP = (
    'ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;ctx.shadowBlur=0;\n'
    '  ctx.fillStyle="#253736";ctx.fillRect(0,950,1920,130);\n'
    '  ctx.fillStyle="#0E7C6B";ctx.fillRect(52,962,7,106);\n'
    '  ctx.restore();\n  '
)


def patch(seg):
    p = r"%s\runs\%s\code\index.html" % (BASE, seg)
    s = io.open(p, encoding="utf-8").read()
    m = re.search(r"function\s+renderFrame\s*\(", s)
    if not m:
        return "%s: NO renderFrame" % seg
    head = m.end()
    tail = s.find("function ", head)
    body_end = tail if tail > 0 else len(s)
    body = s[head:body_end]

    cm = re.search(r"catch\s*\(", body)
    limit = cm.start() if cm else len(body)
    rets = [mm.start() for mm in re.finditer(r"return\s+true\s*;", body[:limit])]
    if not rets:
        return "%s: NO return true in try" % seg
    insert_at = head + rets[-1]

    if "fillRect(0,950,1920,130)" in s:
        pos = s.find('ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;ctx.shadowBlur=0;')
        if pos < 0 or pos > head + limit:
            # 旧版错插在 catch 里：先整块摘掉再正常插
            old = s.find(STRAP)
            if old >= 0:
                s = s[:old] + s[old + len(STRAP):]
                m2 = re.search(r"function\s+renderFrame\s*\(", s)
                head = m2.end()
                tail = s.find("function ", head)
                body = s[head:(tail if tail > 0 else len(s))]
                cm = re.search(r"catch\s*\(", body)
                limit = cm.start() if cm else len(body)
                rets = [mm.start() for mm in re.finditer(r"return\s+true\s*;", body[:limit])]
                if not rets:
                    return "%s: NO return true in try" % seg
                insert_at = head + rets[-1]
                s = s[:insert_at] + STRAP + s[insert_at:]
                io.open(p, "w", encoding="utf-8").write(s)
                return "%s: strap relocated into try (was in catch)" % seg
            return "%s: strap present, cannot relocate" % seg
        return "%s: already" % seg

    s = s[:insert_at] + STRAP + s[insert_at:]
    io.open(p, "w", encoding="utf-8").write(s)
    return "%s: strap inserted (catch=%s)" % (seg, bool(cm))


for seg in sys.argv[1:]:
    print(patch(seg))