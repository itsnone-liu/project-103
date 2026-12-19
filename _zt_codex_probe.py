# -*- coding: utf-8 -*-
"""_zt_codex_probe.py — codex 代理（127.0.0.1:8080）微型/中型 chat 探针（零 key 明文）。
用途：502 "Streaming POST failed" 时区分上游全挂 vs 大 prompt 问题。
"""
import json
import os
import sys
import time
import urllib.request
import urllib.error
import winreg


def regkey(name):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return os.environ.get(name, "")


K = regkey("CODEX_PROXY_API_KEY")
URL = "http://127.0.0.1:8080/v1/chat/completions"


def chat(label, messages, max_tokens=16, effort=None):
    payload = {"model": "gpt-6.3-astra", "messages": messages, "max_tokens": max_tokens}
    if effort:
        payload["reasoning_effort"] = effort
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(),
                                 headers={"Authorization": "Bearer " + K,
                                          "Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            js = json.loads(r.read())
            msg = js["choices"][0]["message"]
            usage = js.get("usage", {})
            print(f"[{label}] HTTP {r.status} {time.time()-t0:.1f}s "
                  f"finish={js['choices'][0].get('finish_reason')} "
                  f"content={str(msg.get('content'))[:60]!r} "
                  f"usage={usage.get('prompt_tokens')}/{usage.get('completion_tokens')}")
            return True
    except urllib.error.HTTPError as e:
        print(f"[{label}] HTTP {e.code} {time.time()-t0:.1f}s {e.read().decode('utf-8','replace')[:150]}")
        return False
    except Exception as e:
        print(f"[{label}] ERR {time.time()-t0:.1f}s {type(e).__name__}: {str(e)[:120]}")
        return False


if chat("tiny", [{"role": "user", "content": "回复两个字：在的"}]):
    chat("medium", [{"role": "user", "content": "数到二十，用中文逗号分隔。"}], max_tokens=64)
    if "--big" in sys.argv:
        chat("big~20K", [{"role": "user", "content": "制图规范复习：" + ("建筑剖面图按剖切位置分为全剖面和半剖面。" * 160) + "\n请用一句话总结上文主旨。"}],
             max_tokens=128, effort="high")
