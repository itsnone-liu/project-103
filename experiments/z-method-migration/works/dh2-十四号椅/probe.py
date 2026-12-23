# -*- coding: utf-8 -*-
"""dh2 交互探针：拖动拆装、点数真实计算、touched 跨幕沿用、结尾语切换、
键盘路径、越界钳制、重置恢复。"""
import sys, os, re

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
from pathlib import Path

FILE = os.path.realpath(sys.argv[1] if len(sys.argv) > 1 else "out/dh2_十四号椅.html")
URL = Path(FILE).as_uri()
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), str(detail)))
    print(("PASS " if ok else "FAIL ") + name + (("  | " + str(detail)) if detail else ""))


with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    ctx = browser.new_context(viewport={"width": 1440, "height": 810}, offline=True)
    page = ctx.new_page()
    page.goto(URL)
    page.wait_for_timeout(400)

    v0 = page.evaluate("() => window.show.read().values")
    check("初始值 spread=0 / touched=0", v0 == {"spread": 0, "touched": 0}, v0)
    check("打开后自动播放", page.evaluate("() => window.show.read().playing"), "")

    # —— 1. 从椅子中心向下拖：spread 增加 ——
    box = page.locator("#grip").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.mouse.move(cx, cy)
    page.mouse.down()
    for i in range(1, 11):
        page.mouse.move(cx, cy + 22 * i)
        page.wait_for_timeout(30)
    v1 = page.evaluate("() => window.show.read().values")
    check("向下拖 → spread 增加", v1["spread"] > 0.15, v1)
    check("拖动即暂停", not page.evaluate("() => window.show.read().playing"), "")
    check("拖动置 touched", v1.get("touched") == 1, v1)
    page.mouse.up()
    page.wait_for_timeout(150)

    # —— 2. 点数真实计算：三个 spread 档位对照源码 inventory() ——
    # thresholds=[.085,.19,.285,.375,.49,.60]; hardware: s>=.10+i*.062 (i<10 螺钉, 10-11 垫圈)
    def expected(s):
        act = sum(1 for v in [.085, .19, .285, .375, .49, .60] if s >= v)
        hw = sum(1 for i in range(12) if s >= .10 + i * .062)
        return act, hw if hw <= 10 else 10, max(0, hw - 10)

    def reading_counts():
        txt = page.evaluate("() => document.getElementById('reading').textContent")
        m = re.search(r"已分离\s*(\d+)\s*个木件\s*·\s*(\d+)\s*个螺钉\s*·\s*(\d+)\s*个垫圈", txt)
        return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None

    for s in (0.3, 0.82, 0.12):
        page.evaluate(f"() => window.show.set({{'spread': {s}, 'touched': 1}})")
        page.evaluate("() => window.show.go('explode')")
        page.wait_for_timeout(200)
        got = reading_counts()
        exp = expected(s)
        check(f"spread={s} 点数=源码复算 {exp}", got == exp, f"显示={got}")

    # —— 3. spread 跨幕沿用（蒸汽/包装/工厂幕都保留观众值）——
    page.evaluate("() => window.show.set({spread: 0.5, touched: 1})")
    page.evaluate("() => window.show.go('steam')")
    page.wait_for_timeout(150)
    sv = page.evaluate("() => window.show.read().values.spread")
    check("观众爆炸度跨幕沿用", sv == 0.5, sv)

    # —— 4. 结尾语随 touched 切换（渲染在 SVG 内，不在 #words）——
    page.evaluate("() => window.show.go('keep')")
    page.evaluate("() => window.show.seek(window.show.read().time + 3)")
    page.wait_for_timeout(200)
    sub_t = page.evaluate("() => document.getElementById('art').textContent")
    check("touched 结尾语", "你刚才拆开的样子" in sub_t, sub_t[:60])

    page.evaluate("() => window.show.reset()")
    page.evaluate("() => window.show.go('keep')")
    page.evaluate("() => window.show.pause()")
    page.wait_for_timeout(200)
    sub_u = page.evaluate("() => document.getElementById('art').textContent")
    check("未动过结尾语", "回去拖一下" in sub_u, sub_u[:40])

    # —— 5. 键盘：grip 方向键微调 ——
    page.evaluate("() => window.show.go('explode')")
    page.evaluate("() => document.getElementById('grip').focus()")
    b = page.evaluate("() => window.show.read().values.spread")
    page.keyboard.press("ArrowDown")
    page.wait_for_timeout(80)
    a = page.evaluate("() => window.show.read().values.spread")
    check("grip 方向键 +0.025", abs((a - b) - 0.025) < 1e-6, f"{b} -> {a}")
    page.keyboard.press("Escape")
    page.wait_for_timeout(80)
    check("Escape 交还键盘", page.evaluate("() => document.activeElement && document.activeElement.id") != "grip", "")

    # —— 6. 全局键：方向键切幕 + 空格 ——
    idx = page.evaluate("() => window.show.read().index")
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(120)
    idx2 = page.evaluate("() => window.show.read().index")
    check("全局方向键切幕", idx2 == idx + 1, f"{idx} -> {idx2}")
    page.evaluate("() => window.show.play()")
    page.keyboard.press("Space")
    page.wait_for_timeout(120)
    check("空格切换播放/暂停", not page.evaluate("() => window.show.read().playing"), "")

    # —— 7. 越界拖动钳制到 [0,1] ——
    box = page.locator("#grip").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.mouse.move(cx, cy)
    page.mouse.down()
    page.mouse.move(cx + 2000, cy + 2000, steps=12)
    page.mouse.up()
    v2 = page.evaluate("() => window.show.read().values")
    check("越界钳制 spread<=1", v2["spread"] <= 1.0, v2)

    # —— 8. 重置恢复 ——
    page.evaluate("() => window.show.reset()")
    vr = page.evaluate("() => window.show.read().values")
    check("重置恢复初始值", vr == {"spread": 0, "touched": 0}, vr)

    # —— 9. 快速连按无异常 ——
    err = []
    page.on("pageerror", lambda e: err.append(str(e)))
    for _ in range(8):
        page.evaluate("() => window.show.next()")
        page.wait_for_timeout(25)
    check("快速连按 next 无异常", not err, err[:2])

    browser.close()

fails = [r for r in results if not r[1]]
print(f"\n==== 探针：{len(results) - len(fails)}/{len(results)} 通过 ====")
if fails:
    for n, _, d in fails:
        print("FAIL:", n, d)
    sys.exit(1)
