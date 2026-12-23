# -*- coding: utf-8 -*-
"""量字幕与图内红色状态文字的真实矩形关系。"""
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
    page.evaluate("() => window.show.go('walk')")
    page.wait_for_timeout(300)
    info = page.evaluate("""() => {
      const cap = document.querySelector('.caption p');
      const svg = document.getElementById('drawing');
      const planWrap = svg.closest('div');
      const rect = el => { const b = el.getBoundingClientRect(); return {t: +b.top.toFixed(1), b: +b.bottom.toFixed(1), x: +b.left.toFixed(1), r: +b.right.toFixed(1)}; };
      // 图内含"最窄段"的红色文字
      let red = null, roomName = null;
      for (const t of svg.querySelectorAll('text')) {
        const s = t.textContent || '';
        if (!red && s.includes('最窄段')) red = rect(t);
        if (!roomName && s.includes('客餐厅平面')) roomName = rect(t);
      }
      return { caption: rect(cap), svg: rect(svg), planWrap: rect(planWrap),
               red: red, roomName: roomName, viewBox: svg.getAttribute('viewBox') };
    }""")
    print(info)
    browser.close()
