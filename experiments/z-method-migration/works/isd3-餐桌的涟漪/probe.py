# -*- coding: utf-8 -*-
"""isd3 交互探针 v2：
- 拖动点改为按 values 算出的桌面屏幕坐标（不依赖 bbox 中心）
- grip 键盘测试后按 Escape 退出，再测全局键
- 用两个不同拖动位置对照源码 layout() 模型的手算值（验证真实计算）
"""
import sys, os

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
from pathlib import Path

FILE = os.path.realpath(sys.argv[1] if len(sys.argv) > 1 else "out/isd3_沈家的餐桌.html")
URL = Path(FILE).as_uri()
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), str(detail)))
    print(("PASS " if ok else "FAIL ") + name + (("  | " + str(detail)) if detail else ""))


# 源码 layout() 的独立复算（毫米）
def expect_gap(x, y):
    L, R, T, B = x - 1350, x + 1350, y - 1000, y + 1000
    gaps = [L, 4800 - R, T, 3900 - B]
    cx_, cy_ = L - 350, T - 1400
    if cx_ <= 0 or cy_ <= 0:
        gaps.append(cx_ if cx_ >= cy_ else cy_)
    sx, sy = L - 1950, 2950 - B
    if sx <= 0 or sy <= 0:
        gaps.append(sx if sx > sy else sy)
    return min(gaps)


with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    ctx = browser.new_context(viewport={"width": 1440, "height": 810}, offline=True)
    page = ctx.new_page()
    page.goto(URL)
    page.wait_for_timeout(400)

    # —— 1. 等桌子入场就位（1.6s），再拖 ——
    page.wait_for_timeout(1600)
    v0 = page.evaluate("() => window.show.read().values")
    check("初始值", abs(v0["tableX"] - 2.15) < 1e-6 and abs(v0["tableY"] - 2.0) < 1e-6, v0)
    check("打开后自动播放", page.evaluate("() => window.show.read().playing"), "")

    # 桌面中心的屏幕坐标：world CTM + values
    def table_screen(vx, vy):
        return page.evaluate("""([vx, vy]) => {
            const m = document.getElementById('world').getScreenCTM();
            const pt = document.getElementById('drawing').createSVGPoint();
            pt.x = vx * 1000; pt.y = vy * 1000;
            const q = pt.matrixTransform(m);
            return [q.x, q.y, m.a];
        }""", [vx, vy])

    cx, cy, scale = table_screen(v0["tableX"], v0["tableY"])
    page.mouse.move(cx, cy)
    page.mouse.down()
    tx, ty, _ = table_screen(2.95, 1.70)  # 拖到位置 A
    for i in range(1, 13):
        page.mouse.move(cx + (tx - cx) * i / 12, cy + (ty - cy) * i / 12)
        page.wait_for_timeout(35)
    page.mouse.up()
    page.wait_for_timeout(250)
    vA = page.evaluate("() => window.show.read().values")
    check("拖动到位（2.95, 1.70）", abs(vA["tableX"] - 2.95) < 0.03 and abs(vA["tableY"] - 1.70) < 0.03, vA)
    check("拖动即暂停", not page.evaluate("() => window.show.read().playing"), "")
    check("拖动置 touched", vA.get("touched") == 1, vA)

    # 位置 A 的收尾检查单：对照手算
    page.evaluate("() => window.show.go('keep')")
    page.wait_for_timeout(350)
    slipA = page.evaluate("() => (document.querySelector('.slip') || document.body).textContent.replace(/\\s+/g, ' ')")
    expA = expect_gap(2950, 1700)
    gotA = page.evaluate("""() => {
        const m = (document.querySelector('.slip') || document.body).textContent.match(/＝\\s*(-|−|－)?\\s*(\\d+)\\s*毫米/);
        return m ? parseInt(m[2]) * (m[1] ? -1 : 1) : null;
    }""")
    check(f"位置A 最窄段=手算值 {expA}", gotA == expA, f"显示={gotA}")

    # —— 2. 第二条路径：grip 键盘连续移动到位置 B ——
    page.evaluate("() => window.show.go('ripple')")
    page.evaluate("() => document.getElementById('grip').focus()")
    for _ in range(14):  # ArrowRight+shift = +0.1 ×14 = +1.4 → 2.95+1.4=4.35 → clamp 3.6... 用普通键
        page.keyboard.press("Shift+ArrowRight" if False else "ArrowRight")
    # 14×0.025=0.35 → x=3.3；再上移 14 步 → y=1.35
    for _ in range(14):
        page.keyboard.press("ArrowUp")
    vB = page.evaluate("() => window.show.read().values")
    check("键盘移动到位（3.3, 1.35）", abs(vB["tableX"] - 3.30) < 0.01 and abs(vB["tableY"] - 1.35) < 0.01, vB)
    page.keyboard.press("Escape")  # 退出 grip 键盘模式
    page.wait_for_timeout(100)
    focused = page.evaluate("() => document.activeElement && document.activeElement.id")
    check("Escape 退出 grip 焦点", focused != "grip", focused)

    # —— 3. 全局方向键切幕 + 空格 ——
    idx = page.evaluate("() => window.show.read().index")
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(120)
    idx2 = page.evaluate("() => window.show.read().index")
    check("全局方向键切幕", idx2 == idx + 1, f"{idx} -> {idx2}")
    page.evaluate("() => window.show.play()")
    page.keyboard.press("Space")
    page.wait_for_timeout(120)
    check("空格切换播放", not page.evaluate("() => window.show.read().playing"), "")

    # —— 4. 越界拖动钳制 ——
    cx, cy, scale = table_screen(3.3, 1.35)
    page.mouse.move(cx, cy)
    page.mouse.down()
    fx, fy, _ = table_screen(6.0, 5.0)
    page.mouse.move(fx, fy, steps=12)
    page.mouse.up()
    vC = page.evaluate("() => window.show.read().values")
    check("越界钳制 (≤3.6, ≤3.05)", vC["tableX"] <= 3.6 and vC["tableY"] <= 3.05, vC)

    # —— 5. 重置 ——
    page.evaluate("() => window.show.reset()")
    vr = page.evaluate("() => window.show.read().values")
    check("重置恢复", abs(vr["tableX"] - 2.15) < 1e-6 and abs(vr["tableY"] - 2.0) < 1e-6 and not vr.get("touched"), vr)

    # —— 6. 位置 B 检查单（第二条路径的手算对照）——
    page.evaluate("() => window.show.set({tableX: 3.3, tableY: 1.35, touched: 1})")
    page.evaluate("() => window.show.go('keep')")
    page.wait_for_timeout(350)
    expB = expect_gap(3300, 1350)
    gotB = page.evaluate("""() => {
        const m = (document.querySelector('.slip') || document.body).textContent.match(/＝\\s*(-|−|－)?\\s*(\\d+)\\s*毫米/);
        return m ? parseInt(m[2]) * (m[1] ? -1 : 1) : null;
    }""")
    check(f"位置B 最窄段=手算值 {expB}", gotB == expB, f"显示={gotB}")

    # —— 7. 快速连按无异常 ——
    err = []
    page.on("pageerror", lambda e: err.append(str(e)))
    for _ in range(8):
        page.evaluate("() => window.show.next()")
        page.wait_for_timeout(25)
    check("快速连按 next 无异常", not err, err[:2])

    browser.close()

fails = [r for r in results if not r[1]]
print(f"\n==== 探针 v2：{len(results) - len(fails)}/{len(results)} 通过 ====")
if fails:
    for n, _, d in fails:
        print("FAIL:", n, d)
    sys.exit(1)
