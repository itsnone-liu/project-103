# -*- coding: utf-8 -*-
"""exp8 首帧批产 v2：FLUX t2i / i2i(母图或其裁剪) 两条路线 + 夜态 PIL 底。
jobs 项：{id, kind: t2i|i2i, prompt|prompt_file, ref(相对 HERE), denoise, crop:[x1,y1,x2,y2],
          w, h, seed, rolls(默认2)}"""
from __future__ import annotations

import argparse, csv, json, random, sys, time, zipfile
from pathlib import Path
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
P820 = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\820')
sys.path.insert(0, str(P820))
sys.path.insert(0, str(P820 / 'experiments'))
from experiments import rh_task  # noqa: E402

T2I_GRAPH = P820 / 'data' / 'api_format' / '1959780015523180545.json'
SANDBOX = '2093518439926218753'
LEDGER = HERE / 'exp8-ledger.csv'
COLS = ['阶段', 'id', '路线', 'task_id', 'seed', 'denoise', 'coins', '状态', '产物', '备注']


def ledger_row(**kw):
    new = not LEDGER.exists()
    with LEDGER.open('a', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if new:
            w.writeheader()
        w.writerow({c: kw.get(c, '') for c in COLS})


def build_i2i(prompt: str, ref: Path, seed: int, denoise: float, job: dict, key: str) -> tuple:
    g = json.loads(T2I_GRAPH.read_text(encoding='utf-8'))
    crop = job.get('crop')
    if crop:
        im = Image.open(ref).convert('RGB')
        x1, y1, x2, y2 = crop
        im = im.crop((x1, y1, x2, y2)).resize((job.get('w', 1344), job.get('h', 768)), Image.LANCZOS)
        ref = HERE / 'tmp' / f"crop_{job['id']}_{seed}.png"
        ref.parent.mkdir(exist_ok=True)
        im.save(ref)
    g['7']['inputs']['t5xxl'] = prompt
    g['7']['inputs']['clip_l'] = prompt[:400]
    g['14']['inputs']['prompt'] = prompt[:400]
    g['6']['inputs']['noise_seed'] = seed
    g['6']['inputs']['denoise'] = float(denoise)
    g['900'] = {'class_type': 'LoadImage', 'inputs': {'image': rh_task.upload_file(key, ref)}}
    g['901'] = {'class_type': 'VAEEncode', 'inputs': {'pixels': ['900', 0], 'vae': ['3', 0]}}
    g['6']['inputs']['latent_image'] = ['901', 0]
    return g


def build_t2i(prompt: str, seed: int, job: dict) -> dict:
    g = json.loads(T2I_GRAPH.read_text(encoding='utf-8'))
    g['7']['inputs']['t5xxl'] = prompt
    g['7']['inputs']['clip_l'] = prompt[:400]
    g['14']['inputs']['prompt'] = prompt[:400]
    g['6']['inputs']['noise_seed'] = seed
    g['6']['inputs']['denoise'] = 1.0
    g['10']['inputs']['width'] = int(job.get('w', 1344))
    g['10']['inputs']['height'] = int(job.get('h', 768))
    g['10']['inputs']['batch_size'] = 1
    return g


def run_one(key: str, job: dict, prompt: str, out_dir: Path, seed: int) -> dict:
    if job['kind'] == 'i2i':
        g = build_i2i(prompt, HERE / job['ref'], seed, job.get('denoise', 0.68), job, key)
    else:
        g = build_t2i(prompt, seed, job)
    tid = None
    for attempt in range(3):
        try:
            tid = rh_task.run_workflow_json(key, json.dumps(g, ensure_ascii=False), sandbox_id=SANDBOX)
            break
        except rh_task.RhTaskError as e:
            if ('421' in str(e) or 'QUEUE' in str(e).upper()) and attempt < 2:
                time.sleep(90)
                continue
            raise
    out = rh_task.wait_task(key, tid, poll=15, max_wait=1500)
    outs = out.get('taskOutputs') or []
    pts = [o.get('chargedPoint') for o in outs if isinstance(o, dict) and o.get('chargedPoint')]
    coins = pts[0] if pts else 'unknown'
    urls = rh_task.collect_file_urls(out)
    files = []
    for i, u in enumerate(urls[:6]):
        ext = '.png' if u.lower().split('?')[0].endswith('.png') else '.zip'
        dst = out_dir / f"{job['id']}_s{seed}_{i}{ext}"
        try:
            rh_task.download(u, dst)
            if zipfile.is_zipfile(dst):
                with zipfile.ZipFile(dst) as zf:
                    pngs = sorted(n for n in zf.namelist() if n.lower().endswith('.png'))
                    for k, n in enumerate(pngs[:6]):
                        (out_dir / f"{job['id']}_s{seed}_{i}_{k}.png").write_bytes(zf.read(n))
                    dst.unlink()
                files.append(f"{job['id']}_s{seed}_{i}_*.png")
            else:
                files.append(dst.name)
        except Exception as e:
            files.append(f'ERR:{str(e)[:60]}')
    return dict(task_id=tid, coins=coins, files=files)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--go', action='store_true')
    ap.add_argument('--jobs', default=str(HERE / 'jobs.json'))
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    cfg = json.loads(Path(a.jobs).read_text(encoding='utf-8'))
    stage = cfg.get('stage', 'exp8')
    jobs = cfg['jobs']
    if a.only:
        keep = {x.strip() for x in a.only.split(',')}
        jobs = [j for j in jobs if j['id'] in keep]
    out_dir = HERE / 'out'
    out_dir.mkdir(exist_ok=True)
    print(f'阶段={stage} 任务={len(jobs)} 提交={"是" if a.go else "否"}')
    for j in jobs:
        p = j.get('prompt') or (HERE / j['prompt_file']).read_text(encoding='utf-8').strip()
        print(f"- {j['id']} {j['kind']} ref={j.get('ref','-')} crop={j.get('crop','-')} dn={j.get('denoise','-')} rolls={j.get('rolls',2)}")
    if not a.go:
        return
    key = rh_task.load_api_key()
    for j in jobs:
        p = j.get('prompt') or (HERE / j['prompt_file']).read_text(encoding='utf-8').strip()
        for r in range(int(j.get('rolls', 2))):
            seed = int(j['seed']) + r if j.get('seed') else random.randrange(10**12, 10**15)
            print(f'\n== {j["id"]} roll {r+1} seed={seed}', flush=True)
            base = dict(阶段=stage, id=j['id'], 路线=j['kind'], seed=seed,
                        denoise=j.get('denoise', 1.0 if j['kind'] == 't2i' else 0.68))
            try:
                res = run_one(key, j, p, out_dir, seed)
                print(f"  {res['coins']} coins → {res['files'][:2]}", flush=True)
                ledger_row(**base, task_id=res['task_id'], coins=res['coins'],
                           状态='SUCCESS', 产物=';'.join(res['files']))
            except Exception as e:
                print('  失败:', str(e)[:180], flush=True)
                ledger_row(**base, task_id='', coins='unknown', 状态='FAILED', 备注=str(e)[:160])
    print('台账:', LEDGER)


if __name__ == '__main__':
    main()
