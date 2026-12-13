# -*- coding: utf-8 -*-
"""_fix_gl_1_02_double_sub.py — 去掉画布旁白 + 加固字幕带门禁（M4 选项对象写法）"""
import pathlib

BASE = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

# 1) 去掉 gl-1-02 画布里绘制的旁白句（mux 已烧 ASS，画布再画=双层）
html = BASE / "runs" / "gl-1-02" / "code" / "index.html"
t = html.read_text(encoding="utf-8")
start = t.index("const SENT=[")
end = t.index("];", start) + 2
t = t[:start] + t[end:]
old = """  let i=0;while(i<53&&t>=NS[i+1])i++;
  let a=seg(t,NS[i],NS[i]+0.25);if(i<53)a=Math.min(a,1-seg(t,NS[i+1]-0.18,NS[i+1]));
  T(SENT[i],960,1024,{size:31,color:INK2,align:'center',alpha:a});
"""
assert old in t
t = t.replace(old, "")
html.write_text(t, encoding="utf-8")

# 2) 门禁 v6：M4 的 T(var,x,y,{size:31,...}) 选项对象写法也要拦住
prod = BASE / "pipeline" / "produce.py"
s = prod.read_text(encoding="utf-8")
old_size = """                    _size = next((a for a in _args[3:5]
                                  if a.strip().isdigit() and int(a.strip()) >= 26), None)
"""
new_size = """                    _size = next((a for a in _args[3:5]
                                  if a.strip().isdigit() and int(a.strip()) >= 26), None)
                    # 2026-12-13 gl-1-02 事故：M4 写成 T(SENT[i],960,1024,{size:31,...})，
                    # size 藏在选项对象里，旧的纯数字判别漏网，成片出现画布+mux 双层字幕。
                    if _size is None and len(_args) > 3:
                        _om = _re.search(r"\\bsize\\s*:\\s*(\\d+)", _args[3])
                        if _om and int(_om.group(1)) >= 26:
                            _size = _om.group(1)
"""
assert old_size in s
s = s.replace(old_size, new_size)
prod.write_text(s, encoding="utf-8")
print("patched")
