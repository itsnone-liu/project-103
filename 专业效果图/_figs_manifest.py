# -*- coding: utf-8 -*-
"""生成配图清单 _figures/_manifest_figs_v1.0.json（96 幅 SVG/PNG 的字节与 SHA16）。"""
import hashlib
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
CH_DIR = BASE / '_chapters'
SVG_DIR = BASE / '_figures' / 'svg'
PNG_DIR = BASE / '_figures' / 'png'
OUT = BASE / '_figures' / '_manifest_figs_v1.0.json'
ROW_RE = re.compile(r'^\| (fig-(\d+)-(\d+)) \| ([^|]+?) \| (.+?) \| (.+?) \|$')


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()[:16]


def main():
    rows = []
    for f in sorted(CH_DIR.glob('ch*.md')):
        for line in f.read_text(encoding='utf-8').splitlines():
            m = ROW_RE.match(line)
            if m:
                rows.append((m.group(1), m.group(4).strip(), m.group(5).strip(), m.group(6).strip()))
    assert len(rows) == 96, len(rows)
    files = []
    svg_bytes = png_bytes = 0
    for fid, cls, content, intent in rows:
        sp = SVG_DIR / f'{fid}.svg'
        pp = PNG_DIR / f'{fid}.png'
        assert sp.exists() and pp.exists(), fid
        sb, pb = sp.stat().st_size, pp.stat().st_size
        svg_bytes += sb
        png_bytes += pb
        files.append({
            'fig': fid,
            'cls': cls[:1],
            'content': content,
            'intent': intent,
            'svg': {'name': sp.name, 'bytes': sb, 'sha16': sha16(sp)},
            'png': {'name': pp.name, 'bytes': pb, 'sha16': sha16(pp)},
        })
    man = {
        'course': '专业效果图',
        'code': '14731',
        'version': 'v1.0',
        'count': len(files),
        'canvas': '1600x1200',
        'generator': 'gpt 直连（codex 代理 8080）astra 6.3（gpt-6.3-astra，effort=high）· 24 批×4 幅',
        'qa': {
            '结构/配色/禁语/尺寸/非空白/XML 良构': '96/96 PASS',
            '版面几何（playwright+Edge：越界/文本互压/字号<15）': '96/96 PASS',
        },
        'svg_bytes': svg_bytes,
        'png_bytes': png_bytes,
        'files': files,
    }
    OUT.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding='utf-8')
    print('写', OUT, f'{len(files)} 幅', svg_bytes, png_bytes)


if __name__ == '__main__':
    main()
