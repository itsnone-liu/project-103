# -*- coding: utf-8 -*-
"""isd3 互动课件生成器：gpt 直连（codex 代理 8080）gpt-6.3-astra 高推理。
用法: python generate.py            # 首轮 codegen
      python generate.py repair "错误清单..."   # 修复轮（把 src/show.html + 错误交给 astra）
"""
import sys, os, json, time, re

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\qjcNetDiskDownload\deepseek-harness\project\103\pipeline")
import llm  # 103 产线：astra = codex 代理 8080 gpt-6.3-astra

LEDGER = os.path.join(BASE, "token_ledger.jsonl")
SRC_DIR = os.path.join(BASE, "src")
os.makedirs(SRC_DIR, exist_ok=True)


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


def save_src(code: str, tag: str) -> str:
    path = os.path.join(SRC_DIR, f"show_{tag}.html")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(code)
    return path


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "codegen"
    prompt_path = os.path.join(BASE, "design_prompt.md")
    prompt = open(prompt_path, encoding="utf-8").read()

    if mode == "codegen":
        messages = [{"role": "user", "content": prompt}]
        stage = "codegen"
    elif mode == "repair":
        errors = sys.argv[2] if len(sys.argv) > 2 else ""
        cur = open(os.path.join(SRC_DIR, "show.html"), encoding="utf-8").read()
        messages = [
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": cur},
            {"role": "user", "content": (
                "你上一版作品经自动检查发现问题。只修下列问题，保留其余画面、时序与操作不变。\n"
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

    path = save_src(code, stage)
    live = os.path.join(SRC_DIR, "show.html")
    with open(live, "w", encoding="utf-8", newline="") as f:
        f.write(code)
    print("saved:", path, "and", live)
    log_token(stage, usage or {}, elapsed, f"{len(code)} chars")


if __name__ == "__main__":
    main()
