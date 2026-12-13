# -*- coding: utf-8 -*-
"""_add_astra_model.py — 把 astra 6.3 接进 llm.py ENDPOINTS 与 produce.py 的 --model 选项"""
from pathlib import Path

p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\pipeline\llm.py")
t = p.read_text(encoding="utf-8")
anchor = '    "opus":  ("https://llmapi.pro/v1/chat/completions", "LMAPI_RELAY_KEY", "claude-opus-5-5"),\n'
assert anchor in t and '"astra"' not in t
add = (
    "    # 2026-12-13 接入：astra 6.3（GPT-6.3 Astra，codex 代理同一 key）。实测：/v1/models 含 gpt-6.3-astra；\n"
    "    # reasoning_effort=high 生效（codegen 1,658 reasoning tokens／134 s，low 38 s）；max_tokens=131072 接受；\n"
    '    # llmapi.pro 侧同模型亦通（51 模型清单含 gpt-6.3-astra），可作备份口。\n'
    '    "astra": ("http://127.0.0.1:8080/v1/chat/completions", "CODEX_PROXY_API_KEY", "gpt-6.3-astra"),\n'
)
p.write_text(t.replace(anchor, anchor + add), encoding="utf-8")

p2 = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\pipeline\produce.py")
t2 = p2.read_text(encoding="utf-8")
t2 = t2.replace('{luna,sol,glm,ds,grok,m4,opus}', '{luna,sol,glm,ds,grok,m4,opus,astra}')
t2 = t2.replace('"luna", "sol", "glm", "ds", "grok", "m4", "opus"', '"luna", "sol", "glm", "ds", "grok", "m4", "opus", "astra"')
p2.write_text(t2, encoding="utf-8")
print("produce.py 含 astra:", '"astra"' in t2)
