# -*- coding: utf-8 -*-
"""dhzb-c2-05（B 版）QA 链：sheet / band。五幕按模型自写分镜（01-10/11-22/23-38/39-54/55-60）。"""
import sys, json
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent.parent
TIMING = ROOT / "audio" / "timing_dhzb-c2-05.json"
FRAMES = BASE / "out" / "frames"
CHECKS = BASE / "checks"
CHECKS.mkdir(exist_ok=True)
FPS = 24
SCENES = [("一 变成图", 1, 10), ("二 地图举证", 11, 22), ("三 玫瑰说服", 23, 38),
          ("四 战役叙事", 39, 54), ("五 优图原则", 55, 60)]


def _lum(px):
    return 0.299 * px[0] + 0.587 * px[1] + 0.114 * px[2]


def _starts():
    tm = json.load(open(TIMING, encoding="utf-8"))
    return [round(x, 3) for x in tm["starts"]] + [tm["total"]]


def cmd_sheet():
    starts = _starts()
    for name, s0, s1 in SCENES:
        t0, t1 = starts[s0 - 1], starts[s1]
        ts = [t0 + (t1 - t0) * f for f in (0.02, 0.2, 0.4, 0.6, 0.8, 0.98)]
        thumbs = []
        for t in ts:
            p = FRAMES / f"f{int(t * FPS):05d}.jpg"
            if p.exists():
                im = Image.open(p).convert("RGB")
                im.thumbnail((640, 360))
                thumbs.append(im)
        if not thumbs:
            print(f"[{name}] 无帧"); continue
        W = 3
        H = (len(thumbs) + W - 1) // W
        sheet = Image.new("RGB", (W * 650, H * 380), "#333")
        for k, im in enumerate(thumbs):
            sheet.paste(im, ((k % W) * 650 + 5, (k // W) * 380 + 5))
        sheet.save(CHECKS / f"sheet_{SCENES.index((name, s0, s1)) + 1:02d}.png")
        print(f"[{name}] {t0:.0f}-{t1:.0f}s ok")


def cmd_band(step=6):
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
        if dark / n > 0.005:
            bad.append((p.name, round(dark / n, 4)))
    print(f"band 扫描 {len(files)} 帧：越界 {len(bad)} 帧")
    for b in bad[:20]:
        print("  ", b)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    if cmd == "sheet":
        cmd_sheet()
    else:
        cmd_band(int(sys.argv[2]) if len(sys.argv) > 2 else 6)
