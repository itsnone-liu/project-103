# -*- coding: utf-8 -*-
"""dhz-c2-05 z 方法 QA 链（视频版）：
  sheet  — 按幕抽帧拼 contact sheet（供视觉复核）
  band   — 字幕带禁区扫描（y 880–1020 不许有墨色文字像素）
  stat   — 单帧区域墨量统计（数值审计辅助）
用法: python qa.py sheet|band|stat ...
"""
import sys, os, json, glob
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent.parent
TIMING = ROOT / "audio" / "timing_dhz-c2-05.json"
FRAMES = BASE / "out" / "frames"
CHECKS = BASE / "checks"
CHECKS.mkdir(exist_ok=True)
FPS = 24

# 六幕的句号范围（1-based，含）：幕起 = narr_starts[句-1]
SCENES = [("一 扉页", 1, 6), ("二 霍乱地图", 7, 18), ("三 玫瑰图", 19, 30),
          ("四 行军图", 31, 43), ("五 优图原则", 44, 49), ("六 回收", 50, 54)]


def _lum(px):
    r, g, b = px[0], px[1], px[2]
    return 0.299 * r + 0.587 * g + 0.114 * b


def _starts():
    tm = json.load(open(TIMING, encoding="utf-8"))
    return [round(x, 3) for x in tm["starts"]] + [tm["total"]]


def cmd_sheet():
    from PIL import Image
    starts = _starts()
    total = starts[-1]
    for name, s0, s1 in SCENES:
        t0, t1 = starts[s0 - 1], (starts[s1] if s1 < len(starts) else total)
        ts = [t0 + (t1 - t0) * f for f in (0.02, 0.2, 0.4, 0.6, 0.8, 0.98)]
        thumbs = []
        for t in ts:
            i = min(int(t * FPS), 10 ** 9)
            p = FRAMES / f"f{i:05d}.jpg"
            if not p.exists():
                continue
            im = Image.open(p).convert("RGB")
            im.thumbnail((640, 360))
            thumbs.append((t, im))
        if not thumbs:
            print(f"[{name}] 无帧"); continue
        W = 3; H = (len(thumbs) + W - 1) // W
        sheet = Image.new("RGB", (W * 650, H * 380), "#333")
        for k, (t, im) in enumerate(thumbs):
            sheet.paste(im, ((k % W) * 650 + 5, (k // W) * 380 + 5))
        out = CHECKS / f"sheet_{SCENES.index((name, s0, s1)) + 1:02d}.png"
        sheet.save(out)
        print(f"[{name}] {t0:.0f}-{t1:.0f}s -> {out.name}  ({len(thumbs)} 帧)")


def cmd_band(step=6):
    """字幕带禁区：y 880–1020，墨色像素占比 > 0.5% 即上报。"""
    from PIL import Image
    files = sorted(FRAMES.glob("f*.jpg"))[::step]
    bad = []
    for p in files:
        im = Image.open(p).convert("RGB")
        n = dark = 0
        for y in range(880, 1020, 2):
            for x in range(60, 1860, 2):
                n += 1
                if _lum(im.getpixel((x, y))) < 100:
                    dark += 1
        ratio = dark / n
        if ratio > 0.005:
            bad.append((p.name, round(ratio, 4)))
    print(f"band 扫描 {len(files)} 帧（每 {step} 帧采样）：越界 {len(bad)} 帧")
    for b in bad[:20]:
        print("  ", b)


def cmd_stat(frame_idx, x0, y0, x1, y1, dark_thr=100):
    """单帧区域墨统计 + 逐列墨行数（带宽测量用）。"""
    from PIL import Image
    p = FRAMES / f"f{int(frame_idx):05d}.jpg"
    im = Image.open(p).convert("RGB")
    dark_rows = []
    for x in range(int(x0), int(x1)):
        c = 0
        for y in range(int(y0), int(y1)):
            if _lum(im.getpixel((x, y))) < dark_thr:
                c += 1
        dark_rows.append(c)
    print(f"帧 {frame_idx} 区域 ({x0},{y0})-({x1},{y1})")
    print("逐列墨高(前120列):", dark_rows[:120])
    print("最大墨高:", max(dark_rows) if dark_rows else 0, " 墨高>3的列数:",
          sum(1 for c in dark_rows if c > 3))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    if cmd == "sheet":
        cmd_sheet()
    elif cmd == "band":
        cmd_band(int(sys.argv[2]) if len(sys.argv) > 2 else 6)
    elif cmd == "stat":
        cmd_stat(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]),
                 int(sys.argv[5]), int(sys.argv[6]))
