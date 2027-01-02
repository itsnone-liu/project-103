# -*- coding: utf-8 -*-
"""扩散镜头串行提交器（复用 820 的 RH 客户端与 H3 v2 图）。

默认**拒绝提交**（dry run）：必须显式给 --go 才会调用 RH。
同账号并发=1（421 TASK_QUEUE_MAXED）→ 本脚本严格串行，遇 421 退避 90s 重试。
所有任务（含失败）写入 ledger.csv；费用取 task_outputs 的 consumeCoins / taskCostTime。

用法：
  python run_shots.py                      # dry run，打印将要提交什么
  python run_shots.py --go                 # 真正提交（需确认 RH 队列空闲）
  python run_shots.py --go --only probeA   # 只跑某个镜头
"""
from __future__ import annotations

import argparse, csv, hashlib, json, random, sys, time, zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

HERE = Path(__file__).resolve().parent
P820 = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\820')
sys.path.insert(0, str(P820))
sys.path.insert(0, str(P820 / 'experiments'))
from experiments import rh_task  # noqa: E402

GRAPHS = P820 / 'data' / 'api_format'
CARRIER = {'ref2va': '2093518439926218753', 't2v': '2093518439926218753',
           'i2v': '2092847765977378817', 'fl2v': '2092847765977378817'}
GRAPH = {'ref2va': 'h3_ref2va_v2.json', 't2v': 'h3_t2v_v2.json',
         'i2v': 'h3_i2v_v2.json', 'fl2v': 'h3_fl2v_v2.json'}
# 各路线的槽位节点（与 820 webapp/h3v2.py 一致，另加 fl2v 尾帧开关 159）
SLOTS = {
    'ref2va': dict(prompt=('138', 'value'), duration=('132', 'value'), seed=('129', 'noise_seed'),
                   megapixels=('115', 'megapixels'), steps=('124', 'steps')),
    't2v':    dict(prompt=('138', 'value'), duration=('132', 'value'), seed=('129', 'noise_seed'),
                   megapixels=('115', 'megapixels'), steps=('124', 'steps')),
    'i2v':    dict(prompt=('138', 'text'), duration=('130', 'value'), seed=('127', 'noise_seed'),
                   megapixels=('115', 'megapixels'), steps=('132', 'steps'), image=('114', 'image')),
    'fl2v':   dict(prompt=('136', 'prompt'), duration=('135', 'value'), seed=('131', 'noise_seed'),
                   megapixels=('142', 'value'), steps=('126', 'steps'),
                   image=('137', 'image'), image2=('143', 'image'), last_switch=('159', 'value')),
}
LEDGER = HERE / 'ledger.csv'
COLS = ['阶段', '镜头', '路线', '载体', 'task_id', 'seed', '时长_s', '步数', 'coins',
        'cost_time_s', '状态', '产物', 'sha256', '备注']


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def ledger_row(**kw):
    new = not LEDGER.exists()
    with LEDGER.open('a', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if new:
            w.writeheader()
        w.writerow({c: kw.get(c, '') for c in COLS})


def build_graph(kind: str, shot: dict, prompt: str, uploads: list[str], seed: int) -> dict:
    g = json.loads((GRAPHS / GRAPH[kind]).read_text(encoding='utf-8'))
    s = SLOTS[kind]
    nid, fld = s['prompt']
    g[nid]['inputs'][fld] = prompt
    nid, fld = s['duration']
    g[nid]['inputs'][fld] = float(shot.get('duration', 5))
    nid, fld = s['seed']
    g[nid]['inputs'][fld] = seed
    if shot.get('megapixels'):
        nid, fld = s['megapixels']
        g[nid]['inputs'][fld] = shot['megapixels']
    if shot.get('steps'):
        nid, fld = s['steps']
        g[nid]['inputs'][fld] = int(shot['steps'])
        if int(shot['steps']) != 4:
            print(f'  [warn] {kind} 图带 4 步 turbo LoRA，steps={shot["steps"]} 未必有效（4 步偏软/6–8 步需对应栈）')
    if kind == 'ref2va':
        # 多参考图：通道 A 图手术——新增 LoadImage 节点并接到 136 的 ref_images.ref_image_N
        for i, up in enumerate(uploads):
            new_id = f'900{i}'
            g[new_id] = {'class_type': 'LoadImage', 'inputs': {'image': up}}
            g['136']['inputs'][f'ref_images.ref_image_{i}'] = [new_id, 0]
        # 原 137 仍指向 example.png；若被执行会缺文件，改为首张参考图（即使被剪枝也无害）
        if '137' in g:
            g['137']['inputs']['image'] = uploads[0]
        g['136']['inputs']['ref_image_size'] = shot.get('ref_image_size', 'max')
    elif kind == 'i2v':
        nid, fld = s['image']
        g[nid]['inputs'][fld] = uploads[0]
    elif kind == 'fl2v':
        g[s['image'][0]]['inputs'][s['image'][1]] = uploads[0]
        g[s['image2'][0]]['inputs'][s['image2'][1]] = uploads[1]
        # 关键：默认 False 会让 165 AnyBooleanSwitch 丢掉尾帧 → 必须打开
        g[s['last_switch'][0]]['inputs'][s['last_switch'][1]] = True
    return g


def submit_one(key: str, shot: dict, prompt: str, out_dir: Path, seed: int) -> dict:
    kind = shot['kind']
    uploads = [rh_task.upload_file(key, HERE / p) for p in shot.get('images', [])]
    graph = build_graph(kind, shot, prompt, uploads, seed)
    tid = None
    for attempt in range(3):
        try:
            tid = rh_task.run_workflow_json(key, json.dumps(graph, ensure_ascii=False),
                                            sandbox_id=CARRIER[kind])
            break
        except rh_task.RhTaskError as e:
            if ('421' in str(e) or 'QUEUE' in str(e).upper()) and attempt < 2:
                print('  421 队列满，退避 90s 后重试…')
                time.sleep(90)
                continue
            raise
    out = rh_task.wait_task(key, tid, poll=15, max_wait=2400)
    outs = out.get('taskOutputs') or []
    # 费用字段：实测 consumeCoins/consumeMoney 为 null，实际结算在 chargedPoint（settleMode=POINT）
    pts = [o.get('chargedPoint') for o in outs if isinstance(o, dict) and o.get('chargedPoint')]
    coins = pts[0] if pts else 'unknown'          # unknown≠0（台账规则）
    cost = max((float(o.get('taskCostTime') or 0) for o in outs if isinstance(o, dict)), default='')
    urls = rh_task.collect_file_urls(out)
    files, notes = [], []
    print(f'  task_id={tid} coins={coins} cost={cost}s urls={len(urls)}')
    for i, u in enumerate(urls[:3]):
        ext = '.mp4' if u.lower().split('?')[0].endswith(('.mp4', '.webm')) else '.zip'
        dst = out_dir / f"{shot.get('tag', shot['id'])}_s{seed}_{i}{ext}"
        try:
            rh_task.download(u, dst)
            if zipfile.is_zipfile(dst):
                with zipfile.ZipFile(dst) as zf:
                    m = [n for n in zf.namelist() if n.lower().endswith('.mp4')]
                    data = zf.read(m[0]) if m else None
                # unlink 必须在 ZipFile 上下文关闭之后，否则 Windows 文件锁 WinError 32
                if data is not None:
                    dst2 = dst.with_suffix('.mp4')
                    dst2.write_bytes(data)
                    dst.unlink(missing_ok=True)
                    dst = dst2
                else:
                    notes.append('zip 内无 mp4')
            files.append(dst)
        except Exception as e:                     # 任务已成功，下载/解包失败只记备注
            notes.append(f'下载/解包异常: {str(e)[:80]}')
            if dst.exists() and dst.suffix == '.mp4':
                files.append(dst)
    return dict(task_id=tid, coins=coins, cost=cost, files=files,
                note='; '.join(notes), state=out.get('taskState', ''))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--go', action='store_true', help='真正提交（默认 dry run）')
    ap.add_argument('--shots', default=str(HERE / 'shots.json'))
    ap.add_argument('--only', default='', help='逗号分隔的镜头 id')
    ap.add_argument('--out', default=str(HERE / 'out'))
    a = ap.parse_args()

    cfg = json.loads(Path(a.shots).read_text(encoding='utf-8'))
    stage = cfg.get('stage', 'probe')
    shots = cfg['shots']
    if a.only:
        keep = {x.strip() for x in a.only.split(',') if x.strip()}
        shots = [s for s in shots if s['id'] in keep]

    print(f'阶段={stage} 镜头={len(shots)} 提交={"是" if a.go else "否（dry run）"}')
    for s in shots:
        prompt = (HERE / s['prompt_file']).read_text(encoding='utf-8').strip()
        print(f"- {s['id']} kind={s['kind']} 图={s.get('images')} 时长={s.get('duration')}s "
              f"步数={s.get('steps')} MP={s.get('megapixels')} 重复={s.get('repeats', 1)} "
              f"提示词={len(prompt)}字符")
        print('    ' + prompt[:120].replace('\n', ' / ') + ' …')
    if not a.go:
        print('\n未给 --go：不调用 RH。到此结束。')
        return

    key = rh_task.load_api_key()
    if not key:
        sys.exit('缺 RH API key（820/.rh_apikey 或 RH_API_KEY）')
    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    for s in shots:
        prompt = (HERE / s['prompt_file']).read_text(encoding='utf-8').strip()
        for r in range(int(s.get('repeats', 1))):
            seed = random.randrange(10 ** 12, 10 ** 15)   # 服务端 seed 无效，本地仅作记录
            print(f'\n== {s["id"]} 第 {r + 1}/{s.get("repeats", 1)} 版 seed={seed}')
            base = dict(阶段=stage, 镜头=s['id'], 路线=s['kind'], 载体=CARRIER[s['kind']],
                        seed=seed, 时长_s=s.get('duration'), 步数=s.get('steps'))
            try:
                res = submit_one(key, s, prompt, out_dir, seed)
            except Exception as e:                      # 提交/等待失败也记账
                print('  失败：', str(e)[:200])
                ledger_row(**base, task_id='', coins='unknown', cost_time_s='', 状态='FAILED',
                           产物='', sha256='', 备注=str(e)[:160])
                continue
            note = f'第{r + 1}版' + (f'｜{res["note"]}' if res.get('note') else '')
            for f in res['files']:
                print('  产物：', f)
                ledger_row(**base, task_id=res['task_id'], coins=res['coins'],
                           cost_time_s=res['cost'], 状态=res.get('state') or 'SUCCESS', 产物=str(f),
                           sha256=sha256(f), 备注=note)
    print('\n完成，台账：', LEDGER)


if __name__ == '__main__':
    main()
