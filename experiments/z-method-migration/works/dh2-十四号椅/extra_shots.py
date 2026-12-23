# -*- coding: utf-8 -*-
"""补充截图：第4幕末(计数应=36、图章应出现)、第6幕、手机打开。"""
import sys
from playwright.sync_api import sync_playwright
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
url = Path("out/dh2_十四号椅.html").resolve().as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    ctx = b.new_context(viewport={"width": 1440, "height": 810}, offline=True)
    pg = ctx.new_page()
    pg.goto(url)
    pg.wait_for_timeout(300)
    for tag, sid, t in [("scene4end", 3, 9.5), ("scene6mid", 5, 4.0), ("scene4t2", 3, 2.0)]:
        pg.evaluate("([i,t]) => { window.show.go(i); window.show.pause(); "
                    "window.show.seek(window.show.read().time + t) }", [sid, t])
        pg.wait_for_timeout(250)
        pg.screenshot(path=f"checks/x-{tag}.png")
        print(tag, "done")
    ctx.close()
    ctx2 = b.new_context(viewport={"width": 390, "height": 844},
                         has_touch=True, offline=True)
    pg2 = ctx2.new_page()
    pg2.goto(url)
    pg2.wait_for_timeout(300)
    pg2.evaluate("() => { window.show.go(3); window.show.pause(); "
                 "window.show.seek(window.show.read().time + 9.5) }")
    pg2.wait_for_timeout(250)
    pg2.screenshot(path="checks/x-phone-scene4end.png")
    print("phone-scene4end done")
    b.close()
