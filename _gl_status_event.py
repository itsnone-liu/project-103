# -*- coding: utf-8 -*-
"""_gl_status_event.py — 以原格式（2 空格缩进）在 status_events.json 末尾追加一条事件"""
import json
import pathlib

p = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\_labs\status_events.json")
t = p.read_text(encoding="utf-8").rstrip()
assert t.endswith("]")
ev = {
    "time": "2026-12-13",
    "event": ("设计概论视频线立项＋种子 1：分段方案 v1（62 段＝绪论 1＋21 章 59＋案例 2，"
              "按教材 275,349 字权重分配，ch10/ch11 各 5 段）＋参考库 v1（282 条图注分章盘点）＋"
              "profiles/gl.profile.yaml＋pipeline 接入 astra 6.3；种子 gl-1-01 出片 308.62 s/"
              "53,997,538 B/54 句，QA PASS、0 空白帧，教材图 1-1 对证在位；7 件归档 "
              "/apps/ss2archive/103/设计概论/视频课件/，远端字节核对一致。"),
    "scope": "103 视频线/设计概论",
}
block = ",\n" + json.dumps(ev, ensure_ascii=False, indent=2).replace("\n", "\n  ")
new = t[:-1].rstrip() + block + "\n]\n"
json.loads(new)  # 语法自检
p.write_text(new, encoding="utf-8")
print("appended; total events:", len(json.loads(new)))
