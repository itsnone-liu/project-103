# -*- coding: utf-8 -*-
"""_zt_key_probe2.py — 语音 key 全端点复测 + gptw 域名变体探测（2026-12-20）。

背景：用户重贴旧 sk-ws 串（称百炼按量付费语音 key，与原语音 key 同调用方式）。
已测（2026-12-20）：主站即时/60s 重试/国际站三路全 401 InvalidApiKey（=服务端仍禁用）；
gptw.top 502、api.gptw.top 无 DNS——闭环网关唯一可用域名 = api.pro365.top。

密钥一律从环境变量读（ZT_PROBE_SK_WS / ZT_PROBE_LTAI_A / ZT_PROBE_LTAI_B），
**本文件不得写入任何 key 明文**（2026-12-20 教训：写死 key 的 commit 会被 GitHub
密钥扫描 GH013 拒推）。用例：
  $env:ZT_PROBE_SK_WS='sk-ws-...'; python -X utf8 _zt_key_probe2.py
"""
import json
import os
import time
import urllib.request
import urllib.error

SK_WS = os.environ.get("ZT_PROBE_SK_WS", "")
LTAI_A = os.environ.get("ZT_PROBE_LTAI_A", "")
LTAI_B = os.environ.get("ZT_PROBE_LTAI_B", "")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def post_tts(url, key):
    body = json.dumps({"model": "cosyvoice-v2", "input": {"text": "复测。", "voice": "longxiaochun_v2",
                       "format": "mp3", "sample_rate": 24000}}).encode()
    req = urllib.request.Request(url, data=body, headers={
        "Authorization": "Bearer " + key, "Content-Type": "application/json", "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            js = json.loads(r.read())
            return f"HTTP {r.status} audio_url={bool(((js.get('output') or {}).get('audio') or {}).get('url'))}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code} {e.read().decode('utf-8', 'replace')[:160]}"
    except Exception as e:
        return f"ERR {type(e).__name__}: {str(e)[:120]}"


def get_models(url, key):
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + key, "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            txt = r.read().decode("utf-8", "replace")
            return f"HTTP {r.status} len={len(txt)} models~{txt.count(chr(34) + 'id' + chr(34))} head={txt[:120]}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code} {e.read().decode('utf-8', 'replace')[:160]}"
    except Exception as e:
        return f"ERR {type(e).__name__}: {str(e)[:120]}"


TTS_CN = "https://dashscope.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer"
TTS_INTL = "https://dashscope-intl.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer"

if not SK_WS:
    print("ZT_PROBE_SK_WS 未设置——语音 key 复测跳过（用 $env:ZT_PROBE_SK_WS 传入）")
else:
    print("[1] 主站即时复测:", post_tts(TTS_CN, SK_WS))
    print("[2] 国际站:", post_tts(TTS_INTL, SK_WS))
    print("[3] 等待 60s 排除传播延迟...")
    time.sleep(60)
    print("[4] 主站 60s 后重试:", post_tts(TTS_CN, SK_WS))

print("\n--- gptw 域名变体（视频线线索；Bearer + 浏览器 UA）---")
for host in ["https://api.pro365.top", "https://gptw.top", "https://api.gptw.top"]:
    for label, k in [("sk-ws", SK_WS), ("LTAI_A", LTAI_A)]:
        if not k:
            print(f"{host}/v1/models [{label}]: (未设置，跳过)")
            continue
        print(f"{host}/v1/models [{label}]:", get_models(f"{host}/v1/models", k))
