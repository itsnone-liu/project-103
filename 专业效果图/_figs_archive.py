# -*- coding: utf-8 -*-
"""打包《专业效果图》配图 96 幅归档包：_archive/专业效果图_配图96幅_v1.0.tar.gz。"""
import hashlib
import tarfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
STAGE = BASE / '_archive'
NAME = '专业效果图_配图96幅_v1.0'


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def main():
    manifest = BASE / '_figures' / '_manifest_figs_v1.0.json'
    assert manifest.exists(), manifest
    items = []
    items.append(('svg', sorted((BASE / '_figures' / 'svg').glob('fig-*.svg'))))
    items.append(('png', sorted((BASE / '_figures' / 'png').glob('fig-*.png'))))
    items.append(('', [BASE / '_figures' / 'figure_catalog.md', manifest]))
    lq = BASE / '_figures' / '_layout_qa.json'
    if lq.exists():
        items.append(('', [lq]))
    STAGE.mkdir(exist_ok=True)
    tar = STAGE / f'{NAME}.tar.gz'
    n = 0
    with tarfile.open(tar, 'w:gz') as tf:
        for sub, paths in items:
            for p in paths:
                arc = f'{NAME}/{sub + "/" if sub else ""}{p.name}'
                tf.add(p, arcname=arc)
                n += 1
    spath = STAGE / f'{NAME}.sha256.txt'
    spath.write_text(f'{sha256(tar)}  {tar.name}\n', encoding='utf-8')
    print('写', tar.name, f'{n} 件', f'{tar.stat().st_size:,} B', 'SHA256', sha256(tar))


if __name__ == '__main__':
    main()
