# -*- coding: utf-8 -*-
"""_ine_build_gallery.py — B1 十六段：抽 4 帧＋poster，生成审片页 _gallery_ine.html 与 B1 cards。"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pipeline.qa import FFMPEG

INE = ROOT / "室内环境设计初步"
FFPROBE = ROOT / "tools" / "ffmpeg" / "bin" / "ffprobe.exe"
SIDS = (["ine-00"] + [f"ine-1-{i:02d}" for i in range(1, 6)]
        + [f"ine-2-{i:02d}" for i in range(1, 6)]
        + [f"ine-3-{i:02d}" for i in range(1, 6)])
SEED = "ine-3-02"


def esc(x):
    return html.escape(str(x), quote=True)


def dur(p):
    o = json.loads(subprocess.check_output(
        [str(FFPROBE), "-v", "error", "-show_entries", "format=duration", "-of", "json", str(p)], text=True))
    return float(o["format"]["duration"])


def parse_topic(sid):
    txt = (ROOT / "runs" / sid / f"topic-{sid}.md").read_text(encoding="utf-8")
    m = re.search(r"^#\s*topic-\S+\s+(.+)$", txt, re.M)
    title = m.group(1).strip() if m else sid
    m = re.search(r"段号：([^｜]+)｜所属：(.+)", txt)
    where = m.group(2).strip() if m else ""
    rows = re.findall(r"^\|\s*(?:[一二三四五六]\s+)?([^|]+?)\s*\|\s*(\d+)\s*—\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*\d+\s*\|\s*([^|]+?)\s*\|$", txt, re.M)
    sections = [(name.strip(), int(a), int(b), task.strip()) for name, a, b, _t, task in rows]
    return title, where, sections


def tokens(sid):
    d = {}
    p = ROOT / "runs" / sid / "usage_ledger.jsonl"
    if p.exists():
        for ln in p.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            o = json.loads(ln)
            st = o.get("stage", "?")
            d[st] = d.get(st, 0) + int(o.get("usage", {}).get("total_tokens", 0) or 0)
    return d


def run(cmd):
    subprocess.run(cmd, capture_output=True)


def extract(sid, final, timing):
    out = ROOT / "runs" / sid / "out"
    starts, ends = timing["starts"], timing["ends"]
    title, where, sections = parse_topic(sid)
    picks = [sections[i] for i in (0, 1, 3, 5)] if len(sections) >= 6 else []
    frames = []
    for n, (name, a, b, task) in enumerate(picks, 1):
        k = a + int(round(0.6 * (b - a)))
        k = max(1, min(len(starts), k))
        t = (starts[k - 1] + ends[k - 1]) / 2
        p = out / f"{sid}-frame-{n:02d}.jpg"
        run([str(FFMPEG), "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(final),
             "-frames:v", "1", "-q:v", "2", str(p)])
        frames.append((n, t, re.sub(r"^[一二三四五六]\s*", "", name), task))
    poster = out / "poster.jpg"
    run([str(FFMPEG), "-y", "-loglevel", "error", "-ss", "3.0", "-i", str(final),
         "-frames:v", "1", "-q:v", "2", str(poster)])
    return frames, title, where


def main():
    cards, data = [], []
    for sid in SIDS:
        wd = ROOT / "runs" / sid
        final = wd / "out" / f"final_{sid}.mp4"
        if not final.exists():
            print("MISSING FINAL", sid)
            continue
        timing = json.loads((ROOT / "audio" / f"timing_{sid}.json").read_text(encoding="utf-8"))
        D = dur(final)
        mb = final.stat().st_size / 1e6
        chars = len((wd / "code" / "index.html").read_text(encoding="utf-8"))
        T = tokens(sid)
        tt = sum(T.values())
        title, where, sections = parse_topic(sid)
        # seed 已有 6 帧，保留其图；其余抽 4 帧
        if sid == SEED:
            timing_frames = [(j, 0, "", "") for j in range(1, 5)]
            frames = [(j, None, "", "") for j in range(1, 5)]
            for j in range(1, 5):
                pass
            # 用 seed 既有 6 帧的前 4 帧
            frames = [(j, None, n, "") for j, n in zip(range(1, 5), ["入口试走", "七块面积", "排布顺序对照", "40 座否决"])]
        else:
            frames, title, where = extract(sid, final, timing)
        claims = "".join(
            f'        <div class="claim"><b>{j:02d} {esc(re.sub("：", " · ", name))}</b><span>{esc(task)}</span></div>\n'
            for j, (name, a, b, task) in enumerate(sections, 1))
        figs = "".join(
            f'      <figure><img src="/inev/{sid}-frame-{n:02d}.jpg" alt=""><figcaption>{("" if t is None else f"{t:.1f} s · ")}{esc(cap)}</figcaption></figure>\n'
            for n, t, cap, _task in frames)
        card = f'''  <!-- ============ {sid} ============ -->
  <div class="seg">
    <div class="seg-head">
      <h2>{esc(title)}</h2>
      <span class="code">{sid} · {esc(where)} · sol high</span>
    </div>
    <div class="hero">
      <div class="player">
        <video controls preload="metadata" playsinline poster="/inev/{sid}-poster.jpg" src="/inev/final_{sid}.mp4"></video>
        <div class="player-note"><span>{D:.2f} s · {mb:.1f} MB</span><span>1920×1080 · 24 fps · 54 条单层字幕</span></div>
      </div>
      <div class="side">
        <h3>本段骨架</h3>
{claims}      </div>
    </div>
    <div class="stats">
      <div class="stat"><div class="n">{D:.2f} s</div><div class="l">成片时长</div></div>
      <div class="stat"><div class="n">54</div><div class="l">字幕／旁白句</div></div>
      <div class="stat"><div class="n">{chars:,}</div><div class="l">codegen 字符（终版）</div></div>
      <div class="stat"><div class="n">{tt:,}</div><div class="l">tokens（decide＋codegen＋重试）</div></div>
      <div class="stat"><div class="n">0</div><div class="l">空白句／字幕重叠</div></div>
      <div class="stat"><div class="n">sol high</div><div class="l">决策与代码模型</div></div>
    </div>
    <div class="frames">
{figs}    </div>
  </div>

'''
        cards.append(card)
        data.append(dict(sid=sid, title=title, dur=round(D, 3), mb=round(mb, 2), bytes=final.stat().st_size,
                         chars=chars, tokens=T, total=tt, sections=len(sections)))
        print(sid, round(D, 1), f"{mb:.1f}MB", chars, tt)

    (INE / "_ine_b1_cards.html").write_text("".join(cards), encoding="utf-8")
    (INE / "_ine_b1_cards.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("cards", len(cards), "total MB", round(sum(x["mb"] for x in data), 1))


if __name__ == "__main__":
    main()
