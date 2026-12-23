# -*- coding: utf-8 -*-
"""dhz-c2-05 视频课件生成器（z 方法）：gpt 直连 codex 8080 gpt-6.3-astra 高推理。
用法: python generate.py                       # 首轮 codegen（需先有 audio/timing_dhz-c2-05.json）
      python generate.py repair "错误清单..."  # 修复轮（把 code/index.html + 错误交给 astra）
"""
import sys, os, json, time, re

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(BASE))          # 103 项目根
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import llm  # 103 产线：astra = codex 代理 8080 gpt-6.3-astra

TITLE = "dhz-c2-05"
TIMING = os.path.join(ROOT, "audio", f"timing_{TITLE}.json")
LEDGER = os.path.join(BASE, "token_ledger.jsonl")
CODE_DIR = os.path.join(BASE, "code")
os.makedirs(CODE_DIR, exist_ok=True)


def log_token(stage: str, usage: dict, elapsed: float, note: str = ""):
    rec = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "stage": stage,
        "model": "gpt-6.3-astra (codex 8080 gpt-direct, effort=high)",
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
        "total_tokens": usage.get("total_tokens"),
        "elapsed_s": round(elapsed, 1),
        "note": note,
    }
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("TOKEN:", json.dumps(rec, ensure_ascii=False))


def strip_fences(text: str) -> str:
    t = text.strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-zA-Z]*\s*\n", "", t)
        t = re.sub(r"\n```\s*$", "", t)
    return t.strip() + "\n"


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "codegen"
    prompt = open(os.path.join(BASE, "design_prompt.md"), encoding="utf-8").read()

    if mode == "codegen":
        tm = json.load(open(TIMING, encoding="utf-8"))
        starts = [round(x, 3) for x in tm["starts"]] + [tm["total"]]
        prompt = prompt.replace("__NARR_STARTS__", json.dumps(starts))
        prompt = prompt.replace("__TOTAL__", str(tm["total"]))
        print(f"timing: total={tm['total']}s  starts(n+1)={len(starts)}", flush=True)
        messages = [{"role": "user", "content": prompt}]
        stage = "codegen"
    elif mode == "repair":
        errors = sys.argv[2] if len(sys.argv) > 2 else ""
        cur = open(os.path.join(CODE_DIR, "index.html"), encoding="utf-8").read()
        messages = [
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": cur},
            {"role": "user", "content": (
                "你上一版渲染代码经自动检查与人工审看发现问题。只修下列问题，保留其余画面、时序与构图不变。\n"
                "仍然只输出完整 HTML（<!doctype html> 到 </html>），不要解释。\n\n"
                "问题清单：\n" + errors)},
        ]
        stage = "repair"
    else:
        raise SystemExit("unknown mode: " + mode)

    print(f"[{time.strftime('%H:%M:%S')}] calling astra ({stage}) ...", flush=True)
    t0 = time.time()
    out, usage = llm.call("astra", messages, effort="high", max_tokens=131072)
    elapsed = time.time() - t0
    code = strip_fences(out)
    print(f"[{time.strftime('%H:%M:%S')}] done in {elapsed:.0f}s, {len(code)} chars", flush=True)

    with open(os.path.join(CODE_DIR, "index.html"), "w", encoding="utf-8", newline="") as f:
        f.write(code)
    print("saved:", os.path.join(CODE_DIR, "index.html"))
    log_token(stage, usage or {}, elapsed, f"{len(code)} chars")


if __name__ == "__main__":
    main()
