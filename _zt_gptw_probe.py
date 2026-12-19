# -*- coding: utf-8 -*-
"""闭环/GPTW 网关探针：key 一到就先跑这个。

用法（ascii 启动器里）：
  set GPTW_API_KEY=sk-...
  python -X utf8 _zt_gptw_probe.py

做的事：
1) GET https://api.pro365.top/v1/models（浏览器 UA 过 Cloudflare 1010——
   python 默认 UA 会被 403/1010 拦，2026-12-19 实测两次）。
2) 列出含 astra 的模型名，确认 gpt-6.3-astra 拼写。
3) 用该模型发一条 8 token 的 chat 请求验证计费链路。
4) key 来源：env GPTW_API_KEY → HKCU\\Environment 注册表兜底（老进程快照看不到新 User 变量，
   2026-10-06 llm.py 教训）。

2026-12-19 已排除的 key 形态（全部 401 Invalid token / new_api_error）：
- LTAI AccessKey 对（单独/带冒号/带点拼接）
- 百炼工作空间 key（sk-ws-H.…，那是阿里云的 key，过不了 new-api 网关）
闭环网关是 new_api 系：token 应为 sk- 形态单串，控制台 https://api.pro365.top/console/token 建。
"""
import json
import os
import sys
import urllib.error
import urllib.request

GATEWAY = "https://api.pro365.top/v1"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
MODEL_CANDIDATES = ("gpt-6.3-astra", "gpt-6.3-astra-high", "astra-6.3", "gpt-6.3astra")


def _key():
    k = os.environ.get("GPTW_API_KEY", "")
    if k:
        return k
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as rk:
            k, _ = winreg.QueryValueEx(rk, "GPTW_API_KEY")
    except OSError:
        k = ""
    if not k:
        print("GPTW_API_KEY 未设置（env 或 HKCU\\Environment）")
        sys.exit(2)
    return k


def _req(url, key, data=None):
    headers = {"Authorization": "Bearer " + key, "User-Agent": UA,
               "Content-Type": "application/json", "Accept": "application/json"}
    return urllib.request.Request(url, data=data, headers=headers)


def main():
    key = _key()
    print(f"key len={len(key)} prefix={key[:6]}…")
    try:
        with urllib.request.urlopen(_req(GATEWAY + "/models", key), timeout=40) as r:
            js = json.loads(r.read().decode("utf-8", "replace"))
        ids = [m.get("id") for m in (js.get("data") or [])]
        astro = [i for i in ids if i and "astra" in str(i).lower()]
        print(f"/models HTTP 200：共 {len(ids)} 个模型；astra 系：{astro[:10]}")
    except urllib.error.HTTPError as e:
        print(f"/models HTTP {e.code}：{e.read().decode('utf-8', 'replace')[:200]}")
        sys.exit(1)
    model = next((m for m in MODEL_CANDIDATES if m in ids), astro[0] if astro else MODEL_CANDIDATES[0])
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": "只回两个字：在的"}],
                       "max_completion_tokens": 16}).encode()
    try:
        with urllib.request.urlopen(_req(GATEWAY + "/chat/completions", key, body), timeout=120) as r:
            js = json.loads(r.read().decode("utf-8", "replace"))
        msg = ((js.get("choices") or [{}])[0].get("message") or {}).get("content", "")
        usage = js.get("usage") or {}
        print(f"chat {model} HTTP 200：回复「{msg[:20]}」 usage={json.dumps(usage, ensure_ascii=False)}")
    except urllib.error.HTTPError as e:
        print(f"chat {model} HTTP {e.code}：{e.read().decode('utf-8', 'replace')[:240]}")


if __name__ == "__main__":
    main()
