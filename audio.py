#!/usr/bin/env python3
"""audio.py — 103 教学动画音频管线：TTS → 时序倒置 → 混音。

管线（时序倒置：旁白是时钟）:
  1. tts      : edge-tts 逐句合成 + ffprobe 实测时长 → 锚点贴合(语速自适应) → timing.json
  2. narration: 按 timing.json 把逐句 mp3 对齐成整轨 narration.wav
  3. audit    : silencedetect 反查 narration.wav 实际句起点 vs 计划(±0.15s)
  4. mux      : 视频 + narration + BGM(循环/电平/fade) + loudnorm(-16 LUFS) → 成片
  5. bpm      : numpy 自相关估 BGM 曲目 BPM(写入 library.json 用)

分镜 JSON(audio/scene_<name>.json):
  { "title": "...", "voice": "zh-CN-XiaoxiaoNeural",
    "bgm": {"file": "bgm/Wholesome.mp3", "gain": 0.16},
    "gap": 0.25, "tail": 1.5,
    "sentences": [ {"text": "...", "pause_after": 0.25,
                    "anchor_start": 6.7, "rate_cap": 30} ] }
anchor_start: 该句必须不晚于此刻开口(数学锚,如相遇 t=7.2 前说完铺垫);
              说早了→垫空拍等待,说晚了→按 rate 阶梯加速(%5 步进),仍不够则报错改文案。
代码生成阶段把 timing.json 的 starts 直接注入 narr([...]) — 旁白表=物理事实。
"""
import asyncio, json, subprocess, sys, os, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AUD = ROOT / "audio"
# ffmpeg 解析链（2026-10-16：node_modules 清理曾删掉 remotion compositor 的 ffmpeg，管线瘫痪）：
# tools\ffmpeg\bin（标准完整版，随仓库持久）→ 旧 remotion compositor 路径（如还在）→ PATH
COMP = ROOT / "tools" / "ffmpeg" / "bin"
if not (COMP / "ffmpeg.exe").exists():
    COMP = ROOT / "runs" / "architecture-smoke" / "node_modules" / "@remotion" / "compositor-win32-x64-msvc"

def _ffmpeg_path():
    p = shutil_which()
    if p: return p
    return str(COMP / "ffmpeg.exe")
def _ffprobe(): return str(COMP / "ffprobe.exe")
def shutil_which():
    from shutil import which
    for d in (str(COMP),):
        os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
    return which("ffmpeg")

def run(cmd, **kw):
    # 2026-11-15：text=True 默认按 GBK 解码，中文路径下 ffmpeg 的 UTF-8 stderr 会炸读线程
    # （stderr=None → 后续 re.findall 崩）。显式 UTF-8+replace，ASCII 场景行为不变。
    r = subprocess.run(cmd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", **kw)
    if r.returncode != 0:
        raise RuntimeError(f"cmd failed: {' '.join(map(str, cmd))}\n{r.stderr[-1500:]}")
    return r

def dur_of(path):
    r = run([_ffprobe(), "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(path)])
    return float(r.stdout.strip())

# ---------- 1. TTS + 锚点贴合 ----------
async def _tts_one(text, out, voice, rate_pct):
    import edge_tts
    rate = f"{'+' if rate_pct > 0 else ''}{rate_pct}%" if rate_pct else "+0%"
    c = edge_tts.Communicate(text, voice, rate=rate)
    await c.save(str(out))

# --- cosyvoice（百炼 cosyvoice-v3-plus，voice 形如 "cosy:longshu_v3"）---
COSY_URL = "https://dashscope.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer"

# --- qwen-tts（百炼 qwen3-tts-flash，voice 形如 "qwen:Cherry"；2026-11-15 室内构造与材料学课试验）---
# 与 cosy 同一把 DASHSCOPE_API_KEY。注意：qwen-tts 不支持 <speak>/<phoneme> SSML（多音字正音只能
# 靠改写文本），也**没有 speech_rate**（语速唯一手段=文案字数预算；锚点贴合的 atempo 变速仍可用）。
# 返回 24kHz wav 的 OSS URL（24h 有效）→ 下载后走与 cosy 相同的剪头静音/wav 链。
QWEN_TTS_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"

def _qwen_tts(text, out, voice_id, rate_pct=0):
    import urllib.request, urllib.error
    model = os.environ.get("QWEN_TTS_MODEL", "qwen3-tts-flash")
    key = os.environ.get("DASHSCOPE_API_KEY", "")
    if not key:  # 注册表兜底（同 _cosy_tts：老进程环境快照看不到新 User 变量）
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as rk:
                key, _ = winreg.QueryValueEx(rk, "DASHSCOPE_API_KEY")
        except OSError:
            key = ""
    if not key:
        raise RuntimeError("DASHSCOPE_API_KEY 未设置（User 级环境变量）")
    body = json.dumps({"model": model,
                       "input": {"text": text, "voice": voice_id,
                                 "language_type": "Chinese"}}).encode("utf-8")
    last = None
    for attempt in range(4):
        req = urllib.request.Request(QWEN_TTS_URL, data=body, headers={
            "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                js = json.loads(r.read())
            url = ((js.get("output") or {}).get("audio") or {}).get("url")
            if not url:
                raise RuntimeError(f"qwen 无音频: {json.dumps(js, ensure_ascii=False)[:200]}")
            out.write_bytes(urllib.request.urlopen(url, timeout=120).read())
            return
        except Exception as e:                    # noqa: BLE001
            last = e
            print(f"  qwen retry {attempt+1}: {e}", file=sys.stderr)
            import time as _t; _t.sleep(3 * (attempt + 1))
    raise last

# App 旁白：用户确认采用「A屁屁」，两个“屁”同样清晰、不轻读；仅改TTS输入，字幕仍显示 App。
_APP_RE = re.compile(r"(?<![A-Za-z])app(?![A-Za-z])", re.I)
TTS_TEXT_SUBS = [(_APP_RE, "A屁屁")]
# CosyVoice gets the exact tested/approved SSML sample: identical 4th-tone pi syllables.
TTS_SSML_SUBS = [(_APP_RE, 'A<phoneme alphabet="py" ph="pi4 pi4">屁屁</phoneme>')]
# 2026-11-03 多音字正音表（种子片验收反馈：样片1"实长"cháng 被读 zhǎng、样片2"缝"fèng 被读 féng）。
# 收录原则：只收"本课程语料里该字全部出现均读此音"的模式，防误伤（如"图纸自己长出来"的 zhǎng 不入表）。
# 机制与 App→屁屁 同款：cosy SSML <phoneme alphabet="py">，已验有效。
TTS_POLYPHONE_SSML = [
    # 缝＝缝隙/过道缝，名词一律 fèng（设计制图课 12 处均此义；"缝补"动词语境不在本课语料）
    (re.compile(r"缝"), '<phoneme alphabet="py" ph="feng4">缝</phoneme>'),
    # 实长＝正投影术语，保留实长 cháng
    (re.compile(r"(?<=实)长"), '<phoneme alphabet="py" ph="chang2">长</phoneme>'),
    # 长对正（三等关系口诀）cháng
    (re.compile(r"长(?=对正)"), '<phoneme alphabet="py" ph="chang2">长</phoneme>'),
    # 沿筷子的长向 cháng（轴向语境）
    (re.compile(r"长(?=向)"), '<phoneme alphabet="py" ph="chang2">长</phoneme>'),
    # 2026-11-09 商业空间种子1验收：细长 cháng 被读 zhǎng（"细长得像一支笛子"）
    (re.compile(r"(?<=细)长"), '<phoneme alphabet="py" ph="chang2">长</phoneme>'),
    # 2026-11-09 商业空间种子1验收：目的 mùdì 被读 mùde（"目的性客流"为教材术语，保词不改写）
    (re.compile(r"目的"), '<phoneme alphabet="py" ph="mu4 di4">目的</phoneme>'),
    # 2026-11-24 《设计标准与规范》种子验收：量作动词读 liáng（二声），名词（数量/质量/含量…）不动。
    # 只认"左邻得再要来面子开各次去丈测复"或"右邻量词性宾语"两种语境，避免误伤名词。
    (re.compile(r"(?:(?<=[得再要来面子开各次去丈测复])量|(?<![数质量重容含能流雨剂批大小分尽用风气音热电当向产销存增总过适等常变剩限])量(?=[整人实出到门扶一下取测过完好长宽高深距墙地图房屋桌柜窗口洞段遍次回的量准]))"),
     '<phoneme alphabet="py" ph="liang2">量</phoneme>'),
]

# 2026-11-24 标准号/日期读法（用户验收反馈：GB 后要逐位连读、中间是"杠"不是"至"）。
# 例：GB 55038—2025 → 国标五五零三八杠二零二五；GB/T 50352—2019 → 国标推荐五零三五二杠二零一九。
_CN_DIGIT = "零一二三四五六七八九"


def _speak_digits(s):
    return "".join(_CN_DIGIT[int(c)] for c in s if c.isdigit())


def _speak_int(n):
    """1–99 的口语读法（月/日/款号用）。"""
    if n < 10:
        return _CN_DIGIT[n]
    if n < 20:
        return "十" + (_CN_DIGIT[n % 10] if n % 10 else "")
    return _CN_DIGIT[n // 10] + "十" + (_CN_DIGIT[n % 10] if n % 10 else "")


_STD_RE = re.compile(r"(GB\s*/\s*T|GB\s*/\s*Z|GB|JGJ\s*/\s*T|JGJ|CJJ|CECS)\s*(\d{3,5})\s*[—–\-]\s*(\d{4})")
_STD_PREFIX = {"GB": "国标", "GB/T": "国标推荐", "GB/Z": "国标指导", "JGJ": "建工行业标准",
               "JGJ/T": "建工行业推荐", "CJJ": "城建行业标准", "CECS": "协会标准"}


def _std_speak(m):
    kind = re.sub(r"\s+", "", m.group(1))
    return f"{_STD_PREFIX.get(kind, kind)}{_speak_digits(m.group(2))}杠{_speak_digits(m.group(3))}"


_DATE_RE = re.compile(r"(\d{4})\s*-\s*(\d{1,2})\s*-\s*(\d{1,2})")


def _date_speak(m):
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    return f"{_speak_digits(str(y))}年{_speak_int(mo)}月{_speak_int(d)}日"


# 2026-11-25 B1 批量补充（dss-1-1 语料出现新形态；沿用"只改 TTS 输入，字幕仍用 storyboard 原文"）：
# ①部分号形态：GB/T 20000.1 → 国标推荐二零零零零点一（顺序号与部分号都逐位，与杠式口径一致）；
# ②裸代号（无编号；dss-1-2 讲 GB/GB/T/GB/Z 对比时会大量出现）：GB→国标、GB/T→国标推荐、
#   GB/Z→国标指导、JGJ→建工行业标准、JGJ/T→建工行业推荐、CJJ/CECS 同理；
# ③前缀扩展 JGJ/T、GB/Z（JGJ/T 244—2011 → 建工行业推荐二四四杠二零一一）。
# 顺序必须是：杠式→部分号式→裸代号（前两条先消费带编号的完整形态，裸代号规则才不会重复命中）。
_PART_RE = re.compile(r"(GB\s*/\s*T|GB\s*/\s*Z|GB|JGJ\s*/\s*T|JGJ|CJJ|CECS)\s*(\d{3,5})\s*\.\s*(\d{1,2})(?!\d)")
_BARE_RE = re.compile(r"(?<![A-Za-z0-9])(GB\s*/\s*T|GB\s*/\s*Z|GB|JGJ\s*/\s*T|JGJ|CJJ|CECS)(?![A-Za-z0-9])")


def _part_speak(m):
    kind = re.sub(r"\s+", "", m.group(1))
    return f"{_STD_PREFIX.get(kind, kind)}{_speak_digits(m.group(2))}点{_speak_digits(m.group(3))}"


def _bare_speak(m):
    kind = re.sub(r"\s+", "", m.group(1))
    return _STD_PREFIX.get(kind, kind)


# 只改 TTS 输入，字幕仍用 storyboard 原文。
TTS_SPEAK_SUBS = [(_STD_RE, _std_speak), (_PART_RE, _part_speak),
                  (_BARE_RE, _bare_speak), (_DATE_RE, _date_speak)]

def _cosy_tts(text, out, voice_spec, rate_pct):
    """voice_spec: "<voice_id>" 或 "<model>/<voice_id>"（默认 cosyvoice-v3-plus）。
    v3-plus 仅开放标杆音色(longanyang/longanhuan)；完整龙家班音色库在 cosyvoice-v2。"""
    import urllib.request, urllib.error
    if "/" in voice_spec:
        model, voice_id = voice_spec.split("/", 1)
    else:
        model, voice_id = os.environ.get("COSY_MODEL", "cosyvoice-v3-plus"), voice_spec
    key = os.environ.get("DASHSCOPE_API_KEY", "")
    if not key:  # 注册表兜底（同 llm.py 2026-10-06 教训：老进程环境快照看不到新 User 变量）
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as rk:
                key, _ = winreg.QueryValueEx(rk, "DASHSCOPE_API_KEY")
        except OSError:
            key = ""
    if not key:
        raise RuntimeError("DASHSCOPE_API_KEY 未设置（User 级环境变量）")
    body = json.dumps({"model": model,
                       "input": {"text": text, "voice": voice_id, "format": "mp3",
                                 "sample_rate": 24000,
                                 **({"speech_rate": round(1 + rate_pct / 100, 3)}
                                    if rate_pct else {})}}).encode("utf-8")
    last = None
    for attempt in range(4):                      # 冷启动可能慢；SSL 悬挂快速失败
        req = urllib.request.Request(COSY_URL, data=body, headers={
            "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                js = json.loads(r.read())
            url = ((js.get("output") or {}).get("audio") or {}).get("url")
            if not url:
                raise RuntimeError(f"cosy 无音频: {json.dumps(js, ensure_ascii=False)[:200]}")
            out.write_bytes(urllib.request.urlopen(url, timeout=120).read())
            return
        except Exception as e:                    # noqa: BLE001
            last = e
            print(f"  cosy retry {attempt+1}: {e}", file=sys.stderr)
            import time as _t; _t.sleep(3 * (attempt + 1))
    raise last

def _tts_frag(text, out, voice, rate_pct=0):
    """单段合成：mp3→去头静音→(cosy且变速时 atempo)→wav；返回 wav 路径。"""
    # For CosyVoice, wrap sentences containing SSML substitutions (App pinyin +
    # 2026-11-03 polyphone corrections) in <speak> with phoneme-annotated syllables.
    if voice.startswith("cosy:"):
        import html
        ssml = html.escape(text, quote=False)
        for _a, _b in TTS_SPEAK_SUBS:            # 标准号/日期读法（纯文本改写，字幕不变）
            ssml = _a.sub(_b, ssml)
        matched = False
        for _a, _b in TTS_SSML_SUBS + TTS_POLYPHONE_SSML:
            if _a.search(ssml):
                ssml = re.sub(_a, _b, ssml)
                matched = True
        text = f"<speak>{ssml}</speak>" if matched else ssml
        _cosy_tts(text, out, voice[5:], rate_pct)
    elif voice.startswith("qwen:"):
        # qwen-tts 不支持 SSML → 只做纯文本替换（多音字正音试验中，实测后建 qwen 专用改写表）
        for _a, _b in TTS_SPEAK_SUBS + TTS_TEXT_SUBS:
            text = _a.sub(_b, text)
        _qwen_tts(text, out, voice[5:], rate_pct)
    else:
        for _a, _b in TTS_SPEAK_SUBS + TTS_TEXT_SUBS:
            text = _a.sub(_b, text)
        asyncio.run(_tts_one(text, out, voice, rate_pct))
    # 2026-10-22 实测：cosyvoice-v2 静默忽略 speech_rate（0.85 与 1.0 输出同长）——
    # 真实变速改在 mp3→wav 转换时用 ffmpeg atempo（rate_pct=-8 → atempo 0.92 放慢）。
    # 2026-11-15 qwen3-tts-flash 同理：服务端无 speech_rate，atempo 是唯一变速手段。
    # edge-tts 带 ~0.15-0.2s 头静音;本 ffmpeg 无 silenceremove → silencedetect 量出后 ss 裁剪存 wav
    # 2026-10-23 color-9-02/04：cosy 偶发句首“低电平噪声+短静音”叠加（-45dB 不算静、audit -35dB 算静），
    # 旧逻辑只裁第一段静音 → narration audit 单句 +0.25~0.37s。改为按 audit 同阈值 -35dB，
    # 连续吞并句首 <0.12s 的低电平毛刺，直到第一段真正语音；只作用于 0.6s 内的句首。
    wav = out.with_suffix(".wav")
    r = run([_ffmpeg_path(), "-i", str(out), "-af", "silencedetect=noise=-35dB:d=0.05",
             "-f", "null", "-"])
    starts = [float(m) for m in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(m) for m in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    onset, prev_end = 0.0, 0.0
    for st, en in zip(starts, ends):
        if en <= st:
            break
        if st - prev_end > 0.20:   # 前段已 >0.2s 真实语音 → 句首已结束，不能再裁（color-1-02 气流界）
            break
        if st > 2.5:               # 句首死区总窗：超 2.5s 视为异常，不裁、交 narration audit 拦截
            break
        onset, prev_end = en, en
    # 2026-12-03 dex-00/句30·dex-1-01/句14：cosy 偶发句首"静音+1.5ms click+静音"死区（合计 0.68/1.56s）。
    # 旧守卫 st>0.45/en>0.6 遇毛刺分段即弃剪 → narration audit +0.68/+1.56s 拦停。改为可闻段长度判语音
    #（两段静音间的可闻段 <0.2s = 毛刺/气流，吞掉；≥0.2s = 真语音，停），句首死区总窗 2.5s。
    cmd = [_ffmpeg_path(), "-y", "-ss", f"{onset:.3f}", "-i", str(out)]
    if voice.startswith(("cosy:", "qwen:")) and rate_pct:
        cmd += ["-af", f"atempo={1 + rate_pct / 100:.4f}"]
    cmd += ["-c:a", "pcm_s16le", str(wav)]
    run(cmd)
    out.unlink()
    return wav

def tts_sentence(text, out, voice, rate_pct=0):
    # 2026-10-23 断句节拍：全角竖线"｜"=段内换气标记（不朗读）——分段合成后插 0.45s
    # 静音拼接，句数/代码/字幕不变（解决"刚才压着的蓝灰"类指代回看与长逗号链连读过紧）。
    parts = [p.strip() for p in text.split("｜") if p.strip()]
    if len(parts) <= 1:
        wav = _tts_frag(text.replace("｜", ""), out, voice, rate_pct)
        return dur_of(wav)
    frags = [_tts_frag(pt, out.with_name(out.stem + f"_p{i}.mp3"), voice, rate_pct)
             for i, pt in enumerate(parts)]
    inputs, labels, idx = [], [], 0
    for i, fw in enumerate(frags):
        inputs += ["-i", str(fw)]; labels.append(f"[{idx}:a]"); idx += 1
        if i < len(frags) - 1:
            inputs += ["-f", "lavfi", "-t", "0.45", "-i", "anullsrc=r=44100:cl=mono"]
            labels.append(f"[{idx}:a]"); idx += 1
    wav = out.with_suffix(".wav")
    run([_ffmpeg_path(), "-y", *inputs, "-filter_complex",
         "".join(labels) + f"concat=n={idx}:v=0:a=1[a]", "-map", "[a]",
         "-c:a", "pcm_s16le", str(wav)])
    for f in frags:
        f.unlink(missing_ok=True)
    return dur_of(wav)

def cmd_tts(scene_json):
    sc = json.loads(Path(scene_json).read_text(encoding="utf-8"))
    name = sc.get("title", Path(scene_json).stem)
    vdir = AUD / "voice" / name; vdir.mkdir(parents=True, exist_ok=True)
    voice = sc.get("voice", "zh-CN-XiaoxiaoNeural")
    gap = sc.get("gap", 0.25); tail = sc.get("tail", 1.5)
    t, starts, ends, rates, texts = 0.0, [], [], [], []
    rate_base = int(sc.get("rate_base", 0))  # 全局语速基线(%)：负值=整体放慢(2026-10-22 色彩课说话风格)
    # 可选并行预合成：句间无 anchor 依赖时，先并发把缺失句合成到缓存，
    # 再按顺序算时间轴。默认 1 保持原有逐句行为；B3 批产用 P103_TTS_WORKERS=6。
    workers = max(1, int(os.environ.get("P103_TTS_WORKERS", "1")))
    has_anchor = any(s.get("anchor_start") is not None for s in sc["sentences"])
    if workers > 1 and not has_anchor:
        todo = []
        for k, s in enumerate(sc["sentences"]):
            f = vdir / f"sent_{k:02d}.mp3"
            wav = vdir / f"sent_{k:02d}.wav"
            txt_f = vdir / f"sent_{k:02d}.txt"
            if not (wav.exists() and wav.stat().st_size > 40000 and txt_f.exists()
                    and txt_f.read_text(encoding="utf-8").strip() == s["text"]):
                todo.append((k, s))
        if todo:
            from concurrent.futures import ThreadPoolExecutor, as_completed

            def _synth_one(k, s):
                f = vdir / f"sent_{k:02d}.mp3"
                txt_f = vdir / f"sent_{k:02d}.txt"
                dur = tts_sentence(s["text"], f, voice, rate_base)
                txt_f.write_text(s["text"], encoding="utf-8")
                return k, dur

            print(f"tts parallel: {len(todo)} sentences, workers={workers}", flush=True)
            with ThreadPoolExecutor(max_workers=workers) as ex:
                futs = [ex.submit(_synth_one, k, s) for k, s in todo]
                for fut in as_completed(futs):
                    fut.result()
    for k, s in enumerate(sc["sentences"]):
        f = vdir / f"sent_{k:02d}.mp3"
        wav = vdir / f"sent_{k:02d}.wav"
        rate = rate_base; cap = s.get("rate_cap", 30)
        txt_f = vdir / f"sent_{k:02d}.txt"
        if wav.exists() and wav.stat().st_size > 40000 and txt_f.exists() \
                and txt_f.read_text(encoding="utf-8").strip() == s["text"]:
            dur = dur_of(wav)  # 断点续跑：已合成句直接量时长（文本必须一致，防旧稿复用）
        else:
            dur = tts_sentence(s["text"], f, voice, rate)
            txt_f.write_text(s["text"], encoding="utf-8")
        # 锚点 = 开口时刻: 说早了→垫拍等待; 说晚了(t>锚)→按 5% 阶梯加速语速
        anchor = s.get("anchor_start")
        if anchor is not None and t > anchor + 0.05:
            while rate < cap and t > anchor + 0.05:
                rate = min(cap, rate + 5)
                dur = tts_sentence(s["text"], f, voice, rate)
            if t > anchor + 0.15:
                print(f"!! 句{k} 开口迟于锚点 {anchor}s (最早 {t:.2f}s) — 请缩文案", file=sys.stderr)
        start = max(t, anchor) if anchor is not None else t
        starts.append(round(start, 3)); ends.append(round(start + dur, 3))
        rates.append(rate); texts.append(s["text"])
        t = start + dur + s.get("pause_after", gap)
    total = round(ends[-1] + tail, 3)
    timing = {"title": name, "voice": voice, "starts": starts, "ends": ends,
              "rates": rates, "texts": texts, "total": total,
              "narr": [round(x, 3) for x in starts] + [total], "bgm": sc.get("bgm")}
    out = AUD / f"timing_{name}.json"
    out.write_text(json.dumps(timing, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: timing[k] for k in ("starts", "ends", "rates", "total")}, ensure_ascii=False))
    return out

# ---------- 2. narration.wav ----------
def cmd_narration(timing_json):
    tm = json.loads(Path(timing_json).read_text(encoding="utf-8"))
    name = tm["title"]; vdir = AUD / "voice" / name
    inputs, filters, labels = ["-f", "lavfi", "-t", str(tm["total"]),
                               "-i", "anullsrc=r=44100:cl=stereo"], [], []
    for k, st in enumerate(tm["starts"]):
        ms = int(st * 1000)
        inputs += ["-i", str(vdir / f"sent_{k:02d}.wav")]
        filters.append(f"[{k+1}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={ms}|{ms}[s{k}]")
        labels.append(f"[s{k}]")
    filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0[nar]")
    out = AUD / f"narration_{name}.wav"
    run([_ffmpeg_path(), "-y", *inputs, "-filter_complex", ";".join(filters),
         "-map", "[nar]", "-c:a", "pcm_s16le", "-t", str(tm["total"]), str(out)])
    print("narration:", out, f"{dur_of(out):.2f}s")
    return out

# ---------- 3. 对齐审计 ----------
def cmd_audit(nar_wav, timing_json):
    tm = json.loads(Path(timing_json).read_text(encoding="utf-8"))
    r = run([_ffmpeg_path(), "-i", str(nar_wav), "-af", "silencedetect=noise=-35dB:d=0.30",
             "-f", "null", "-"])
    onsets = [float(m) for m in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    first_ss = re.search(r"silence_start: ([\d.]+)", r.stderr)
    if first_ss and float(first_ss.group(1)) > 0.2:
        onsets.insert(0, 0.0)   # 文件以语音开头时 silencedetect 不报首句起点
    print(f"{'k':>2} {'plan':>7} {'actual':>7} {'delta':>7}")
    bad = 0
    for k, st in enumerate(tm["starts"]):
        near = min(onsets, key=lambda x: abs(x - st)) if onsets else -1
        d = near - st
        flag = "" if abs(d) <= 0.15 else "  << DRIFT"
        bad += abs(d) > 0.15
        print(f"{k:>2} {st:7.2f} {near:7.2f} {d:+7.2f}{flag}")
    print("AUDIT", "PASS" if bad == 0 else f"FAIL({bad})")
    return bad == 0

# ---------- 4a. 旁白字幕（2026-10-27 用户裁定：旁白做字幕，降"听猜"成本） ----------
def _narration_texts(title):
    """从 <course>/runs/<title>/storyboard.md 的 '## Narration' 段解析 'N. text' 句表。

    兼容两种落盘：根 runs/<title>/ 与课程子目录 */runs/<title>/。
    2026-12-15 教训：装饰材料与构造等课程段在子目录，硬编码根 runs 会让 mux 静默跳过字幕。
    """
    candidates = [ROOT / "runs" / title / "storyboard.md"]
    candidates += sorted(ROOT.glob(f"*/runs/{title}/storyboard.md"))
    sb = next((p for p in candidates if p.exists()), None)
    if sb is None:
        return None
    texts, in_seg = [], False
    for ln in sb.read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            in_seg = ln.strip().endswith("Narration")
            continue
        if in_seg:
            m = re.match(r"^\s*(\d+)\.\s+(.*)$", ln)
            if m:
                texts.append(m.group(2).strip())
    return texts or None

def _ass_escape(s):
    return s.replace("{", "(").replace("}", ")").replace("\n", "\\N")

def _cut_index(t, bi):
    """断行点不落在 ASCII 记号/数字中间（否则 GB 55038—2025 会被切成 20/25）。"""
    def tok(ch):
        return ch.isalnum() or ch in ".—-/:"
    if bi <= 0 or bi >= len(t) or not (tok(t[bi - 1]) or tok(t[bi])):
        return bi
    for j in range(bi, max(4, bi - 14), -1):
        if t[j - 1] == " " or t[j - 1] in "，。；：、":
            return j
    for j in range(bi, min(len(t), bi + 14)):
        if t[j] == " ":
            return j + 1
    return bi


def _subtitle_line(text, width=24):
    """「｜」呼吸标记→空格；按视觉宽度手动断行（ASS WrapStyle=0 之外的保险）。"""
    t = text.replace("｜", "  ").strip()
    if len(t) <= width * 2:
        return _ass_escape(t)
    # 在最近的断点（空格/；/——）附近切两行
    best, bi = -1, width
    for i in range(width, max(width - 8, 8), -1):
        if i < len(t) and t[i] in " ；，":
            best, bi = i + 1, i + 1
            break
    if best < 0:
        for i in range(width, max(width - 8, 8), -1):
            if i < len(t) and t[i] in "：，、":
                best, bi = i + 1, i + 1
                break
    if best < 0:
        best, bi = width, width
    bi = _cut_index(t, bi)
    return _ass_escape(t[:bi]) + "\\N" + _subtitle_line(t[bi:], width)

def _build_ass(texts, tm, out_path):
    def ts(sec):
        h = int(sec // 3600); m = int(sec % 3600 // 60); s = sec % 60
        return f"{h}:{m:02d}:{s:05.2f}"
    # 字幕样式可调：密排画面（如 M6 双账本）页脚有说明时，上移并缩小避免压字。
    sub_size = int(os.environ.get("P103_SUB_SIZE", "46"))
    sub_margin_v = int(os.environ.get("P103_SUB_MARGINV", "54"))
    sub_width = int(os.environ.get("P103_SUB_WIDTH", "24"))
    lines = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080",
        "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Narr,Microsoft YaHei,{sub_size},&H00FFFFFF,&H00FFFFFF,&H00101418,&H88000000,0,0,0,0,100,100,0,0,1,2,1,2,120,120,{sub_margin_v},1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    n = min(len(texts), len(tm["starts"]), len(tm["ends"]))
    for k in range(n):
        end = tm["ends"][k] if k < n - 1 else min(tm["ends"][k], tm["starts"][k] + 14)
        lines.append(f"Dialogue: 0,{ts(tm['starts'][k])},{ts(end)},Narr,,0,0,0,,"
                     f"{_subtitle_line(texts[k], sub_width)}")
    Path(out_path).write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
    return out_path, n

# ---------- 4. mux ----------
def cmd_mux(video, timing_json, out=None):
    tm = json.loads(Path(timing_json).read_text(encoding="utf-8"))
    name = tm["title"]
    nar = AUD / f"narration_{name}.wav"
    bgm = AUD / tm["bgm"]["file"] if tm.get("bgm") else None
    vd = dur_of(video)
    inputs = ["-i", str(video), "-i", str(nar)]
    fc = []
    if bgm and bgm.exists():
        inputs += ["-stream_loop", "-1", "-i", str(bgm)]
        g = tm["bgm"].get("gain", 0.16); fi, fo = 0.8, min(1.5, vd / 4)
        # 本 ffmpeg 无 afade → volume 帧表达式做淡入淡出
        fade = f"min(1,t/{fi})*min(1,max(0,({vd:.2f}-t)/{fo:.2f}))"   # 引号内逗号免转义
        fc.append(f"[2:a]aresample=44100,aformat=channel_layouts=stereo,"
                  f"volume='{fade}':eval=frame,volume={g}[b]")
        mix = "[1:a][b]amix=inputs=2:normalize=0[m]"
    else:
        mix = "[1:a]anull[m]"
    fc.append(mix)
    fc.append("[m]loudnorm=I=-16:TP=-1.5:LRA=11[a]")   # 标签后必须 ; 分段,不能逗号续链
    out = out or str(ROOT / "base-compare" / "pattern-test" / "out" / f"final_{name}.mp4")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    # 旁白字幕：storyboard 句数与 timing 对得上才烧（2026-10-27 起）
    texts = _narration_texts(name)
    if os.environ.get("P103_BURN_SUBS", "1") == "0":
        texts = None  # 密排画面改用外挂 .ass 软轨，避免字幕压页脚/主体
    subs_note = "no"
    vf, cv = None, ["-c:v", "copy"]
    # 2026-12-17 烧字幕要重编码 → 改 GPU 硬件编码（h264_nvenc），P103_VENC=cpu 回退 libx264
    VENC = os.environ.get("P103_VENC", "nvenc").strip().lower()
    GPU_ENC = ["-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "20",
               "-b:v", "0", "-pix_fmt", "yuv420p"]
    CPU_ENC = ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p"]
    if texts and len(texts) == len(tm["starts"]):
        ass = Path(out).with_name(Path(out).stem + ".ass")
        _, n = _build_ass(texts, tm, ass)
        # 盘符冒号会被滤镜参数解析吃掉——切 cwd 用裸文件名最稳
        if os.environ.get("P103_SUB_BAND", "0") == "1":
            # 底部 72px 专用字幕条：主体缩到 1008 高，字幕只落黑条，不压页脚/图表。
            # 字幕样式配合 P103_SUB_SIZE=34 / P103_SUB_MARGINV=18 / P103_SUB_WIDTH=36。
            vf = ["-vf", f"scale=1920:1008:flags=lanczos,setsar=1,"
                         f"pad=1920:1080:0:0:color=0x101418,ass={ass.name}"]
            subs_note = f"band({n})"
        else:
            vf = ["-vf", f"ass={ass.name}"]
            subs_note = f"yes({n})"
        cv = CPU_ENC if VENC == "cpu" else GPU_ENC
    elif texts:
        print(f"subs: skip —— storyboard {len(texts)} 句 ≠ timing {len(tm['starts'])} 句")
    cmd = [_ffmpeg_path(), "-y", *inputs, "-filter_complex", ";".join(fc)]
    if vf:
        cmd += vf
    cmd += ["-map", "0:v", "-map", "[a]", *cv, "-c:a", "aac", "-b:a", "192k",
            "-t", str(vd), str(out)]
    try:
        run(cmd, cwd=str(ass.parent) if vf else None)
    except RuntimeError as e:
        if cv is GPU_ENC:                      # nvenc 失败 → 回落 libx264 再跑一次
            print("mux: nvenc 编码失败，回落 libx264:", str(e)[-200:], flush=True)
            cmd = [_ffmpeg_path(), "-y", *inputs, "-filter_complex", ";".join(fc)]
            if vf:
                cmd += vf
            cmd += ["-map", "0:v", "-map", "[a]", *CPU_ENC, "-c:a", "aac", "-b:a", "192k",
                    "-t", str(vd), str(out)]
            run(cmd, cwd=str(ass.parent) if vf else None)
            subs_note += "+x264"
        else:
            raise
    print("final:", out, f"{dur_of(out):.2f}s  bgm={'yes' if bgm else 'no'}  subs={subs_note}")
    return out

# ---------- 5. BPM 估计 ----------
def cmd_bgm(path):
    import numpy as np
    r = subprocess.run([_ffmpeg_path(), "-v", "error", "-i", str(path), "-t", "60",
                        "-f", "f32le", "-ac", "1", "-ar", "22050", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, dtype=np.float32); x = x[: 22050 * 60]
    hop, win = 512, 2048
    n = (len(x) - win) // hop
    env = np.array([np.abs(x[i * hop: i * hop + win]).mean() for i in range(n)])
    env = np.diff(env); env[env < 0] = 0
    env = env / (env.max() + 1e-9)
    fps = 22050 / hop
    lag_min, lag_max = int(fps * 60 / 180), int(fps * 60 / 60)   # 180..60 BPM
    ac = np.correlate(env, env, "full")[len(env) - 1:]
    seg = ac[lag_min:lag_max]
    peak = lag_min + int(np.argmax(seg))
    bpm = 60 * fps / peak
    while bpm > 180: bpm /= 2
    while bpm < 60: bpm *= 2
    print(f"{Path(path).name}: ~{bpm:.0f} BPM")
    return round(bpm)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "tts": cmd_tts(sys.argv[2])
    elif cmd == "narration": cmd_narration(sys.argv[2])
    elif cmd == "audit": cmd_audit(sys.argv[2], sys.argv[3])
    elif cmd == "mux": cmd_mux(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    elif cmd == "bpm": cmd_bgm(sys.argv[2])
    else: print(__doc__)
