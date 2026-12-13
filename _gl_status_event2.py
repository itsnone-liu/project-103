# -*- coding: utf-8 -*-
"""_gl_status_event2.py — 追加「公网 8861 挂起已修＋画廊守护」事件（保持 2 空格缩进）"""
import json
import pathlib

p = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\_labs\status_events.json")
raw = p.read_text(encoding="utf-8").rstrip()
assert raw.endswith("]")
ev = {
    "time": "2026-12-13",
    "event": ("画廊公网 8861 挂起故障定位并修复：rainyun VPS 199.68.217.229:8861 转发到用户态 "
              "tailscale 节点 100.74.238.39，而该 tailscaled 依赖的本地 CONNECT 代理 "
              "127.0.0.1:8899 已退出→节点 offline（last seen 2d），外部表现为 TCP 可连、"
              "HTTP 0 字节挂起（8862 则 502）。重跑 _start_tailscale_gallery.ps1 拉起代理后节点恢复，"
              "check-host 保加利亚/美国节点实测 /glv.html 与 /gcv.html 均 HTTP 200（约 1.0—1.2 s）。"
              "新增 _gallery_guard.ps1＋计划任务「103 Gallery Guard」（每 5 分钟检查 8899/节点/8861，"
              "必要时自动重启），Last Result=0；_tailscale_ops.md 补故障对照与本次复盘。"),
    "scope": "103/画廊/网络",
}
block = ",\n" + json.dumps(ev, ensure_ascii=False, indent=2).replace("\n", "\n  ")
new = raw[:-1].rstrip() + block + "\n]\n"
json.loads(new)
p.write_text(new, encoding="utf-8")
print("ok, events=", len(json.loads(new)))
