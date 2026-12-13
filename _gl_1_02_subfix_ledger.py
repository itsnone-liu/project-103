# -*- coding: utf-8 -*-
import json, pathlib
BASE = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
NEW = "34,521,955"
SHA = "45C2E3FBCD71C50E03904374BCF47140C2D2520348219DA5C6CCEEC8474CBE68"

p = BASE / "设计概论" / "_gallery_gl_m4.html"
t = p.read_text(encoding="utf-8").replace("1080p24 · 34.4 MB", "1080p24 · 32.9 MB")
p.write_text(t, encoding="utf-8")

r = BASE / "设计概论" / "视频课件_M4试样记录-v1.md"
t = r.read_text(encoding="utf-8")
t = t.replace("36,078,458 B", NEW)
t = t.replace("12 采样方差 12.94—27.81", "12 采样方差 12.87—27.28")
t = t.replace("BB1E9D8C995631E991C51814F95EDC4B05B4EB818AC6086AEFD6449D3C792A3E", SHA)
if "双层字幕" not in t:
    t = t.replace("## 五、自查与残留风险",
        "## 五、自查与残留风险\n\n- **gl-1-02 曾出现双层字幕**：画布内用 `T(SENT[i],960,1024,{size:31,...})` 又画了一遍旁白句，mux 再烧 ASS，成片字幕重影。已删除画布旁白，仅保留 mux 单层；并加固 `produce.py` 字幕带门禁 v6，专门拦 M4 这种把 `size` 写进选项对象的写法。重渲后 OCR 复核：premux 无字幕、final 仅一条。")
r.write_text(t, encoding="utf-8")

se = BASE / "_labs/status_events.json"
ev = json.loads(se.read_text(encoding="utf-8"))
ev[-1]["event"] = ev[-1]["event"].replace("36,078,458 B", NEW)
if "双层字幕" not in ev[-1]["event"]:
    ev[-1]["event"] += (" 用户反馈 gl-1-02 字幕重了：根因是画布又画了一遍旁白句、mux 再烧 ASS；"
                        "已删除画布旁白并重渲，OCR 复核 premux 无字幕、final 单条；"
                        "同步加固字幕带门禁 v6（拦 T(var,x,y,{size:31}) 选项对象写法）。")
se.write_text(json.dumps(ev, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

md = BASE / "文件存储与网盘归档台账_v1.md"
t = md.read_text(encoding="utf-8").replace("36,078,458 B", NEW)
t = t.replace("辅助字提亮后重渲", "辅助字提亮＋去双层字幕后重渲")
md.write_text(t, encoding="utf-8")
print("ok")
