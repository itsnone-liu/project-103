"""llm.py — 统一模型调用层（luna / glm），沉淀 Case D 全部调用教训。

教训（KP-004）：glm coding 端点大 prompt 代码任务 thinking 会烧穿 65536
（reasoning_effort / thinking.budget_tokens 均无效）；已验证缓解=瘦身 prompt +
thinking disabled；slim+thinking-on 是首选待验组合（GLM_THINK=on 强制）。
1308（5h 窗口）→ 睡 900s；429/5xx → 75s；传输错误 → 60s。绝不盲连发。
"""
from __future__ import annotations
import json, os, time, urllib.request, urllib.error
from pathlib import Path

ENDPOINTS = {
    # codex 代理两个模型共用一个 key：用户注册表实测只有 CODEX_PROXY_API_KEY
    # （LUNA_API_KEY 从未设置——2026-10-10 修正，此前 401 的根因）
    "luna": ("http://127.0.0.1:8080/v1/chat/completions", "CODEX_PROXY_API_KEY", "gpt-6-luna"),
    "sol":  ("http://127.0.0.1:8080/v1/chat/completions", "CODEX_PROXY_API_KEY", "gpt-6.2-sol"),  # 2026-11-18 用户令：sol高推理→sol-6.2
    # 2026-12-14 接入：llmapi.pro 中转 gpt-6.2-sol（用户令“用 llmapi 的 sol 高推理做 B3”）。
    # /v1/models 51 个含 gpt-6.2-sol；OpenAI 兼容 chat completions；reasoning_effort=high 透传。
    "solapi": ("https://llmapi.pro/v1/chat/completions", "LMAPI_RELAY_KEY", "gpt-6.2-sol"),
    "sol61": ("http://127.0.0.1:8080/v1/chat/completions", "CODEX_PROXY_API_KEY", "gpt-6.1-sol"),  # 旧版回滚口
    "glm":  ("https://open.bigmodel.cn/api/coding/paas/v4/chat/completions", "GLM_API_KEY", "glm-5.3"),
    # 2026-11-05 接入：bailian-ds 走本地 moderation-shim 17845（SSE 强制流式，见 _post）。
    # thinking 语义（deepseek 方言）：默认开；{"thinking":{"type":"disabled"}} 关。
    # v4-pro 实测：think on 55s/4.6k reasoning；off 4s。小 max_tokens 会被 reasoning 吃空（finish=length, content=""）。
    "ds":    ("http://127.0.0.1:17845/v1/chat/completions", "BAILIAN_TOKEN_PLAN_API_KEY", "deepseek-v4-pro"),
    # 2026-11-05 接入：Grok 订阅（Grok Build OAuth）走桥仓 grok-gateway 17847（流式透传，
    # reasoning_content 与 GLM 同名字段，_post 聚合器已兼容）。网关管理 token 刷新，这里只管 Bearer。
    # 协议/五项验证 2026-11-05 8/8 过（流式/tool_calls/多轮/取消/错误）。
    "grok":  ("http://127.0.0.1:17847/v1/chat/completions", "GROK_GATEWAY_TOKEN", "grok-4.7"),
    # 2026-12-05 接入：MiniMax 订阅（M Plan）M4——用户令"下面还没进行的视频用 M4 替换 sol high"。
    # OpenAI 兼容形状实测三端点通；reasoning_effort 接受（M4 effort 档＝思考深度）；think 参数无方言忽略。
    "m4":    ("https://api.minimax.chat/v1/chat/completions", "MINIMAX_API_KEY", "MiniMax-M4"),
    # 2026-12-07 接入：llmapi.pro 中转 claude-opus-5-5（用户令"opus5.5 做 B1 头两个视频"）。
    # OpenAI 兼容形状实测三验：/v1/models 50 模型含 claude-opus-5-5；chat 补全通；
    # reasoning_effort=high 直通不拒；max_tokens=65536 接受。key=用户级 LMAPI_RELAY_KEY。
    "opus":  ("https://llmapi.pro/v1/chat/completions", "LMAPI_RELAY_KEY", "claude-opus-5-5"),
    # 2026-12-13 接入：astra 6.3（GPT-6.3 Astra，codex 代理同一 key）。实测：/v1/models 含 gpt-6.3-astra；
    # reasoning_effort=high 生效（codegen 1,658 reasoning tokens／134 s，low 38 s）；max_tokens=131072 接受；
    # llmapi.pro 侧同模型亦通（51 模型清单含 gpt-6.3-astra），可作备份口。
    "astra": ("http://127.0.0.1:8080/v1/chat/completions", "CODEX_PROXY_API_KEY", "gpt-6.3-astra"),
    # 2026-12-17 接入：llmapi.pro 直连 gpt-6.3-astra（用户令"astra6.3 要用 llmapi 的"——模型制作配图产线走此口，不走 codex 代理）。
    "astra_llmapi": ("https://llmapi.pro/v1/chat/completions", "LMAPI_RELAY_KEY", "gpt-6.3-astra"),
    # 2026-12-20 接入：GPTW（gptw.top）聚合网关 api.pro365.top 直连 gpt-6.3-astra（用户令
    # "专业制图视频种子用 gptw 直连的 astra6.3"——不走 codex 代理、不走 llmapi 中继）。
    # 网关 401 无 key 实测（2026-12-20），服务在线；OpenAI 兼容 /v1/chat/completions；
    # 模型名以 /v1/models 实测为准（key 到位后须先验清单含 gpt-6.3-astra 再跑批）。
    "astra_gptw": ("https://api.pro365.top/v1/chat/completions", "GPTW_API_KEY", "gpt-6.3-astra"),
}


def _key_for(key_env: str) -> str:
    """环境变量优先；缺失时从用户注册表兜底（harness pwsh 不继承 User env——
    2026-10-06 教训：空 Bearer 报的也是 401"令牌已过期或验证不正确"，勿误诊为 key 失效）。"""
    k = os.environ.get(key_env, "")
    if k:
        return k
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as rk:
            v, _ = winreg.QueryValueEx(rk, key_env)
            return v
    except OSError:
        return k


def _quota_event(model: str, body: str):
    """1308/上限事件落盘（2026-12-10 额度探针要求）：_labs/logs/quota_events.jsonl。
    只追加、吞异常——记录失败绝不影响主调用路径。"""
    try:
        p = Path(__file__).resolve().parent.parent / "_labs" / "logs" / "quota_events.jsonl"
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                                "kind": "1308", "model": model, "body": body[:300]},
                               ensure_ascii=False) + "\n")
    except Exception:
        pass


def _post(url: str, key: str, payload: dict, timeout: int = 2700):
    # 2026-10-12：sol 高峰期 codegen 实测逼近 1800s（41 课两次压线超时），提到 45min。
    headers = {"Authorization": "Bearer " + key, "Content-Type": "application/json"}
    if "api.pro365.top" in url:
        # 2026-12-20 实测：pro365（闭环网关）前置 Cloudflare 会拦 python 默认 UA（403 code 1010），
        # 换浏览器 UA 即过；其余端点不受影响，保持原样。
        headers["User-Agent"] = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                                 "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    if payload.get("stream"):
        # 垫片强制 SSE：聚合 delta 流 → 还原成非流式响应形状（2026-11-05 ds/mimo 接入）
        content, reasoning, finish, usage = [], [], "", {}
        for line in raw.decode("utf-8", "replace").splitlines():
            line = line.strip()
            if not line.startswith("data:"):
                continue
            p = line[5:].strip()
            if p in ("", "[DONE]"):
                continue
            try:
                d = json.loads(p)
            except Exception:
                continue
            if d.get("usage"):
                usage = d["usage"]
            for c in d.get("choices") or []:
                dl = c.get("delta") or {}
                if dl.get("content"):
                    content.append(dl["content"])
                if dl.get("reasoning_content"):
                    reasoning.append(dl["reasoning_content"])
                if c.get("finish_reason"):
                    finish = c["finish_reason"]
        return {"choices": [{"message": {"content": "".join(content),
                                         "reasoning_content": "".join(reasoning)},
                             "finish_reason": finish}],
                "usage": usage}
    return json.loads(raw)


def call(model: str, messages: list, *, max_tokens: int | None = None,
         temperature: float | None = None, effort: str | None = None,
         think: str | None = None) -> tuple[str, dict]:
    """返回 (content, usage)。think: None=环境默认 / 'on'|'off'|'budget' 逐调用覆盖。
    2026-10-06 实验矩阵（KP-004 定稿）：coding 端点代码任务 thinking 必烧穿（与 prompt
    大小无关，271tok 也烧）；通用端点有 low/high/max 旋钮但 coding key 无余额(1113)。
    → 生产=分相：storyboard/decide 开，codegen/repair 关。"""
    if max_tokens is None:
        max_tokens = int(os.environ.get("P103_MAX_TOKENS", "65536"))
    if model == "m4" and max_tokens < 131072:
        # 2026-12-06 教训（B5 ca1 实测）：M4 的 reasoning_tokens 计入 completion 额度，
        # codegen 21k 字符＋思考合计顶穿 65536 → 响应截断（缺 </html>/缺 renderFrame）。
        max_tokens = 131072
    url, key_env, model_id = ENDPOINTS[model]
    key = _key_for(key_env)
    payload = {"model": model_id, "messages": messages, "max_tokens": max_tokens}
    if temperature is not None:
        payload["temperature"] = temperature
    if model == "glm":
        # 2026-10-06 终局（官方 thinking 文档 + coding 端点实证）：
        # 顶层 reasoning_effort 在 Coding Plan 生效：5.3 档位 none/minimal/low→low, medium/high→high, xhigh/max→max
        # 实测 slim 代码任务：low=14.4k 推理后出内容✓, high=烧穿✗, 5.2+none=仍烧✗(文档与实现不符)
        policy = (think or os.environ.get("GLM_THINK", "off")).lower()
        if policy in ("on", "max"):
            pass  # 端点默认 = max 档（分镜/决策用，实测优秀）
        elif policy == "low":
            payload["reasoning_effort"] = "low"   # codegen 档：有思考且收敛
        else:
            payload["thinking"] = {"type": "disabled"}
    if model == "ds":
        payload["stream"] = True   # 垫片只收流式
        # 分相沿用：storyboard/decide(think='on') 开思考；codegen/repair('low'/'off') 关
        if (think or "on").lower() not in ("on", "max"):
            payload["thinking"] = {"type": "disabled"}
    if model == "grok":
        payload["stream"] = True   # 网关流式透传；长 codegen 保活 + 聚合器兼容 reasoning_content
    if model == "astra_llmapi":
        # 2026-12-20 修（xgt-3-03 种子实测）：llmapi 非流式整响应，codegen 高推理长生成
        # 42 min 无字节 → _post 读超时 2700s 触发 transport retry（全额重烧）。走 SSE 流式
        # 保活（垫片聚合 delta/usage，同 ds/grok 先例）；decide 两步已实测流式与非流式等价。
        payload["stream"] = True
    if effort and model in ("luna", "sol", "solapi", "m4", "opus", "astra", "astra_llmapi", "astra_gptw"):
        # 2026-12-20 修：astra_gptw 漏在白名单外，effort 会被静默丢掉（种子要求 astra6.3 高推理）
        payload["reasoning_effort"] = effort
    for attempt in range(6):
        try:
            d = _post(url, key, payload)
            content = (d.get("choices") or [{}])[0].get("message", {}).get("content") or ""
            meta = {"usage": d.get("usage", {}),
                    "finish": (d.get("choices") or [{}])[0].get("finish_reason", "")}
            if model == "glm" and meta["finish"] == "length" and not content.strip():
                meta["burnout"] = True   # 推理烧穿：上层不得再原样重试（额度意识）
            if not content.strip() and attempt < 3:
                # 网关偶发空流（grok流式聚合丢失等）：重试，不把空串交给上层解析
                print(f"[llm] empty content (finish={meta['finish']}) — retry {attempt + 1}")
                time.sleep(20); continue
            return content, meta
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:300]
            if "1113" in body or "余额不足" in body:
                raise RuntimeError("1113 余额不足/无资源包（该端点对此 key 不可用，不重试）") from e
            if "1210" in body:
                raise RuntimeError(f"1210 参数被拒（always-thinking 模型不吃该参数）: {body[:120]}") from e
            if e.code in (429, 500, 502, 503, 504):
                if "1308" in body or "上限" in body:
                    _quota_event(model, body)   # 事件先落盘（quota_guard 依据）
                    if os.environ.get("P1308_FAIL_FAST"):
                        # guard 模式：窗口已关就立即让路（默认 900s×6 内置重试会白烧 75min/卡）
                        raise RuntimeError(f"P1308_QUOTA_WINDOW_CLOSED: {body[:200]}") from e
                wait = 900 if "1308" in body or "上限" in body else 75   # 教训：1308 报文不含 quota 字样
                print(f"[llm] HTTP {e.code} {body[:80]} — sleep {wait}s")
                time.sleep(wait); continue
            if e.code == 401:
                raise RuntimeError(f"401 Unauthorized（key 失效/错误）: {body}") from e
            raise RuntimeError(f"HTTP {e.code}: {body}") from e
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            print(f"[llm] transport: {e} — sleep 60s"); time.sleep(60); continue
    raise RuntimeError(f"[llm] {model}: retries exhausted")
