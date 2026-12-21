# -*- coding: utf-8 -*-
"""_mz_probe_sol.py — 开工探活：codex 代理 127.0.0.1:8080 / gpt-6.2-sol / effort=high。"""
import sys, time
sys.path.insert(0, r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
from pipeline.llm import call  # noqa: E402

t0 = time.time()
c, m = call("sol", [{"role": "user", "content": "只回复两个字：就绪"}], effort="high", max_tokens=64)
print("secs:", round(time.time() - t0, 1), "| content:", repr(c[:80]), "| finish:", m.get("finish"), "| usage:", m.get("usage"))
