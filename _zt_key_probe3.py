# -*- coding: utf-8 -*-
"""_zt_key_probe3.py — 2026-12-20 用户澄清后重定向：
1) gptw 不存在（用户打错字）→ 视频口 = gpt 直连 astra6.3。本项目两条现成通路探活：
   codex 代理 127.0.0.1:8080（CODEX_PROXY_API_KEY）与 llmapi.pro（LMAPI_RELAY_KEY），
   验 /v1/models 是否含 gpt-6.3-astra。
2) 用户称按量付费 sk-ws key 刚创建——先测 compatible-mode /v1/models（验 key 本体有效性，
   与 TTS 服务无关），再重测 TTS 端点（排除新建 key 的传播延迟）。
密钥一律注册表/env 读取，本文件零明文（GH013 教训）。
"""
import json
import os
import time
import urllib.request
import urllib.error
import winreg

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def regkey(name):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return os.environ.get(name, "")


def get_models(url, key, ua=True):
    headers = {"Authorization": "Bearer " + key}
    if ua:
        headers["User-Agent"] = UA
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            txt = r.read().decode("utf-8", "replace")
            try:
                ids = [m.get("id") for m in json.loads(txt).get("data", [])]
                hit = [i for i in ids if i and "astra" in str(i).lower()]
                return f"HTTP {r.status} models={len(ids)} astra命中={hit}"
            except Exception:
                return f"HTTP {r.status} len={len(txt)} head={txt[:150]}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code} {e.read().decode('utf-8', 'replace')[:150]}"
    except Exception as e:
        return f"ERR {type(e).__name__}: {str(e)[:110]}"


def post_tts(key):
    body = json.dumps({"model": "cosyvoice-v2", "input": {"text": "复测。", "voice": "longxiaochun_v2",
                       "format": "mp3", "sample_rate": 24000}}).encode()
    req = urllib.request.Request(
        "https://dashscope.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer",
        data=body, headers={"Authorization": "Bearer " + key,
                            "Content-Type": "application/json", "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            js = json.loads(r.read())
            return f"HTTP {r.status} audio_url={bool(((js.get('output') or {}).get('audio') or {}).get('url'))}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code} {e.read().decode('utf-8', 'replace')[:150]}"
    except Exception as e:
        return f"ERR {type(e).__name__}: {str(e)[:110]}"


SK_WS = os.environ.get("ZT_PROBE_SK_WS", "")
CPK = regkey("CODEX_PROXY_API_KEY")
LMK = regkey("LMAPI_RELAY_KEY")

print("[codex代理 8080]:", get_models("http://127.0.0.1:8080/v1/models", CPK, ua=False))
print("[llmapi.pro]:", get_models("https://llmapi.pro/v1/models", LMK))
if SK_WS:
    print("[sk-ws→compatible-mode key本体]:",
          get_models("https://dashscope.aliyuncs.com/compatible-mode/v1/models", SK_WS))
    print("[sk-ws→TTS 即时]:", post_tts(SK_WS))
    print("等待 90s（新建 key 传播）...")
    time.sleep(90)
    print("[sk-ws→TTS 90s后]:", post_tts(SK_WS))
else:
    print("ZT_PROBE_SK_WS 未设置（$env:ZT_PROBE_SK_WS 传入后重跑）")
