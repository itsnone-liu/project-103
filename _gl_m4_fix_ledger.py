# -*- coding: utf-8 -*-
import json, pathlib
BASE = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

se = BASE / "_labs/status_events.json"
ev = json.loads(se.read_text(encoding="utf-8"))
ev[-1]["event"] = ev[-1]["event"].replace("36,140,682 B", "36,078,458 B")
if "辅助字偏浅" not in ev[-1]["event"]:
    ev[-1]["event"] += " gl-1-02 初版页眉辅助字 #A9B9B7 偏浅，已改 #7A948F 并仅重跑渲染，SHA 更新。"
se.write_text(json.dumps(ev, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

md = BASE / "文件存储与网盘归档台账_v1.md"
t = md.read_text(encoding="utf-8")
t = t.replace("（292.33 s，36,140,682 B）", "（292.33 s，36,078,458 B，辅助字提亮后重渲）")
md.write_text(t, encoding="utf-8")
print("ok")
