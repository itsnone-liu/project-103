# -*- coding: utf-8 -*-
"""考务件归档：写 manifest.json（SHA256）＋逐件上传 bdpan → /apps/ss2archive/103/景观设计基础/考务件/
用法: python _archive_exam.py [--upload]
"""
import hashlib, json, subprocess, sys
from pathlib import Path

OUT = Path(r'D:\AI-Teaching-Assistant\output\景观设计基础')
ARC = OUT / '_archive'
ARC.mkdir(parents=True, exist_ok=True)
PY = r'D:\ComfyUI_windows_portable\python_embeded\python.exe'
BDPAN = r'D:\baidu-sync\bdpan.py'
REMOTE = '/apps/ss2archive/103/景观设计基础/考务件'

FILES = [
    OUT / '装配' / '景观设计基础_考试大纲_自编_v1.docx',
    OUT / '装配' / '景观设计基础_样卷_v1.docx',
    OUT / '装配' / '景观设计基础_样卷_答案_v1.docx',
    OUT / '装配' / '景观设计基础_题库_v1.docx',
    OUT / '景观设计基础_考试大纲_自编_v1.md',
    OUT / '景观设计基础_样卷_v1.md',
    OUT / '景观设计基础_样卷_答案_v1.md',
    OUT / '景观设计基础_题库_v1.md',
    OUT / '景观设计基础_题库_v1_答案.csv',
]


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


man = {'course': '景观设计基础', 'code': '13898', 'pack': '考务件 v1.0',
       'packed': '2026-12-17', 'files': []}
for p in FILES:
    man['files'].append({'name': p.name, 'bytes': p.stat().st_size, 'sha256': sha256(p)})
mp = ARC / 'manifest_考务件.json'
mp.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding='utf-8')
for x in man['files']:
    print(f"{x['name']:44s} {x['bytes']:>12,d}  {x['sha256'][:16]}")

if '--upload' in sys.argv:
    targets = FILES + [mp]
    for p in targets:
        r = subprocess.run([PY, BDPAN, 'upload', str(p), f'{REMOTE}/{p.name}'],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        out = (r.stdout or '').strip().splitlines()[-1:] or ['(no out)']
        print('UP', p.name, r.returncode, out[0][:160], flush=True)
