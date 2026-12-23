# -*- coding: utf-8 -*-
"""dhzb-c2-05（B 版：内容全由模型创作）stage 驱动。
用法: python generate_b.py stage1            # 写口播稿+分镜
      python generate_b.py trim "反馈..."    # 口播稿回炉（时长门禁不满足时）
      python generate_b.py codegen           # 设计+渲染代码（注入 narr_starts）
      python generate_b.py repair "问题清单" # 修复轮
"""
import sys, os, json, time, re

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(BASE))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import llm

TITLE = "dhzb-c2-05"
TIMING = os.path.join(ROOT, "audio", f"timing_{TITLE}.json")
LEDGER = os.path.join(BASE, "token_ledger.jsonl")
CODE_DIR = os.path.join(BASE, "code")
SB = os.path.join(BASE, "storyboard.md")
os.makedirs(CODE_DIR, exist_ok=True)


def log_token(stage, usage, elapsed, note=""):
    rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "stage": stage,
           "model": "gpt-6.3-astra (codex 8080 gpt-direct, effort=high)",
           "prompt_tokens": usage.get("prompt_tokens"),
           "completion_tokens": usage.get("completion_tokens"),
           "total_tokens": usage.get("total_tokens"),
           "elapsed_s": round(elapsed, 1), "note": note}
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("TOKEN:", json.dumps(rec, ensure_ascii=False))


def call(prompt, stage, note=""):
    msgs = prompt if isinstance(prompt, list) else [{"role": "user", "content": prompt}]
    print(f"[{time.strftime('%H:%M:%S')}] astra {stage} ...", flush=True)
    t0 = time.time()
    out, usage = llm.call("astra", msgs, effort="high", max_tokens=131072)
    elapsed = time.time() - t0
    code = strip_fences(out)
    print(f"[{time.strftime('%H:%M:%S')}] done {elapsed:.0f}s, {len(code)} chars", flush=True)
    log_token(stage, usage or {}, elapsed, note)
    return code


def strip_fences(text):
    t = text.strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-zA-Z]*\s*\n", "", t)
        t = re.sub(r"\n```\s*$", "", t)
    return t.strip() + "\n"


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "stage1"
    if mode == "stage1":
        prompt = open(os.path.join(BASE, "prompt_stage1.md"), encoding="utf-8").read()
        prompt = prompt.replace("__SEC25__",
            open(r"D:\AI-Teaching-Assistant\.tmp_103_readers\dhz_sec25.txt",
                 encoding="utf-8").read())
        out = call(prompt, "stage1-storyboard")
        open(SB, "w", encoding="utf-8", newline="").write(out)
        print("saved:", SB)
    elif mode == "trim":
        feedback = sys.argv[2]
        cur = open(SB, encoding="utf-8").read()
        p1 = open(os.path.join(BASE, "prompt_stage1.md"), encoding="utf-8").read()
        p1 = p1.replace("__SEC25__",
            open(r"D:\AI-Teaching-Assistant\.tmp_103_readers\dhz_sec25.txt",
                 encoding="utf-8").read())
        out = call(p1 + "\n\n## 上一版口播稿（按反馈修改后完整重发）\n\n" + cur +
                   "\n\n## 反馈\n\n" + feedback, "stage1-trim")
        open(SB, "w", encoding="utf-8", newline="").write(out)
        print("saved:", SB)
    elif mode == "codegen":
        tm = json.load(open(TIMING, encoding="utf-8"))
        starts = [round(x, 3) for x in tm["starts"]] + [tm["total"]]
        sb = open(SB, encoding="utf-8").read()
        contract = open(os.path.join(BASE, "prompt_contract.md"), encoding="utf-8").read()
        contract = contract.replace("__NARR_STARTS__", json.dumps(starts)) \
                           .replace("__TOTAL__", str(tm["total"]))
        out = call(contract + "\n\n## 你自己写的口播稿与分镜（你的画面设计按此实现）\n\n" + sb,
                   "codegen", f"total={tm['total']}s")
        tag = time.strftime("%H%M%S")
        open(os.path.join(BASE, f"src_codegen_{tag}.html"), "w", encoding="utf-8", newline="").write(out)
        open(os.path.join(CODE_DIR, "index.html"), "w", encoding="utf-8", newline="").write(out)
        print("saved:", os.path.join(CODE_DIR, "index.html"), "backup: src_codegen_%s.html" % tag)
    elif mode == "repair":
        errors = sys.argv[2]
        if os.path.isfile(errors):
            errors = open(errors, encoding="utf-8").read()
        cur = open(os.path.join(CODE_DIR, "index.html"), encoding="utf-8").read()
        contract = open(os.path.join(BASE, "prompt_contract.md"), encoding="utf-8").read()
        tm = json.load(open(TIMING, encoding="utf-8"))
        starts = [round(x, 3) for x in tm["starts"]] + [tm["total"]]
        contract = contract.replace("__NARR_STARTS__", json.dumps(starts)) \
                           .replace("__TOTAL__", str(tm["total"]))
        sb = open(SB, encoding="utf-8").read()
        out = call(
            [{"role": "user", "content": contract +
              "\n\n## 你自己写的口播稿与分镜（验收单在此）\n\n" + sb},
             {"role": "assistant", "content": cur},
             {"role": "user", "content":
              "你上一版渲染代码经检查与你的验收单有差距。只修问题清单所列，"
              "其余画面、时序与构图保持不变。仍然只输出完整 HTML 单文件。\n\n"
              "问题清单：\n" + errors}],
            "repair")
        tag = time.strftime("%H%M%S")
        open(os.path.join(BASE, f"src_repair_{tag}.html"), "w", encoding="utf-8", newline="").write(out)
        open(os.path.join(CODE_DIR, "index.html"), "w", encoding="utf-8", newline="").write(out)
        print("saved:", os.path.join(CODE_DIR, "index.html"), "backup: src_repair_%s.html" % tag)
    else:
        raise SystemExit("unknown mode: " + mode)


if __name__ == "__main__":
    main()
