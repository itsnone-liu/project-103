# -*- coding: utf-8 -*-
"""SVG → PNG 栅格化（Edge headless）: python _figs_render.py [fig-01-01 ...]（缺省=全部）"""
import subprocess, tempfile, shutil, sys, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image

BASE = Path(__file__).resolve().parent
SVG_DIR = BASE / '_figures' / 'svg'
PNG_DIR = BASE / '_figures' / 'png'
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
W, H = 1600, 1200


def one(svg):
    png = PNG_DIR / f'{svg.stem}.png'
    prof = Path(tempfile.gettempdir()) / f"dsh_mx_{svg.stem}"
    shutil.rmtree(prof, ignore_errors=True)
    uri = 'file:///' + str(svg).replace('\\', '/')
    try:
        subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                        '--force-device-scale-factor=1', '--run-all-compositor-stages-before-draw',
                        '--virtual-time-budget=800', f'--screenshot={png}',
                        f'--window-size={W},{H}', f'--user-data-dir={prof}', uri],
                       capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)
    except Exception as e:  # noqa: BLE001
        return str(png), False, repr(e)
    if not png.exists():
        ok2 = pw_fallback(svg, png)
        if ok2:
            return str(png), True, png.stat().st_size
        return str(png), False, 'no output'
    try:
        im = Image.open(png)
        if im.size != (W, H):
            return str(png), False, f'size {im.size}'
        return str(png), True, png.stat().st_size
    except Exception as e:  # noqa: BLE001
        return str(png), False, repr(e)


def pw_fallback(svg, png):
    """Edge 截图失败时的兜底：playwright(channel=msedge) 截图。"""
    try:
        from playwright.sync_api import sync_playwright
        uri = 'file:///' + str(svg).replace('\\', '/')
        with sync_playwright() as p:
            br = p.chromium.launch(channel='msedge', headless=True)
            pg = br.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
            pg.goto(uri)
            pg.wait_for_timeout(400)
            pg.screenshot(path=str(png))
            br.close()
        return png.exists()
    except Exception:  # noqa: BLE001
        return False


def main():
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1:
        svgs = [SVG_DIR / (a if a.endswith('.svg') else a + '.svg') for a in sys.argv[1:]]
    else:
        svgs = sorted(SVG_DIR.glob('fig-*.svg'))
    print('jobs', len(svgs), flush=True)
    bad, t0 = [], time.time()
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(one, s) for s in svgs]
        for i, f in enumerate(as_completed(futs), 1):
            p, ok, info = f.result()
            if not ok:
                bad.append((p, info)); print('FAIL', p, info, flush=True)
            if i % 20 == 0 or i == len(svgs):
                print(f'{i}/{len(svgs)} bad={len(bad)} {time.time()-t0:.0f}s', flush=True)
    print('DONE bad', len(bad), flush=True)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
