# -*- coding: utf-8 -*-
"""isd3 自动检查：复刻 z-interactive-ppt check.cjs 的检查逻辑（Python + Playwright/Edge）。
用法: python check.py 成品.html 截图目录
检查：离线加载、桌面+窄屏截图、控制台零报错、零外部依赖、横向溢出、
      window.show 逐幕定位/播放/暂停/重置（值恢复）。
"""
import sys, os, time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
from pathlib import Path


def main():
    if len(sys.argv) < 3:
        raise SystemExit("用法: python check.py 成品.html 截图目录")
    file = os.path.realpath(sys.argv[1])
    outdir = Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    url = Path(file).as_uri()

    errors = set()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        try:
            for label, width, height, touch in [
                ("desktop", 1440, 810, False),
                ("phone", 390, 844, True),
            ]:
                context = browser.new_context(
                    viewport={"width": width, "height": height},
                    has_touch=touch, offline=True, service_workers="block",
                )
                page = context.new_page()
                page.set_default_timeout(15000)
                page.on("pageerror", lambda e, lb=label: errors.add(f"{lb} {e}"))
                page.on("console", lambda m, lb=label: (
                    errors.add(f"{lb} {m.text[:200]}") if m.type == "error" else None))
                page.on("request", lambda r, lb=label, u=url: (
                    errors.add(f"{lb} 外部依赖 {str(r.url).split('?')[0][:160]}")
                    if not str(r.url).startswith(("data:", "blob:", "about:"))
                    and str(r.url).split("#")[0] != u else None))
                page.goto(url)
                page.evaluate("async () => { await document.fonts.ready; "
                              "await Promise.all([...document.images].map(img => img.decode())) }")

                def shot(name):
                    page.evaluate("() => new Promise(r => requestAnimationFrame("
                                  "() => requestAnimationFrame(() => r())))")
                    page.evaluate("""async () => {
                        const transitions = document.getAnimations().filter(a => a instanceof CSSTransition)
                        if (transitions.length) await Promise.race([
                          Promise.allSettled(transitions.map(a => a.finished)),
                          new Promise(r => setTimeout(r, 800))])
                    }""")
                    if page.evaluate("() => document.documentElement.scrollWidth > innerWidth + 2"):
                        errors.add(f"{label}/{name} 页面横向溢出")
                    page.screenshot(path=str(outdir / f"{label}-{name}.png"))

                shot("open")
                count = page.evaluate("""() => {
                    const s = window.show
                    if (typeof s?.read !== 'function' || typeof s?.seek !== 'function') return 0
                    s.reset(); s.seek(s.read().duration)
                    const n = s.read().index + 1
                    s.reset(); return n
                }""")
                if count:
                    initial = page.evaluate("() => window.show.read().values")
                    for i in range(count):
                        page.evaluate("n => window.show.go(n)", i)
                        shot(f"enter-{i+1}")
                        info = page.evaluate("""() => {
                            const s = window.show, f = s.read()
                            s.seek(f.time + f.seconds / 2)
                            const { index, p, playing } = s.read()
                            return { index, p, playing }
                        }""")
                        assert info["index"] == i and abs(info["p"] - 0.5) < 1e-5 and not info["playing"], \
                            f"{label} 第{i+1}幕定位断言失败: {info}"
                        shot(f"scene-{i+1}")
                    page.evaluate("() => window.show.seek(window.show.read().duration)")
                    assert page.evaluate("() => window.show.read().ended"), f"{label} 片尾 ended 断言失败"
                    shot("end")
                    page.evaluate("() => { window.show.reset(); window.show.play() }")
                    page.wait_for_function("() => window.show.read().time > 0")
                    paused = page.evaluate("() => { window.show.pause(); return window.show.read().time }")
                    page.wait_for_timeout(100)
                    assert page.evaluate("() => window.show.read().time") == paused, \
                        f"{label} 暂停后时间仍在走"
                    page.evaluate("() => window.show.reset()")
                    assert page.evaluate("() => window.show.read().values") == initial, \
                        f"{label} 重置后 values 未恢复初始值"
                print(f"{label}: {'%d 幕，播放和定位已查' % count if count else '已截首屏，需手动检查自定义播放'}")
                context.close()
        finally:
            browser.close()
    if errors:
        raise SystemExit("检查失败：\n" + "\n".join(sorted(errors)))
    print("离线检查通过。请查看截图并操作作品。")


if __name__ == "__main__":
    main()
