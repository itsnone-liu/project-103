"""produce.py — v2 生产编排 CLI。

  python -m pipeline.produce <workdir> --topic <topic.md> [--model luna|sol|glm|ds|grok|m4]
       [--mode open|assisted|project-route] [--profile profiles/xxx.yaml]
       [--repair-rounds 1] [--blind-sample] [--stage <name>] [--dry-audio]

  模型定位（2026-12-07 用户定稿·二修，详见 knowledge/hard-facts/model-endpoints.md）：
  课件视频生产现役双模型＝sol 与 m4，均高推理、等位可换，适用范围含线上实践/
  章节测验等原 sol 承担的部分；sol＝批产现行默认（B1—B5 传送带实跑
  --model sol --effort high，2026-12-07 起本 CLI 缺省同步为该口径）；m4＝第二
  现役模型（调用方法与硬教训见 hard-facts 文档：max_tokens≥131072、契约宽容
  正则）；luna 历史上仅是未传参的技术缺省（批产不用）；glm/ds/grok 备用；
  opus 预留待接入。

阶段（产物落 workdir，断点续跑——产物存在即跳过）：
  storyboard → tts(timing) → decide(两步决策) → codegen → smoke →
  render → qa → repair(≤N) → mux → final
"""
from __future__ import annotations
import argparse, json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pipeline import llm, prompts, qa, profile as prof_mod          # noqa: E402
from pipeline.backends import smoke_gate                              # noqa: E402
from pipeline.adapters import web2d, manim                            # noqa: E402


def _sh(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    print("  $", " ".join(map(str, cmd[:8])), "..." if len(cmd) > 8 else "")
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", **kw)


def _record_usage(wd: Path, stage: str, meta: dict) -> None:
    """把每次 M4 调用的 usage 追加到 workdir，供交付 token 台账复核。"""
    try:
        rec = {"stage": stage, "usage": (meta or {}).get("usage", {}) or {},
               "finish": (meta or {}).get("finish", "")}
        with open(wd / "usage_ledger.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass


def parse_storyboard(text: str) -> dict:
    def sec(name):
        m = re.search(rf"##\s*{name}.*?\n(.*?)(?=\n##|\Z)", text, re.S)
        return m.group(1).strip() if m else ""
    narr = [ln.split(". ", 1)[1].strip() for ln in sec("Narration").splitlines() if re.match(r"\s*\d+\.", ln)]
    if not narr:
        raise ValueError("分镜缺 ## Narration 编号句")
    return {"narration": narr, "parameters": sec("Parameters"), "math_check": sec("Math-check"), "raw": text}


def _strip_burned_subtitles(code: str) -> str:
    """兜底清除 codegen 自带的画布字幕层（字幕只由 mux 的 .ass 烧入）。
    2026-12-15 实测 gpt-6.2-sol 会用 drawSubtitle + y=920 绕过 y>=930 静态门禁。"""
    if "drawSubtitle" not in code and "sentences[" not in code:
        return code
    # 删除 drawSubtitle 函数体（到下一个顶层 function 声明为止）
    code = re.sub(r"\n\s*function\s+drawSubtitle\b.*?(?=\n\s*function\s+|\Z)",
                  "\n", code, flags=re.S)
    # 删除所有调用
    code = re.sub(r"\n\s*drawSubtitle\s*\([^;]*\)\s*;?", "", code)
    # 若 sentences 只剩声明、没有引用了，连声明一起删
    if "sentences[" not in code:
        code = re.sub(r"\n\s*const\s+sentences\s*=\s*\[.*?\];\s*(?=\n)",
                      "\n", code, flags=re.S)
    return code


def scene_json(sb: dict, title: str) -> dict:
    return {"title": title, "voice": os.environ.get("P103_VOICE", "cosy:cosyvoice-v2/longxiaochun_v2"),
            "bgm": {"file": "bgm/Wholesome.mp3", "gain": 0.13},
            "rate_base": int(os.environ.get("P103_RATE_BASE", "0")),  # 语速基线%：-8=整体放慢8%（说话风格）
            "gap": 0.25, "tail": 1.5, "sentences": [{"text": s, "pause_after": 0.25} for s in sb["narration"]]}


def visual_repair(args) -> int:
    """视觉迭代轮（ARCHITECTURE-v2 附录补丁1配套）：VLM/人工看 qa_sheet 后的定向修复。
    输入=既有完整产物（timing/decision/code）+ 视觉问题笔记；动作=repair→render→qa→mux。"""
    from pipeline.adapters import web2d, manim
    wd = args.workdir.resolve()
    title = args.title or wd.name
    timing = json.loads((ROOT / "audio" / f"timing_{title}.json").read_text(encoding="utf-8"))
    decision = json.loads((wd / "decision.json").read_text(encoding="utf-8"))
    backend = (decision.get("backend") or "WEB_2D").lower()
    code_path = wd / "code" / ("index.html" if backend in ("web_2d", "three_3d") else "scene.py")
    code = code_path.read_text(encoding="utf-8")
    notes = args.visual_repair.read_text(encoding="utf-8")
    print(f"[{title}] visual-repair: 注入视觉反馈\n---\n{notes[:400]}\n---", flush=True)
    fixed, meta = llm.call(args.model, prompts.repair_prompt(
        decision, code,
        [{"kind": "visual", "message": "视觉迭代反馈（比错误修复优先级低，改画面不改数学）：\n" + notes}],
        "qa_sheet.jpg 拼图已人审/VLM审，问题清单见上"), effort=args.effort)
    import re as _re
    m = _re.search(r"```(?:\w+)?\n(.*?)```", fixed, _re.S)
    if not m or len(m.group(1)) < 200:
        print("visual-repair: 修复产出无效（无代码块/过短）"); return 1
    code_path.write_text(m.group(1).strip(), encoding="utf-8")
    print(f"visual-repair: 新代码 {len(m.group(1))} chars")
    adapter = web2d if backend in ("web_2d", "three_3d") else manim
    res = adapter.render(wd, timing)
    if not res["ok"]:
        print("visual-repair: 重渲失败", res["errors"][:3]); return 1
    report = qa.check(res["video"], timing, wd)
    print("visual-repair qa:", "PASS" if report["pass"] else "FAIL",
          json.dumps(report["checks"].get("frame_variance", {}), ensure_ascii=False)[:100])
    # 2026-10-22 音画错位修复：repair 路径同样必须 narration 新于 timing + audit 硬门禁
    tp = timing_path_of(title)
    nar_path = ROOT / "audio" / f"narration_{title}.wav"
    if (not nar_path.exists()) or (nar_path.stat().st_mtime < tp.stat().st_mtime):
        if nar_path.exists():
            print("visual-repair: 旧 narration 重建（防音画错位）", flush=True)
        rn = _sh([sys.executable, str(ROOT / "audio.py"), "narration", str(tp)])
        if rn.returncode != 0:
            print("narration 失败:", rn.stderr[-200:]); return 1
    ra = _sh([sys.executable, str(ROOT / "audio.py"), "audit", str(nar_path), str(tp)])
    if "AUDIT PASS" not in (ra.stdout or ""):
        print("visual-repair: narration audit FAIL —— 音画对齐未过，禁止 mux", flush=True); return 1
    final = wd / "out" / f"final_{title}.mp4"
    r = _sh([sys.executable, str(ROOT / "audio.py"), "mux", str(res["video"]), str(timing_path_of(title)), str(final)])
    if r.returncode != 0:
        print("mux 失败:", r.stderr[-300:]); return 1
    print("final:", [l for l in r.stdout.splitlines() if l.startswith("final:")])
    return 0


def timing_path_of(title: str) -> Path:
    return ROOT / "audio" / f"timing_{title}.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir", type=Path)
    ap.add_argument("--topic", type=Path, required=True)
    ap.add_argument("--model", default="sol", choices=["luna", "sol", "solapi", "glm", "ds", "grok", "m4", "opus", "astra", "astra_llmapi", "astra_gptw"],
                    help="缺省＝sol（2026-12-07 与批产口径对齐，原技术缺省 luna 从未用于批产）；opus＝claude-opus-5-5 走 llmapi.pro 中转（2026-12-07 接入）；solapi＝gpt-6.2-sol 走 llmapi.pro（2026-12-14 接入）；astra_gptw＝gpt-6.3-astra 走 GPTW 网关 api.pro365.top 直连（2026-12-20 接入，专业制图视频线种子口径）")
    ap.add_argument("--mode", default=None, choices=["open", "assisted", "project-route"])
    ap.add_argument("--profile", type=Path, default=None)
    ap.add_argument("--title", default=None)
    ap.add_argument("--repair-rounds", type=int, default=1)
    ap.add_argument("--effort", default="high", choices=["low", "medium", "high"],
                    help="reasoning_effort 透传（luna/sol 生效；glm 走 think 分支不受影响）；缺省＝high（批产口径）")
    ap.add_argument("--blind-sample", action="store_true", help="菜单盲测采样：decide/codegen 只见契约不见菜单")
    ap.add_argument("--visual-repair", type=Path, default=None, metavar="NOTES.md",
                    help="视觉迭代轮：用笔记中的视觉问题做一轮定向修复+重渲+重QA+重mux（需先有完整产物）")
    ap.add_argument("--stage", default=None, help="只跑到该阶段（storyboard|tts|decide|codegen|smoke|render|qa|mux|final）")
    args = ap.parse_args()

    if args.visual_repair:
        return visual_repair(args)

    wd = args.workdir.resolve(); wd.mkdir(parents=True, exist_ok=True)
    (wd / "code").mkdir(exist_ok=True); (wd / "out").mkdir(exist_ok=True)
    prof = prof_mod.load(args.profile)
    if args.mode:
        prof["mode"] = args.mode.upper()
    title = args.title or wd.name
    topic = args.topic.read_text(encoding="utf-8")
    log = lambda *a: print(f"[{title}]", *a, flush=True)

    # ---------- storyboard ----------
    sb_path = wd / "storyboard.md"
    if sb_path.exists():
        sb = parse_storyboard(sb_path.read_text(encoding="utf-8")); log("storyboard: 复用")
    else:
        log("storyboard: 生成中…")
        out, meta = llm.call(args.model, prompts.storyboard_prompt(topic, prof), think="on", effort=args.effort)
        _record_usage(wd, "storyboard", meta)  # 2026-12-16：storyboard 调用此前不落账，token 台账缺一块
        sb_path.write_text(out, encoding="utf-8")
        sb = parse_storyboard(out); log(f"storyboard: {len(sb['narration'])} 句 ({meta['usage'].get('completion_tokens', '?')} tok)")

    # ---------- tts → timing（音频物理时钟，audio.py 已验证链） ----------
    timing_path = ROOT / "audio" / f"timing_{title}.json"
    if timing_path.exists():
        log("tts: 复用", timing_path.name)
    else:
        scene_path = ROOT / "audio" / f"scene_{title}.json"
        scene_path.write_text(json.dumps(scene_json(sb, title), ensure_ascii=False, indent=2), encoding="utf-8")
        r = _sh([sys.executable, str(ROOT / "audio.py"), "tts", str(scene_path)])
        if r.returncode != 0:
            log("tts 失败:", r.stdout[-300:], r.stderr[-300:]); return 1
        log("tts:", r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "done")
    timing = json.loads(timing_path.read_text(encoding="utf-8"))
    log(f"timing: total={timing['total']}s starts(n)={len(timing['starts'])}")

    # ---------- narration 轨 ----------
    # 2026-10-22 音画错位修复：narration 缓存必须比 timing 旧才可复用（timing 重建=TTS换稿，
    # 旧 narration 必然失配——envpsy 批5 与色彩课种子2同源事故）；audit FAIL 升级为硬门禁。
    nar_path = ROOT / "audio" / f"narration_{title}.wav"
    if (not nar_path.exists()) or (nar_path.stat().st_mtime < timing_path.stat().st_mtime):
        if nar_path.exists():
            log("narration: 旧于 timing，重建（防音画错位）")
        r = _sh([sys.executable, str(ROOT / "audio.py"), "narration", str(timing_path)])
        if r.returncode != 0:
            log("narration 失败:", r.stderr[-200:]); return 1
    r = _sh([sys.executable, str(ROOT / "audio.py"), "audit", str(nar_path), str(timing_path)])
    log("narration audit:", [l for l in r.stdout.splitlines() if "AUDIT" in l] or r.stdout[-100:])
    if "AUDIT PASS" not in (r.stdout or ""):
        log("narration audit FAIL —— 音画对齐校验未过，禁止继续（旧音频/错位轨）"); return 1

    if args.stage in ("storyboard", "tts"):
        return 0

    # ---------- decide（两步：无菜单自由规划 → 菜单匹配 + why-not） ----------
    dec_path = wd / "decision.json"
    if dec_path.exists():
        decision = json.loads(dec_path.read_text(encoding="utf-8")); log("decide: 复用", decision.get("backend"))
    else:
        steps = prompts.decision_prompts(topic, sb_path.read_text(encoding="utf-8"), prof, blind=args.blind_sample)
        plan_free, _meta = llm.call(args.model, steps[0], think="on", effort=args.effort)
        _record_usage(wd, "decide_stepA", _meta)
        (wd / "decision_stepA.md").write_text(plan_free, encoding="utf-8")
        steps = prompts.decision_prompts(topic, sb_path.read_text(encoding="utf-8"), prof,
                                        blind=args.blind_sample, visual_plan=plan_free)
        if args.blind_sample:
            decision = {"backend": "CUSTOM", "blind_sample": True, "reason": plan_free[:400],
                        "alternative": None, "risk": None, "why_not": {}}
        else:
            raw, _meta = llm.call(args.model, steps[1], think="on", effort=args.effort)
            _record_usage(wd, "decide_stepB", _meta)
            m = re.search(r"\{.*\}", raw, re.S)
            decision = json.loads(m.group(0)) if m else {"backend": prof["backend"]["preferred"] or "WEB_2D",
                                                          "reason": "fallback(决策解析失败)", "alternative": None,
                                                          "risk": None, "why_not": {}}
        dec_path.write_text(json.dumps(decision, ensure_ascii=False, indent=2), encoding="utf-8")
        log("decide:", decision.get("backend"), "—", str(decision.get("reason"))[:80])

    backend = (decision.get("backend") or "WEB_2D").lower()
    # 2026-12-09 B4：manim 环境未装时，MANIM 决策必然渲不出来——决策层兜底改 WEB_2D
    import os as _os
    if _os.environ.get("P103_FORCE_WEB2D") and backend not in ("web_2d", "three_3d"):
        log("decide 强制: P103_FORCE_WEB2D=1 → %s 改 WEB_2D（本批统一 canvas）" % backend.upper())
        decision["backend_fallback_from"] = backend.upper()
        decision["backend"] = "WEB_2D"
        dec_path.write_text(json.dumps(decision, ensure_ascii=False, indent=2), encoding="utf-8")
        backend = "web_2d"
    if backend not in ("web_2d", "three_3d"):
        try:
            from pipeline.adapters import manim as _manim
            _env = _manim.probe()
        except Exception:                                     # noqa: BLE001
            _env = {"ok": False}
        if not _env.get("ok"):
            log("decide 兜底: MANIM 不可用（%s）→ 改 WEB_2D" % _env.get("hint", "probe fail"))
            decision["backend"] = "WEB_2D"
            decision["backend_fallback_from"] = "MANIM"
            dec_path.write_text(json.dumps(decision, ensure_ascii=False, indent=2), encoding="utf-8")
            backend = "web_2d"

    # ---------- codegen ----------
    code_path = wd / "code" / ("index.html" if backend in ("web_2d", "three_3d") else "scene.py")
    code_sig = wd / "code" / ".done"
    # 2026-10-22 音画错位修复：代码缓存必须新于 timing 才可复用——代码内嵌 NARR_STARTS
    # 等绝对秒数，timing 变了（重TTS/降速）而代码复用=画面按旧时间轴切换（种子1实测漂移22.9s）。
    tp = timing_path_of(title)
    code_fresh = code_sig.exists() and code_path.exists() and (
        not tp.exists() or code_sig.stat().st_mtime > tp.stat().st_mtime)
    if code_path.exists() and code_sig.exists() and code_fresh:
        code = code_path.read_text(encoding="utf-8"); log("codegen: 复用", code_path.name)
    else:
        if code_path.exists() and code_sig.exists():
            log("codegen: 代码旧于 timing（内嵌时间轴失配）——强制重生成")
        log(f"codegen ({backend}): 生成中…")
        visual_plan = (wd / "decision_stepA.md").read_text(encoding="utf-8") if (wd / "decision_stepA.md").exists() else ""
        code, meta = llm.call(args.model, prompts.codegen_prompt(
            decision, sb_path.read_text(encoding="utf-8"), timing, prof,
            topic=topic, visual_plan=visual_plan, include_visual_context=True), think="low", effort=args.effort)
        m = re.search(r"```(?:\w+)?\n(.*?)```", code, re.S)
        code = (m.group(1) if m else code).strip()
        if len(code) < 200:
            log("codegen 产出过短，失败"); return 1
        if backend in ("web_2d", "three_3d") and code_path.suffix == ".html":
            _before = code
            code = _strip_burned_subtitles(code)
            if code != _before:
                log("codegen 自带画布字幕层：已剥离（字幕只走 mux）")
        code_path.write_text(code, encoding="utf-8"); code_sig.write_text("ok")
        _record_usage(wd, "codegen", meta)
        log(f"codegen: {len(code)} chars ({meta['usage'].get('completion_tokens', '?')} tok)")

    # ---------- 字幕带静态门禁 v2（2026-11-17 B1/B2全批重影教训；5-1 footer漏网后升级） ----------
    # 铁律（profile L47）：字幕一律 mux .ass 单层；画布严禁绘制旁白句子。
    # 结构规则（不按函数名枚举——whack-a-mole教训）：函数体同时含「旁白类数组引用」
    # 与「带内文字绘制（y≥930 字面量、≥26px、未注释行）」即拒。已中和（开头return）放行。
    if backend in ("web_2d", "three_3d") and code_path.suffix == ".html":
        import re as _re
        _NARR = _re.compile(r"\b(?:narration|NARR(?:ATION)?|CAPS|captions|notes|FOOT)\s*\[")
        def _gate_violations(cc: str) -> list:
            vv = []
            _TXTFN = r"(?:text|fillText|wrap|fitText|fit|txt|drawText|label)"   # 2026-11-19 B3教训：助手名txt漏网
            for _m in _re.finditer(
                    r"^(?!\s*(?:/\*|//))(.*\b" + _TXTFN + r"\s*\(\s*[\w\$\.\[\]\(\)]+\s*,\s*\d+\s*,\s*(9[3-9]\d|10[0-7]\d)\s*,\s*(\d+)\s*)", cc, _re.M):
                if int(_m.group(2)) >= 26:
                    vv.append(_m.group(1).strip()[:90])
            for _m in _re.finditer(r"function\s+(\w+)\s*\([^)]*\)\s*\{", cc):
                _depth, _j = 1, _m.end()
                while _depth and _j < len(cc) and _j < _m.end() + 3000:
                    if cc[_j] == "{":
                        _depth += 1
                    elif cc[_j] == "}":
                        _depth -= 1
                    _j += 1
                _body = cc[_m.end():_j]
                if _body.lstrip().startswith(("return", "/*")):
                    continue   # 已中和的空壳
                # 2026-11-20 B4教训：参数传旁白(captionBand(s))、数组名单字母N、y带算式
                # 均绕过命名启发。改为内容判别（v4）：
                #   剔注释行→字幕带(930-1079)内≥26px文字首参为变量且draw前无return→字幕嫌疑。
                #   字符串字面量天然不匹配正则=合法固定标签放行；守卫挡住的死路径(1-1/3-2)由return位判别。
                _strip = "\n".join(_l for _l in _body.split("\n")
                                   if not _l.strip().startswith(("//", "/*", "*")))
                _tm = _re.search(
                    r"\b" + _TXTFN + r"\s*\(\s*(\w[\w\$\.\[\]\(\)\-+]*)\s*,\s*\d+\s*,\s*(?:9[3-9]\d|10[0-7]\d)[^,]*,\s*(\d+)",
                    _strip)
                if _tm and int(_tm.group(2)) >= 26:
                    _rp = _strip.find("return")
                    if _rp < 0 or _rp > _tm.start():
                        vv.append(f"{_m.group(1)}(): 字幕带变量文字疑似旁白「{_tm.group(0)[:70]}」")
                # 2026-11-21 B5教训(15-2漏网)：x参数为表达式(W/2)、首参带括号连接时v4正则失明。
                # v5参数级判别（位置制，防x=960误报）：对函数体内每个TXTFN调用做括号配对
                # 取顶层实参表——签名恒为(what,x,y[,w],size,...)：y=args[2]纯字面量∈[930,1079]
                # 且args[3]/args[4]存在纯整数字面量≥26 → 字幕嫌疑（首参字符串字面量=固定标签放行）。
                for _cm in _re.finditer(r"\b" + _TXTFN + r"\s*\(", _strip):
                    _args, _d, _k, _cur = [], 0, _cm.end(), ""
                    while _k < len(_strip) and _k < _cm.end() + 300:
                        _ch = _strip[_k]
                        if _ch in "([{":
                            _d += 1; _cur += _ch
                        elif _ch in ")]}":
                            if _d == 0:
                                _args.append(_cur); break
                            _d -= 1; _cur += _ch
                        elif _ch == "," and _d == 0:
                            _args.append(_cur); _cur = ""
                        else:
                            _cur += _ch
                        _k += 1
                    if len(_args) < 4 or not _args[2].strip().isdigit():
                        continue
                    # 2026-12-09 B4：helper 若以 ctx/group 为第一参（text(g,"标签",x,y,size)），
                    # args[1] 是字符串字面量、args[2] 其实是 x——不是旁白调用，放行。
                    if _args[1].strip().startswith(('"', "'", "`")):
                        continue
                    if not (930 <= int(_args[2].strip()) <= 1079):
                        continue
                    _size = next((a for a in _args[3:5]
                                  if a.strip().isdigit() and int(a.strip()) >= 26), None)
                    # 2026-12-13 gl-1-02 事故：M4 写成 T(SENT[i],960,1024,{size:31,...})，
                    # size 藏在选项对象里，旧的纯数字判别漏网，成片出现画布+mux 双层字幕。
                    if _size is None and len(_args) > 3:
                        _om = _re.search(r"\bsize\s*:\s*(\d+)", _args[3])
                        if _om and int(_om.group(1)) >= 26:
                            _size = _om.group(1)
                    if _size is not None and not _args[0].strip().startswith(('"', "'", "`")):
                        vv.append(f"{_m.group(1)}(): v5参数级字幕带文字「{_strip[_cm.start():_cm.start()+70]}」")
                        break
            # 契约三查（2026-11-18晚修：renderFrame的return曾限400字符窗口，
            # 900+字符的正常长函数被冤杀三段——改为花括号配对取全函数体再找return）
            if "</html>" not in cc[-2000:]:
                vv.append("契约: 尾部缺 </html>（响应疑似截断）")
            # 2026-12-06 M4 兼容②：setAlias('P103',API) 式暴露不含字面量 window.P103，
            # 字符串检查放宽：字面量 ∪ 引号包裹的 'P103' 键名（setAlias/window['P103'] 等价式）。
            if "window.P103" not in cc and not _re.search(r"[\'\"]P103[\'\"]", cc):
                vv.append("契约: 未暴露 window.P103")
            # 2026-12-06 M4 兼容：MiniMax-M4 习惯把 renderFrame 写成对象方法式
            # （window.P103={...renderFrame:function(x){...}}），功能等价——
            # 契约正则放宽容错：顶层声明式 ∪ 属性赋值/方法简写式。
            _rf = _re.search(r"function\s+renderFrame\s*\([^)]*\)\s*\{", cc) or \
                  _re.search(r"renderFrame\s*[:=]\s*function\s*\([^)]*\)\s*\{", cc)
            if not _rf:
                vv.append("契约: renderFrame 函数缺失")
            else:
                _d, _k = 1, _rf.end()
                while _d and _k < len(cc):
                    _d += (cc[_k] == "{") - (cc[_k] == "}")
                    _k += 1
                if not _re.search(r"\breturn\b", cc[_rf.end():_k]):
                    vv.append("契约: renderFrame 全函数体无 return")
            # JS语法校验（2026-11-20 12-3教训：/*DATA*//*RES*/占位符语法错，字符串grep三查全漏）
            import subprocess as _sp, tempfile as _tf, pathlib as _pl, os as _os
            for _i, _sm in enumerate(_re.finditer(r'<script([^>]*)>([\s\S]*?)</script>', cc)):
                if "json" in _sm.group(1) or not _sm.group(2).strip():
                    continue
                _p = _os.path.join(_tf.gettempdir(), f"_gatesyn_{_os.getpid()}_{_i}.js")
                _pl.Path(_p).write_text(_sm.group(2), encoding="utf-8")
                _r = _sp.run(["node", "--check", _p], capture_output=True, text=True)
                if _r.returncode != 0:
                    vv.append(f"语法错误(script#{_i}): {(_r.stderr or '')[:90]}")
                    break
            return vv

        _viol = _gate_violations(code_path.read_text(encoding="utf-8"))
        _gen_ctx = None
        for _round in range(3):   # 门禁失败→带反馈就地重生成代码（不清链，全链重跑是浪费）
            if not _viol:
                break
            log(f"字幕带静态门禁: FAIL（{len(_viol)} 处）→ 就地重生成代码 round {_round + 1}")
            for v in _viol[:3]:
                log("  ", v)
            if _gen_ctx is None:
                _visual_plan = (wd / "decision_stepA.md").read_text(encoding="utf-8") if (wd / "decision_stepA.md").exists() else ""
                _gen_ctx = (decision, sb_path.read_text(encoding="utf-8"), timing, prof, topic, _visual_plan)
            _fb = ("\n\n## 代码级返工要求（上一版被机器门禁拒绝）\n"
                   "字幕一律由 mux 的 .ass 单层烧制。画布严禁绘制旁白句子——删除所有在 y≥930 区域"
                   "绘制旁白/字幕文字的代码（含 footer/subtitle/caption 类函数），底部150px只留纯装饰。"
                   "同时保证：完整 </html> 结尾、暴露 window.P103、renderFrame 有 return。"
                   "严禁留 /*DATA*//*RES*/ 之类未填占位符——一切数据必须内联实际值；"
                   "教材图一律从 capture 注入的 P103_ASSET_DATA 等全局按裸文件名读取，不 fetch 本地路径。\n"
                   "被拒违规点：\n- " + "\n- ".join(_viol[:6]))
            if any("截断" in v for v in _viol):
                _fb += ("\n上一版超长被截断（尾部连</html>都丢了）。硬预算：完整单文件≤34KB；"
                        "砍装饰性函数与重复样式表，四张教材图的对证与构造分层动画优先保住。")
            _decision, _sb, _timing, _prof, _topic, _vp = _gen_ctx
            _msgs = prompts.codegen_prompt(
                _decision, _sb, _timing, _prof, topic=_topic, visual_plan=_vp,
                include_visual_context=True)
            _msgs.append({"role": "user", "content": _fb})   # 返工反馈作为追加消息（2026-11-18修：列表不可str拼接）
            code2, meta = llm.call(args.model, _msgs, think="low", effort=args.effort)
            _record_usage(wd, "codegen_retry_subtitle_gate", meta)
            m2 = re.search(r"```(?:\w+)?\n(.*?)```", code2, re.S)
            code2 = (m2.group(1) if m2 else code2).strip()
            if len(code2) < 200:
                log("重生成产出过短，放弃"); return 1
            code2 = _strip_burned_subtitles(code2)
            code_path.write_text(code2, encoding="utf-8"); code_sig.write_text("ok")
            log(f"重生成: {len(code2)} chars")
            _viol = _gate_violations(code_path.read_text(encoding="utf-8"))
        if _viol:
            log(f"字幕带静态门禁: FAIL×3 就地重生成耗尽")
            for v in _viol[:3]:
                log("  ", v)
            (wd / "code" / ".done").unlink(missing_ok=True)
            return 1
        log("字幕带静态门禁: PASS（画布无字幕绘制，契约三查过）")

    if args.stage == "codegen":
        return 0

    # ---------- CUSTOM 否决门 ----------
    if backend == "custom" and not args.blind_sample:
        nom = decision.get("nomination") or {}
        verdict = smoke_gate(nom, wd)
        log("smoke gate:", "PASS" if verdict["ok"] else "FAIL — 回退 web_2d", verdict["evidence"][:1])
        if not verdict["ok"]:
            backend, decision["backend"] = "web_2d", "WEB_2D"
            if not (wd / "code" / "index.html").exists():
                log("codegen: 回退 web_2d 重新生成…")
                code, _ = llm.call(args.model, prompts.codegen_prompt(
                    decision, sb_path.read_text(encoding="utf-8"), timing, prof,
                    topic=topic,
                    visual_plan=(wd / "decision_stepA.md").read_text(encoding="utf-8")
                    if (wd / "decision_stepA.md").exists() else "",
                    include_visual_context=True), think="low", effort=args.effort)
                m = re.search(r"```(?:\w+)?\n(.*?)```", code, re.S)
                (wd / "code" / "index.html").write_text((m.group(1) if m else code).strip(), encoding="utf-8")

    # ---------- render（+repair 环） ----------
    # 磁盘自愈（2026-11-21固化：满盘曾引发puppeteer灵异错烧整晚）
    # ①渲前自检 ②低盘→自动清已完成段帧目录→复查 ③仍不足才拒绝
    import shutil as _shd
    try:
        _free = _shd.disk_usage(str(wd)).free / (1 << 30)
        if _free < 12:
            def _reclaim() -> float:
                _runs = wd.parent
                for _d in _runs.glob("*/out/frames"):
                    _seg = _d.parent.parent
                    if (_seg / "out" / f"final_{_seg.name}.mp4").exists():
                        _sh.rmtree(_d, ignore_errors=True)
                return _shd.disk_usage(str(_runs)).free / (1 << 30)
            _before = _free
            _free = _reclaim()
            log(f"磁盘低（{_before:.1f}GB）→ 自动清帧后 {_free:.1f}GB")
        if _free < 12:
            log(f"磁盘空间不足（{_free:.1f}GB < 12GB，自动清帧后仍不足），拒绝渲染")
            return 1
    except Exception:
        pass
    # 自身残留帧先清（上轮失败渲染的孤儿帧）
    _shd.rmtree(wd / "out" / "frames", ignore_errors=True)
    adapter = web2d if backend in ("web_2d", "three_3d") else manim
    errors: list = []
    for round_i in range(args.repair_rounds + 1):
        res = adapter.render(wd, timing)
        if res["ok"]:
            log(f"render: OK → {Path(res['video']).name}"); break
        errors = res["errors"]
        log(f"render: FAIL ({len(errors)} errors)"); log("  ", *errors[:3])
        if all(e.get("kind") == "env" for e in errors):
            log("环境类错误（代码修不了，不烧 repair 轮）"); return 1
        if round_i >= args.repair_rounds:
            log("repair 轮次耗尽，终止"); return 1
        log(f"repair round {round_i + 1}…")
        fixed, _meta = llm.call(args.model, think="low", effort=args.effort, messages=prompts.repair_prompt(decision, code, errors, "（帧证据见 qa_report）"))
        _record_usage(wd, "repair", _meta)
        m = re.search(r"```(?:\w+)?\n(.*?)```", fixed, re.S)
        if m:
            _new = m.group(1).strip()
            # 2026-11-20 B5教训：repair曾把2.3KB残片写盘毁掉好代码——过短/缺</html>一律拒写
            if "</html>" not in _new[-2000:] or len(_new) < 8000:
                log(f"repair产物可疑（{len(_new)} chars/缺</html>），拒写盘")
                break
            _new = _strip_burned_subtitles(_new)
            code = _new; code_path.write_text(code, encoding="utf-8")
            # 2026-11-20 B4教训：repair产物必须回闸（曾绕闸重引入画布字幕）
            _rv = _gate_violations(code)
            if _rv:
                log("repair后回闸 FAIL:", *_rv[:2])
                errors = errors + [{"kind": "gate", "message": v} for v in _rv]
    else:
        return 1
    video = res["video"]

    # ---------- qa ----------
    report = qa.check(video, timing, wd)
    log("qa:", "PASS" if report["pass"] else "FAIL", json.dumps(report["checks"].get("frame_variance", {}), ensure_ascii=False)[:120])
    if not report["checks"]["duration"]["pass"]:
        log(f"qa: 时长闸门未过 {report['checks']['duration']} —— 禁止 mux（防分段误抓/渲染截断）")
        return 1
    if not report["pass"] and args.repair_rounds > 0 and not report["checks"]["frame_variance"]["pass"]:
        log("qa: 空帧率超标 → repair…")
        fixed, _ = llm.call(args.model, think="low", effort=args.effort, messages=prompts.repair_prompt(
            decision, code,
            [{"kind": "frame", "message": f"blank_frames={report['checks']['frame_variance']['blank_frames']} — 大量帧接近纯色，元素疑似未绘制"}],
            "qa_sheet.jpg"))
        m = re.search(r"```(?:\w+)?\n(.*?)```", fixed, re.S)
        if m:
            code_path.write_text(m.group(1).strip(), encoding="utf-8")
        res = adapter.render(wd, timing)
        if not res["ok"]:
            log("repair 后仍失败"); return 1
        video = res["video"]; report = qa.check(video, timing, wd)
        log("qa(repair):", "PASS" if report["pass"] else "FAIL")

    # ---------- mux（BGM + loudnorm，audio.py） ----------
    final = wd / "out" / f"final_{title}.mp4"
    r = _sh([sys.executable, str(ROOT / "audio.py"), "mux", str(video), str(timing_path), str(final)])
    if r.returncode != 0:
        log("mux 失败:", r.stderr[-300:]); return 1
    log("final:", [l for l in r.stdout.splitlines() if l.startswith("final:")])
    # 磁盘自愈③：final已产出→本段帧目录立即删除（帧可由code重渲再生，final已含全部价值）
    import shutil as _shd2
    _shd2.rmtree(wd / "out" / "frames", ignore_errors=True)
    for _ej in (wd / "out").glob("capture_errors*.json"):
        _ej.unlink(missing_ok=True)
    log("帧目录已清（自愈策略：渲完即清）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
