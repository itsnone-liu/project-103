# -*- coding: utf-8 -*-
"""配图版面几何 QA（playwright + 本机 Edge）：越界 / 文本互压 / 字号过小
用法: python _figs_layout_qa.py
"""
import json, re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SVG_DIR = BASE / '_figures' / 'svg'

JS = r"""
() => {
  const svg = document.querySelector('svg');
  const vb = svg.viewBox.baseVal || { width: 1600, height: 1200 };
  const texts = [...document.querySelectorAll('text')].map(t => {
    const b = t.getBoundingClientRect();
    return { s: (t.textContent || '').trim().slice(0, 32), x: b.x, y: b.y, w: b.width, h: b.height,
             fs: parseFloat(getComputedStyle(t).fontSize) || 0 };
  });
  const problems = [];
  for (const t of texts) {
    if (t.x < -2 || t.y < -2 || t.x + t.w > vb.width + 2 || t.y + t.h > vb.height + 2)
      problems.push('越界:“' + t.s + '”@' + Math.round(t.x) + ',' + Math.round(t.y));
    if (t.fs && t.fs < 15) problems.push('字号<15:“' + t.s + '”' + t.fs);
  }
  for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) {
    const a = texts[i], b = texts[j];
    const ox = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
    const oy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
    if (ox > 6 && oy > 4) {
      const ratio = (ox * oy) / Math.min(a.w * a.h, b.w * b.h);
      if (ratio > 0.35) problems.push('重叠:“' + a.s + '”×“' + b.s + '”' + ratio.toFixed(2));
    }
  }
  return { n: texts.length, problems: problems.slice(0, 8) };
}
"""


def main():
    from playwright.sync_api import sync_playwright
    files = sorted(SVG_DIR.glob('fig-*.svg'))
    if len(sys.argv) > 1:
        want = set(sys.argv[1:])
        files = [f for f in files if f.stem in want]
    out, bad = [], 0
    with sync_playwright() as p:
        br = p.chromium.launch(channel='msedge', headless=True)
        pg = br.new_page(viewport={'width': 1600, 'height': 1200})
        for f in files:
            pg.set_content(f.read_text(encoding='utf-8'), wait_until='load')
            pg.wait_for_timeout(80)
            res = pg.evaluate(JS)
            out.append({'f': f.name, **res})
            if res['problems']:
                bad += 1
                print('FAIL', f.name, f"(text {res['n']}):", ' | '.join(res['problems']), flush=True)
        br.close()
    (BASE / '_figures' / '_layout_qa.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print('checked', len(out), 'bad', bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
