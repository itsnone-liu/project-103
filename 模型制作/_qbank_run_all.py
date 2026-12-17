# -*- coding: utf-8 -*-
"""题库批产：跑 12 章 × 2 批，已有文件跳过。
用法: python _qbank_run_all.py [并发数]
"""
import sys, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\103\模型制作')
OUT = Path(r'D:\AI-Teaching-Assistant\output\模型制作') / '_qbank'


def run(job):
    n, b = job
    f = OUT / f'ch{n:02d}_b{b}.md'
    if f.exists() and f.stat().st_size > 500:
        return f'ch{n:02d} b{b} skip'
    t0 = time.time()
    r = subprocess.run([sys.executable, str(BASE / '_qbank_gen.py'), str(n), str(b)],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        (OUT / f'_err_ch{n:02d}_b{b}.txt').write_text(r.stdout + '\n' + r.stderr, encoding='utf-8')
        return f'ch{n:02d} b{b} FAIL {r.returncode} ({time.time()-t0:.0f}s)'
    return f'ch{n:02d} b{b} ok ({time.time()-t0:.0f}s)'


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    jobs = [(n, b) for n in range(1, 13) for b in (0, 1)]
    t0 = time.time()
    with ThreadPoolExecutor(workers) as ex:
        for i, msg in enumerate(ex.map(run, jobs), 1):
            print(f'[{i}/24] {msg}', flush=True)
    print(f'DONE {time.time()-t0:.0f}s')


if __name__ == '__main__':
    main()
