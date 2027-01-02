# -*- coding: utf-8 -*-
"""离线自检：不调用 RH，只验证 build_graph 对四个 v2 图的槽位手术是否正确。"""
import json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_shots as R

cfg = json.loads((R.HERE / 'shots.json').read_text(encoding='utf-8'))
ok = True
for s in cfg['shots']:
    kind = s['kind']
    prompt = (R.HERE / s['prompt_file']).read_text(encoding='utf-8').strip()
    uploads = [f'api/fake_{i}.png' for i in range(len(s.get('images', [])))]
    g = R.build_graph(kind, s, prompt, uploads, 12345)
    sl = R.SLOTS[kind]
    def val(key):
        nid, fld = sl[key]
        return g[nid]['inputs'][fld]
    checks = {
        'prompt_len': len(val('prompt')) == len(prompt),
        'duration': float(val('duration')) == float(s['duration']),
        'seed': int(val('seed')) == 12345,
        'steps': int(val('steps')) == int(s['steps']),
    }
    if 'megapixels' in sl:
        checks['megapixels'] = float(val('megapixels')) == float(s['megapixels'])
    if kind == 'ref2va':
        refs = {k: v for k, v in g['136']['inputs'].items() if k.startswith('ref_images.')}
        checks['refs'] = len(refs) == len(uploads) and all(
            g[v[0]]['inputs']['image'] == uploads[i] for i, (k, v) in enumerate(sorted(refs.items())))
        checks['ref_size'] = g['136']['inputs'].get('ref_image_size') == 'max'
    if kind == 'i2v':
        checks['image'] = g[sl['image'][0]]['inputs'][sl['image'][1]] == uploads[0]
    if kind == 'fl2v':
        checks['image'] = g[sl['image'][0]]['inputs'][sl['image'][1]] == uploads[0]
        checks['image2'] = g[sl['image2'][0]]['inputs'][sl['image2'][1]] == uploads[1]
        checks['last_switch_on'] = g[sl['last_switch'][0]]['inputs'][sl['last_switch'][1]] is True
        checks['last_frame_linked'] = g['133']['inputs'].get('last_frame') == ['165', 0]
    bad = [k for k, v in checks.items() if not v]
    print(f"{s['id']:8s} kind={kind:7s} nodes={len(g)} " + ('OK' if not bad else f'FAIL {bad}'))
    if bad:
        ok = False
print('ALL OK' if ok else 'HAS FAILURES')
