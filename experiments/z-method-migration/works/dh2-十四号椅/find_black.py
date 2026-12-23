# -*- coding: utf-8 -*-
"""定位残留黑像素的元素归属。"""
from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

im = Image.open("checks/desktop-open.png").convert("RGB")
w, h = im.size
pts = [(x, y) for y in range(0, h, 3) for x in range(0, w, 3) if sum(im.getpixel((x, y))) < 90]
print("黑像素(3步采样)数量:", len(pts))
if pts:
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    print("bbox:", (min(xs), min(ys), max(xs), max(ys)))
    from collections import Counter
    print("x 直方:", Counter([p[0] // 60 * 60 for p in pts]).most_common(6))
    print("y 直方:", Counter([p[1] // 60 * 60 for p in pts]).most_common(6))

url = Path("out/dh2_十四号椅.html").resolve().as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    pg = b.new_context(viewport={"width": 1440, "height": 810}, offline=True).new_page()
    pg.goto(url)
    pg.wait_for_timeout(400)
    for pt in [(770, 160), (1070, 430), (810, 260)]:
        hits = pg.evaluate(
            "([x,y]) => document.elementsFromPoint(x,y).slice(0,4).map(e=>e.tagName+(e.id?'#'+e.id:''))", pt)
        print(pt, "=>", hits)
    b.close()
