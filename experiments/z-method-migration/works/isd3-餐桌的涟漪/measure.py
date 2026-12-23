# -*- coding: utf-8 -*-
"""量底部间距：caption 与 plan 区域的真实距离，以及第3幕路径线颜色。"""
import sys, os

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
from pathlib import Path

URL = Path(os.path.realpath("out/isd3_沈家的餐桌.html")).as_uri()

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    ctx = browser.new_context(viewport={"width": 1440, "height": 810}, offline=True)
    page = ctx.new_page()
    page.goto(URL)
    page.evaluate("() => window.show.pause()")
    page.evaluate("() => window.show.go('dinner')")
    page.wait_for_timeout(300)
    info = page.evaluate("""() => {
      const cap = document.querySelector('.caption');
      const sec = document.querySelector('.stage') || document.querySelector('section');
      const svg = document.querySelector('svg');
      const r = el => { const b = el.getBoundingClientRect(); return {t: +b.top.toFixed(1), b: +b.bottom.toFixed(1), h: +b.height.toFixed(1)}; };
      return { caption: r(cap), svg: r(svg), section: sec ? r(sec) : null,
               capCss: getComputedStyle(cap).margin, pad: getComputedStyle(cap).padding,
               svgViewBox: svg.getAttribute('viewBox') };
    }""")
    print("布局测量:", info)

    page.evaluate("() => window.show.go('walk')")
    page.wait_for_timeout(300)
    colors = page.evaluate("""() => {
      const out = {};
      for (const id of ['trail', 'probe', 'measurement']) {
        const g = document.getElementById(id);
        if (g) {
          out[id] = [...g.querySelectorAll('path,circle,line')].slice(0, 4).map(el => el.getAttribute('stroke') || 'inherit');
        }
      }
      return out;
    }""")
    print("路径线 stroke:", colors)
    browser.close()
