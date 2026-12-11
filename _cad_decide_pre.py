# _cad_decide_pre.py — TTS 欠费期间预烤 cad-3-02 的 decide 阶段（只依赖 storyboard+topic+profile）
# 逻辑逐字镜像 pipeline/produce.py 的 decide 块（两步决策：自由规划→菜单匹配）
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from pipeline import llm, prompts, profile as prof_mod  # noqa: E402

wd = ROOT / "runs" / "cad-3-02"
topic = (wd / "topic-cad-3-02.md").read_text(encoding="utf-8")
sb = (wd / "storyboard.md").read_text(encoding="utf-8")
prof = prof_mod.load(ROOT / "profiles" / "cad.profile.yaml")

dec_path = wd / "decision.json"
if dec_path.exists():
    print("decision.json 已存在，跳过")
    raise SystemExit(0)

steps = prompts.decision_prompts(topic, sb, prof, blind=False)
plan_free, _ = llm.call("sol", steps[0], think="on", effort="high")
(wd / "decision_stepA.md").write_text(plan_free, encoding="utf-8")
print("stepA 落盘", len(plan_free), "chars")

steps = prompts.decision_prompts(topic, sb, prof, blind=False, visual_plan=plan_free)
raw, _ = llm.call("sol", steps[1], think="on", effort="high")
m = re.search(r"\{.*\}", raw, re.S)
decision = json.loads(m.group(0)) if m else {"backend": prof["backend"]["preferred"] or "WEB_2D",
                                             "reason": "fallback(决策解析失败)", "alternative": None,
                                             "risk": None, "why_not": {}}
dec_path.write_text(json.dumps(decision, ensure_ascii=False, indent=2), encoding="utf-8")
print("decision.json:", json.dumps({k: decision.get(k) for k in ("backend", "reason", "alternative")}, ensure_ascii=False)[:300])
