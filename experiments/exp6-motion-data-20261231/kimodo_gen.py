# -*- coding: utf-8 -*-
"""Kimodo HF Space 调用助手: prompt -> NPZ。
POST /gradio_api/call/v2/generate -> SSE 轮询 -> 下载 NPZ。
用法: python kimodo_gen.py <prompt> <seed> <seconds> <out.npz> [steps]
"""
import sys, json, time
import requests

sys.stdout.reconfigure(encoding='utf-8')
BASE = 'https://ozzygt-kimodo-soma.hf.space'

def _headers():
    import os
    tok = os.environ.get('HF_TOKEN')
    return {'X-HF-Authorization': f'Bearer {tok}'} if tok else {}

def gen(prompt, seed, seconds, steps=60, timeout=900):
    r = requests.post(f'{BASE}/gradio_api/call/v2/generate',
                      json={'model': 'bf16', 'prompt': prompt, 'seed': seed,
                            'seconds': seconds, 'steps': steps},
                      headers=_headers(), timeout=60)
    r.raise_for_status()
    eid = r.json()['event_id']
    print(f'event: {eid}', flush=True)
    with requests.get(f'{BASE}/gradio_api/call/generate/{eid}', stream=True,
                      headers=_headers(), timeout=timeout) as resp:
        for raw in resp.iter_lines(decode_unicode=True):
            if raw is None or raw == '':
                continue
            if raw.startswith('event:'):
                ev = raw.split(':', 1)[1].strip()
                continue
            if raw.startswith('data:'):
                payload = raw.split(':', 1)[1].strip()
                if ev == 'error':
                    raise RuntimeError(f'Space error: {payload[:300]}')
                if ev == 'complete':
                    data = json.loads(payload)
                    # [json_result, file_dict, markdown]
                    fd = None
                    for item in (data if isinstance(data, list) else [data]):
                        if isinstance(item, dict) and 'url' in item:
                            fd = item
                    md = next((x for x in data if isinstance(x, str)), '')
                    print('summary:', md, flush=True)
                    return fd['url']
    raise RuntimeError('stream ended without complete')

def download(url, out):
    r = requests.get(url, timeout=120); r.raise_for_status()
    open(out, 'wb').write(r.content)
    print(f'saved: {out} ({len(r.content)} bytes)', flush=True)

if __name__ == '__main__':
    prompt, seed, secs, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    steps = int(sys.argv[5]) if len(sys.argv) > 5 else 60
    url = gen(prompt, seed, secs, steps)
    download(url, out)
