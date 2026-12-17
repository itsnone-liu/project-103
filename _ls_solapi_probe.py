# -*- coding: utf-8 -*-
"""_ls_solapi_probe.py — 探测 llmapi.pro 的 solapi 端点（高推理）是否可用与延迟"""
import sys, time
sys.path.insert(0, r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
from pipeline import llm

t0 = time.time()
out, meta = llm.call("solapi", [{"role": "user", "content": "只回答两个字：可用"}], think="on", effort="high")
print("elapsed %.1fs" % (time.time() - t0))
print("usage:", meta.get("usage"))
print("out:", (out or "").strip()[:120])
