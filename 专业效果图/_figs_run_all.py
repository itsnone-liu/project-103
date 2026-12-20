# -*- coding: utf-8 -*-
"""并发跑全部缺图批次: python _figs_run_all.py [并发数]"""
import sys, json, time, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = Path(__file__).resolve().parent
SVG_DIR = BASE / '_figures' / 'svg'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _figs_gen as G  # noqa: E402


def job(n, batch):
    rows, summary, _ = G.rows_of(n)
    ids = [r[0] for r in rows[batch * 4:(batch + 1) * 4]]
    if all((SVG_DIR / f'{i}.svg').exists() for i in ids):
        return (n, batch, 'skip', ids)
    prompt, ids = G.build_prompt(n, batch, rows, summary)
    content, usage, model, secs = G.call_astra(prompt)
    svgs = re.findall(r'<svg[\s\S]*?</svg>', content)
    if len(svgs) != len(ids):
        (BASE / '_figures' / f'_raw_ch{n:02d}_b{batch}.txt').write_text(content, encoding='utf-8')
        return (n, batch, f'FAIL {len(svgs)}/{len(ids)} svg ({model} {secs}s)', ids)
    for fid, svg in zip(ids, svgs):
        (SVG_DIR / f'{fid}.svg').write_text(svg.strip() + '\n', encoding='utf-8')
    with G.LOG.open('a', encoding='utf-8') as f:
        f.write(json.dumps({'ch': n, 'batch': batch, 'ids': ids, 'model': model, 'secs': secs,
                            'usage': usage.get('usage') if isinstance(usage, dict) else usage},
                           ensure_ascii=False) + '\n')
    return (n, batch, f'ok {model} {secs}s', ids)


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    jobs = [(n, b) for n in range(1, 13) for b in (0, 1)]
    if len(sys.argv) > 3:
        c0, c1 = int(sys.argv[2]), int(sys.argv[3])
        jobs = [(n, b) for n, b in jobs if c0 <= n <= c1]
    print('批次', len(jobs), '并发', workers, flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(job, n, b) for n, b in jobs]
        for i, f in enumerate(as_completed(futs), 1):
            try:
                n, b, st, ids = f.result()
            except Exception as e:  # noqa: BLE001
                print('EXC', repr(e)[:200], flush=True); continue
            print(f'[{i}/{len(jobs)}] ch{n:02d} b{b} {st} ({time.time()-t0:.0f}s)', flush=True)
    print('ALL DONE', flush=True)


if __name__ == '__main__':
    main()
